"""Decisões do Finalize que não chamam git, gh nem o board.

O agente grava textos no Card Spec. O script só lê e aplica:

- finalize-commits.json — mensagem (e paths opcionais) por repositório sujo
- pr-bodies.json — corpo do PR já preenchido (Locav e Televisão)
- review-outcome.json — pass/fail para o script mover o funil
- finalize-evidence.md — Evidência (author + colleague pass/fail; script posta via save-media)
- finalize-decisions.md — Decisões opcional (script posta via save-media)
- finalize-notebook-como-validar.json — Caderno «Como validar em produção»
  (author; script cria/atualiza a página — agente **não** chama notebook MCP)
- finalize-audit.json — comentário de auditoria por repo (script `gh pr comment`)
- finalize-skip-gates.json — gates que o usuário pediu para pular (ex. e2e/Tests)

Approve de PR no colleague Pass é I/O do script (`gh pr review --approve`),
não texto do agente. `pr_approve_outcome` só classifica o stderr do gh.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

from dev_funnel import load as load_funnel
from olie_dev_funnel import REVISOR_FIELD_ID

COMMIT_FILENAME = "finalize-commits.json"
PR_BODY_FILENAME = "pr-bodies.json"
REVIEW_OUTCOME_FILENAME = "review-outcome.json"
EVIDENCE_FILENAME = "finalize-evidence.md"
DECISIONS_FILENAME = "finalize-decisions.md"
NOTEBOOK_COMO_VALIDAR_FILENAME = "finalize-notebook-como-validar.json"
NOTEBOOK_COMO_VALIDAR_PAGE_NAME = "Como validar em produção"
AUDIT_FILENAME = "finalize-audit.json"
SKIP_GATES_FILENAME = "finalize-skip-gates.json"

_REPOS = {
    "olie": ("api-main", "olie-fronts", "backoffice", "landing", "websocket"),
    "locav": ("LocavApi", "locav-front"),
    "televisao": (
        "televisao-api",
        "televisao-front",
        "televisao-meet-front",
        "televisao-meet-core",
    ),
}

_BASE = {"olie": "develop", "locav": "preview", "televisao": "preview"}

# Personal private test suites (Finalize: commit + push tip; never company PR /
# checklist / forms / approve). Keys match finalize-commits.json / artifact
# ``repos`` names. Path may live under worktree/git/<project>/… — see
# ``private_test_repo_candidates``. Policy: workflow-policy/private-test-repos.md
_PRIVATE_TEST_REPOS = {
    "olie": ("olie-front-tests",),
    "televisao": ("televisao-front-e2e", "televisao-meet-front-e2e"),
}

_PRIVATE_TEST_BASE = {
    "olie-front-tests": "main",
    "televisao-front-e2e": "main",
    "televisao-meet-front-e2e": "main",
}

# Never --force-with-lease these (Finalize only rewrites card-branch tips after rebase).
PROTECTED_PUSH_BRANCHES = frozenset({"develop", "preview", "master", "main"})

# slot do formulário de code review → nome do clone
_PR_SLOT = {
    "locav": {"locav-front": "front", "LocavApi": "back"},
    "televisao": {
        "televisao-front": "front",
        "televisao-api": "back",
        "televisao-meet-front": "meet-front",
        "televisao-meet-core": "meet-core",
    },
}

_CONVENTIONAL = re.compile(
    r"^(feat|fix|chore|refactor|docs|test|style|perf|ci|build|revert)"
    r"(?:\(([^)]+)\))?(!)?: \S"
)

# api-main CaptainHook (Ramsey scopeCase=lower) rejects hyphens/underscores/camelCase.
_API_MAIN_SCOPE = re.compile(r"^[a-z]+$")

# Olie: Em progresso / Revisão produção. Locav+Televisão: Em andamento /
# Revisão de produção. Finalize must accept both (TV-16 stage was unknown).
_AUTHOR_STAGES = frozenset({"Em progresso", "Em andamento", "Corrigir"})
_PRODUCTION_STAGES = frozenset({"Revisão produção", "Revisão de produção"})
_STAGE_PREFERENCE = (
    "Revisão produção",
    "Revisão de produção",
    "QA/CR",
    "Corrigir",
    "Em progresso",
    "Em andamento",
)


def repos_for(project: str) -> tuple[str, ...]:
    return _REPOS.get(project, ())


def private_test_repos_for(project: str) -> tuple[str, ...]:
    """Clone names for personal private test suites of this project."""
    return _PRIVATE_TEST_REPOS.get(project, ())


def is_private_test_repo(name: str) -> bool:
    return any(name in names for names in _PRIVATE_TEST_REPOS.values())


def private_test_base(name: str) -> str:
    """Integration base for a private suite (usually ``main``, not develop)."""
    return _PRIVATE_TEST_BASE.get(name, "main")


def all_repos_for(project: str) -> tuple[str, ...]:
    """Product clones + private test suites (Finalize commit/push order)."""
    return repos_for(project) + private_test_repos_for(project)


def private_test_repo_candidates(worktree: Path, name: str) -> tuple[Path, ...]:
    """Possible roots for a private suite clone under a host-card worktree."""
    if name == "olie-front-tests":
        return (
            worktree / "olie-front-tests",
            worktree / "olie-e2e",
            worktree / "git" / "olie" / "olie-front-tests",
            worktree / "git" / "olie" / "olie-e2e",
        )
    if name in ("televisao-front-e2e", "televisao-meet-front-e2e"):
        extra: list[Path] = []
        card_git = os.environ.get("WORKVM_HOST_CARD_GIT")
        if card_git:
            extra.append(Path(card_git) / "televisao" / name)
        return tuple(
            extra
            + [
                worktree / name,
                worktree / "git" / "televisao" / name,
            ]
        )
    return (worktree / name,)


def resolve_repo_path(worktree: Path, name: str, *, private: bool = False) -> Path | None:
    """Resolve a product or private-suite git clone under ``worktree``."""
    candidates = (
        private_test_repo_candidates(worktree, name)
        if private or is_private_test_repo(name)
        else (worktree / name,)
    )
    for cand in candidates:
        if (cand / ".git").exists():
            return cand
    return None


def base_branch(project: str) -> str:
    return _BASE.get(project, "develop")


def pick_stage(names: list[str], project: str = "olie") -> str | None:
    funnel = load_funnel(project)
    canon: list[str] = []
    for name in names:
        step = funnel.normalize_step_name(name)
        if step and step not in canon:
            canon.append(step)
    for prefer in _STAGE_PREFERENCE:
        if prefer in canon:
            return prefer
    return canon[0] if canon else None


def handoff_kind(stage: str | None) -> str:
    if stage in _AUTHOR_STAGES:
        return "author"
    if stage == "QA/CR":
        return "colleague"
    if stage in _PRODUCTION_STAGES:
        return "production"
    return "stop"


def pr_approve_outcome(exit_code: int, output: str) -> str:
    """Map `gh pr review --approve` to approved / skipped / needs_work.

    Problema: o agente chamava `gh pr review` na Phase B e o Auto-review
    bloqueava. O script aprova; já aprovado ou PR próprio não derruba o move.
    """
    if exit_code == 0:
        return "approved"
    text = (output or "").lower()
    if (
        "your own pull request" in text
        or "already approved" in text
        or "already reviewed" in text
    ):
        return "skipped"
    return "needs_work"


def review_destination(stage: str | None, result: str | None) -> str | None:
    value = (result or "").strip().lower().replace("_", "-")
    if value in ("reviewer-fix", "blocked", ""):
        return None
    if stage == "QA/CR" and value == "pass":
        return "Validação"
    if stage == "QA/CR" and value == "fail":
        return "Corrigir"
    if stage in _PRODUCTION_STAGES and value == "pass":
        return "Concluído"
    if stage in _PRODUCTION_STAGES and value == "fail":
        return "Corrigir"
    return None


def typecheck_blocks(status: str | None) -> str | None:
    if status in ("pass", "empty", "skipped"):
        return None
    if status in (None, "missing"):
        return "Typecheck artifact missing; run manager Typecheck first"
    return f"Typecheck gate is {status}; fix findings and re-run Typecheck"


def skipped_gates_from_payload(payload: dict[str, Any] | None) -> set[str]:
    """Gates the user asked to skip via finalize-skip-gates.json (`skipped` list)."""
    if not isinstance(payload, dict) or payload.get("status") == "error":
        return set()
    raw = payload.get("skipped") or payload.get("gates") or []
    if not isinstance(raw, list):
        return set()
    out: set[str] = set()
    for item in raw:
        name = str(item or "").strip().lower()
        if name:
            out.add(name)
    return out


def tests_gate_blocks(status: str | None, *, skipped: set[str] | None = None) -> str | None:
    """Author handoff: Tests must be green unless user skipped that gate."""
    skipped = skipped or set()
    if "tests" in skipped:
        return None
    if status in ("pass", "empty", "skipped"):
        return None
    if status in (None, "missing"):
        return None  # soft: agent_actions warn; do not hard-block like typecheck
    if status in ("needs_work", "fail", "error"):
        return f"Tests gate is {status}; run manager Tests first"
    return f"Tests gate is {status}; run manager Tests first"


def author_handoff_blocker(*, evidence: str | None) -> str | None:
    """Why author Finalize must abort before commit/push/move; None = proceed.

    Problema: sem finalize-evidence.md o script ainda commitava, pushava e
    movia para QA/CR, deixando needs_work só no fim (DOP-1306).
    """
    return evidence_handoff_blocker(evidence=evidence)


def evidence_handoff_blocker(*, evidence: str | None) -> str | None:
    """Missing finalize-evidence.md for author or colleague (pass/fail) handoff.

    Problema: colleague QA/CR move-only não lia o arquivo; agente acabava
    chamando save-media na review. Contrato: agente só texto; script posta.
    """
    if not (evidence or "").strip():
        return f"missing {EVIDENCE_FILENAME} (agent writes text; script posts)"
    return None


def parse_notebook_como_validar(raw: str | None) -> dict[str, str] | None:
    """Parse finalize-notebook-como-validar.json → {name, markdown} or None.

    Agent writes text only; Finalize posts via create/edit notebook MCP.
    Accepts optional model_type/model_id (ignored — script uses the card code).
    """
    if not (raw or "").strip():
        return None
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not isinstance(data, dict):
        return None
    name = str(data.get("name") or "").strip() or NOTEBOOK_COMO_VALIDAR_PAGE_NAME
    markdown = data.get("markdown")
    if not isinstance(markdown, str) or not markdown.strip():
        return None
    if name != NOTEBOOK_COMO_VALIDAR_PAGE_NAME:
        return None
    return {"name": name, "markdown": markdown.strip()}


def find_notebook_page_id(pages: Any, name: str) -> int | None:
    """First page id in a notebook tree whose name matches exactly."""
    if not isinstance(pages, list):
        return None
    stack = list(pages)
    while stack:
        node = stack.pop(0)
        if not isinstance(node, dict):
            continue
        if str(node.get("name") or "") == name:
            page_id = node.get("id")
            if page_id is not None:
                return int(page_id)
        stack.extend(node.get("children") or [])
    return None


def previous_author_evidence_gap(prev: dict | None) -> bool:
    """Last Finalize did author I/O but stopped because evidence was missing."""
    if not isinstance(prev, dict):
        return False
    if prev.get("status") != "needs_work" or prev.get("handoff") != "author":
        return False
    media = prev.get("media") if isinstance(prev.get("media"), dict) else {}
    evidence = media.get("evidence") if isinstance(media, dict) else {}
    return isinstance(evidence, dict) and evidence.get("status") == "needs_work"


def pr_decision(stage: str | None, prs: list[dict]) -> str:
    """create, reuse (PR aberto) ou skip.

    Em progresso/andamento e Corrigir criam quando não há PR aberto. Correção
    com o anterior já mergeado cai em create. PR aberto é reusado nos dois casos.
    """
    if _open_pr(prs):
        return "reuse"
    if stage not in _AUTHOR_STAGES:
        return "skip"
    return "create"


def should_toggle_checklist(project: str, created_new: bool) -> bool:
    return project == "olie" and created_new


# Em progresso → QA/CR (filter 8663): assignee is_not_null. Creator alone does not count.
_ASSIGNEE_ROLES = frozenset({"assignee", "atribuido", "atribuído", "executor"})


def project_has_assignee(project: dict | None) -> bool:
    if not isinstance(project, dict):
        return False
    for user in project.get("users") or []:
        if not isinstance(user, dict):
            continue
        role = str((user.get("pivot") or {}).get("role") or "").strip().lower()
        if role in _ASSIGNEE_ROLES:
            return True
    return False


def project_user_is_assignee(project: dict | None, user_id: str) -> bool:
    """True when user_id is among the card assignees (not creator-only)."""
    want = str(user_id or "").strip()
    if not want or not isinstance(project, dict):
        return False
    for user in project.get("users") or []:
        if not isinstance(user, dict):
            continue
        role = str((user.get("pivot") or {}).get("role") or "").strip().lower()
        if role not in _ASSIGNEE_ROLES:
            continue
        if str(user.get("id") or "").strip() == want:
            return True
    return False


def restriction_needs_assignee(error_text: str) -> bool:
    """True when outgoing_restrictions failed on the Em progresso assignee filter."""
    text = (error_text or "").lower()
    if "8663" in text:
        return True
    if "usuário atribuído" in text or "usuario atribuido" in text:
        return True
    if "assignee" in text and ("is_not_null" in text or "atribu" in text):
        return True
    return False


def _revisor_answer_rows(raw: object) -> list[Any]:
    """Normalize Revisor / Revisor(es) answer JSON into a list of row values."""
    if raw is None:
        return []
    if isinstance(raw, list):
        return list(raw)
    if isinstance(raw, str):
        text = raw.strip()
        if not text or text in ("null", "[]"):
            return []
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            return [text] if text else []
        if isinstance(parsed, list):
            return list(parsed)
        if parsed is None:
            return []
        return [parsed]
    if isinstance(raw, dict):
        return [raw]
    return []


def _revisor_answer_has_user(raw: object) -> bool:
    """True when the Revisor field already holds at least one user id."""
    for row in _revisor_answer_rows(raw):
        if isinstance(row, dict) and str(row.get("id") or "").strip():
            return True
        if isinstance(row, str) and row.strip():
            return True
    return False


def revisor_answer_user_ids(raw: object) -> list[str]:
    """User ids already listed in a Revisor / Revisor(es) answer."""
    out: list[str] = []
    for row in _revisor_answer_rows(raw):
        if isinstance(row, dict):
            uid = str(row.get("id") or "").strip()
            if uid and uid not in out:
                out.append(uid)
        elif isinstance(row, str):
            uid = row.strip()
            if uid and uid not in out:
                out.append(uid)
    return out


def revisor_answer_entries(raw: object) -> list[dict[str, str]]:
    """{id, name} entries from a Revisor answer (keeps names when present)."""
    out: list[dict[str, str]] = []
    seen: set[str] = set()
    for row in _revisor_answer_rows(raw):
        if isinstance(row, dict):
            uid = str(row.get("id") or "").strip()
            if not uid or uid in seen:
                continue
            seen.add(uid)
            out.append({"id": uid, "name": str(row.get("name") or "")})
        elif isinstance(row, str):
            uid = row.strip()
            if not uid or uid in seen:
                continue
            seen.add(uid)
            out.append({"id": uid, "name": ""})
    return out


def project_revisor_answer(
    project: dict | None, *, field_id: int = REVISOR_FIELD_ID
) -> object | None:
    """Raw answer for the Revisor field, or None when missing."""
    if not isinstance(project, dict):
        return None
    for block in project.get("all_forms_answers") or []:
        if not isinstance(block, dict):
            continue
        for ans in block.get("answers") or []:
            if not isinstance(ans, dict):
                continue
            try:
                aid = int(ans.get("id"))
            except (TypeError, ValueError):
                continue
            if aid == int(field_id):
                return ans.get("answer")
    return None


def project_has_revisor(project: dict | None, *, field_id: int = REVISOR_FIELD_ID) -> bool:
    """True when the funnel card form already has Revisor filled."""
    return _revisor_answer_has_user(project_revisor_answer(project, field_id=field_id))


def project_user_is_revisor(
    project: dict | None, user_id: str, *, field_id: int = REVISOR_FIELD_ID
) -> bool:
    """True when user_id is already listed in Revisor / Revisor(es)."""
    want = str(user_id or "").strip()
    if not want:
        return False
    return want in revisor_answer_user_ids(
        project_revisor_answer(project, field_id=field_id)
    )


def restriction_needs_revisor(error_text: str) -> bool:
    """True when QA/CR→Validação / →Corrigir failed on the Revisor filter (8665/8664)."""
    text = (error_text or "").lower()
    if "8665" in text or "8664" in text:
        return True
    if "atribuir o revisor" in text or "atribuir revisor" in text:
        return True
    if "revisor" in text and ("outgoing_restrictions" in text or "incoming_restrictions" in text):
        return True
    return False


def _csv_logins(raw: str) -> list[str]:
    return [x.strip() for x in raw.split(",") if x.strip()]


def load_pr_defaults(path: Path | None = None) -> dict[str, Any]:
    """Optional ~/.config/workvm/pr-defaults.json: assignees / reviewers lists."""
    target = path or Path(
        os.environ.get(
            "WORKVM_PR_DEFAULTS",
            Path.home() / ".config/workvm/pr-defaults.json",
        )
    )
    if not target.is_file():
        return {}
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return data if isinstance(data, dict) else {}


def load_github_login_map(path: Path | None = None) -> dict[str, str]:
    """Optional name/email → GitHub login map (~/.config/workvm/github-logins.json)."""
    target = path or Path(
        os.environ.get(
            "WORKVM_GITHUB_LOGIN_MAP",
            Path.home() / ".config/workvm/github-logins.json",
        )
    )
    if not target.is_file():
        return {}
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    if not isinstance(data, dict):
        return {}
    out: dict[str, str] = {}
    for key, value in data.items():
        if str(key).startswith("_"):
            continue
        if isinstance(value, str) and value.strip():
            out[str(key)] = value.strip()
    return out


def assignee_github_hints(
    project: dict[str, Any] | None,
    *,
    defaults: dict[str, Any] | None = None,
    login_map: dict[str, str] | None = None,
) -> list[str]:
    """GitHub logins for gh --assignee. Env → board map → defaults → @me."""
    raw = os.environ.get("WORKVM_PR_ASSIGNEE", "").strip()
    if raw:
        return _csv_logins(raw)

    mapping = login_map if login_map is not None else load_github_login_map()
    out: list[str] = []
    if isinstance(project, dict):
        for user in project.get("users") or []:
            if not isinstance(user, dict):
                continue
            name = str(user.get("name") or "")
            email = str(user.get("email") or "")
            login = (
                mapping.get(name)
                or mapping.get(email)
                or mapping.get(name.strip().lower())
            )
            if login and login not in out:
                out.append(login)
    if out:
        return out

    cfg = defaults if defaults is not None else load_pr_defaults()
    for login in cfg.get("assignees") or []:
        if isinstance(login, str) and login.strip() and login.strip() not in out:
            out.append(login.strip())
    return out or ["@me"]


def reviewers_from_config(
    exclude: list[str],
    *,
    defaults: dict[str, Any] | None = None,
) -> list[str]:
    """GitHub reviewers for gh --reviewer. Env → pr-defaults.json; never the assignees."""
    ex = {x.strip().lower() for x in exclude if x and x.strip()}
    # @me is the author; never request review from self via that alias.
    ex.add("@me")

    raw = os.environ.get("WORKVM_PR_REVIEWERS", "").strip()
    candidates = _csv_logins(raw) if raw else []
    if not candidates:
        cfg = defaults if defaults is not None else load_pr_defaults()
        for login in cfg.get("reviewers") or []:
            if isinstance(login, str) and login.strip():
                candidates.append(login.strip())

    return [x for x in candidates if x.lower() not in ex]


def commit_entry_for(
    payload: dict | None, repo: str
) -> tuple[str | None, list[str] | None, str | None]:
    """Parse one finalize-commits.json repo entry.

    Problema: Finalize fazia ``git add -A`` e subia lixo dirty (fixtures gerados,
    artefatos de medida). Allowlist opcional limita o commit ao que o agente listou.

    Forms:
      "api-main": "feat(x): …"                         → message, paths=None (add -A)
      "api-main": {"message": "feat(x): …", "paths": […]} → add só paths; dirty fora → erro

    Returns (message, paths_or_None, error).
    """
    if not isinstance(payload, dict):
        return None, None, None
    repos = payload.get("repos")
    if not isinstance(repos, dict):
        return None, None, None
    raw = repos.get(repo)
    if isinstance(raw, str):
        text = raw.strip()
        return (text or None), None, None
    if isinstance(raw, dict):
        msg_raw = raw.get("message")
        if not isinstance(msg_raw, str) or not msg_raw.strip():
            return None, None, "missing message in finalize-commits.json object entry"
        paths_raw = raw.get("paths")
        if paths_raw is None:
            return msg_raw.strip(), None, None
        if not isinstance(paths_raw, list) or not paths_raw:
            return None, None, "paths must be a non-empty list when set"
        paths: list[str] = []
        seen: set[str] = set()
        for item in paths_raw:
            if not isinstance(item, str) or not item.strip():
                return None, None, "paths entries must be non-empty strings"
            normal = item.strip().replace("\\", "/")
            while normal.startswith("./"):
                normal = normal[2:]
            if normal in seen:
                continue
            seen.add(normal)
            paths.append(normal)
        return msg_raw.strip(), paths, None
    if raw is None:
        return None, None, None
    return None, None, "finalize-commits.json repo entry must be a string or object"


def commit_message_for(payload: dict | None, repo: str) -> str | None:
    message, _paths, error = commit_entry_for(payload, repo)
    if error:
        return None
    return message


def commit_paths_for(payload: dict | None, repo: str) -> list[str] | None:
    """Allowlist of paths to ``git add``, or None for legacy ``git add -A``."""
    _message, paths, error = commit_entry_for(payload, repo)
    if error:
        return None
    return paths


def dirty_outside_allowlist(dirty: set[str], allow: list[str]) -> list[str]:
    """Dirty paths not covered by the allowlist (block Finalize commit)."""
    allowed = set(allow)
    return sorted(path for path in dirty if path not in allowed)


def commit_message_problem(message: str | None, repo: str | None = None) -> str | None:
    if not message:
        return "missing commit message in finalize-commits.json"
    first = message.splitlines()[0].strip()
    matched = _CONVENTIONAL.match(first)
    if not matched:
        return "commit subject is not a conventional commit"
    scope = matched.group(2)
    if repo == "api-main" and scope is not None and not _API_MAIN_SCOPE.fullmatch(scope):
        return (
            "api-main CaptainHook scopeCase=lower allows only one lowercase word "
            f"(no hyphens/underscores/camelCase); got {scope!r} — e.g. feat(funnels): …"
        )
    return None


def pr_body(project: str, payload: dict | None, repo: str) -> tuple[str | None, str | None]:
    """(body, error). Olie sem arquivo usa o corpo gerado pelo chamador."""
    text = ""
    repos = payload.get("repos") if isinstance(payload, dict) else None
    if isinstance(repos, dict) and isinstance(repos.get(repo), str):
        text = repos[repo].strip()
    if project in ("locav", "televisao"):
        if not text:
            return None, f"missing pr-bodies.json body for {repo}"
        return text, None
    if text:
        return text, None
    return None, None


def secret_path(path: str) -> bool:
    name = path.replace("\\", "/").rstrip("/").split("/")[-1]
    if name == ".env" or (name.startswith(".env.") and not name.endswith(".example")):
        return True
    return name in {"credentials.json", "id_rsa", "id_ed25519"}


def porcelain_secrets(porcelain: str) -> list[str]:
    found: list[str] = []
    for line in porcelain.splitlines():
        if len(line) < 4:
            continue
        status = line[:2]
        path = line[3:].strip()
        if path.startswith('"') and path.endswith('"') and len(path) >= 2:
            path = path[1:-1]
        if " -> " in path:
            path = path.split(" -> ", 1)[1].strip()
        if not secret_path(path):
            continue
        name = path.replace("\\", "/").rstrip("/").split("/")[-1]
        # .env.testing já versionado guarda a APP_KEY de teste, não um segredo local.
        # Um arquivo novo (??) continua recusado.
        if name == ".env.testing" and status not in {"??", "!!"}:
            continue
        found.append(path)
    return found


def _open_pr(prs: list[dict]) -> dict | None:
    for item in prs:
        if str(item.get("state") or "").upper() == "OPEN":
            return item
    return None


def _slot_matches(slot: str, label: str) -> bool:
    folded = re.sub(r"\s+", " ", (label or "").strip().lower())
    if "pull request" not in folded:
        return False
    if slot == "front":
        return "front" in folded and "meet" not in folded
    if slot == "back":
        return "back" in folded or "api" in folded
    if slot == "meet-front":
        return "meet" in folded and "front" in folded
    if slot == "meet-core":
        return "meet" in folded and "core" in folded
    return False


def merge_url_answer(current: object, url: str) -> str:
    urls: list[str] = []
    parsed: object = current
    if isinstance(current, str) and current.strip().startswith("["):
        try:
            parsed = json.loads(current)
        except json.JSONDecodeError:
            parsed = None
    if isinstance(parsed, list):
        urls = [str(item) for item in parsed if str(item).strip()]
    if url not in urls:
        urls.append(url)
    return json.dumps(urls, ensure_ascii=False)


def pr_field_updates(project: str, answers: list[dict], prs: list[dict]) -> list[dict]:
    """Campos de PR do front/back cujo label existe. Repo sem campo não entra."""
    slots = _PR_SLOT.get(project, {})
    updates: list[dict] = []
    used: set[object] = set()
    for pr in prs:
        repo = str(pr.get("repo") or "")
        url = str(pr.get("url") or "")
        slot = slots.get(repo)
        if not slot or not url:
            continue
        for answer in answers:
            field_id = answer.get("id")
            if field_id in used:
                continue
            if not _slot_matches(slot, str(answer.get("label") or "")):
                continue
            used.add(field_id)
            updates.append(
                {
                    "id": field_id,
                    "repo": repo,
                    "slot": slot,
                    "answer": merge_url_answer(answer.get("answer"), url),
                }
            )
            break
    return updates


def funnel_form_targets(forms_payload: dict[str, Any] | None) -> list[dict[str, Any]]:
    """Targets MCP de formulário no funil (L/T = ProjectFunnelAssignment, não step).

    Problema: Finalize TV/Locav só olhava forms_from_project_funnel_steps →
    Pull Request (front/back) no form do funil ficava written=skipped.
    """
    if not isinstance(forms_payload, dict):
        return []
    groups = forms_payload.get("forms") if isinstance(forms_payload.get("forms"), dict) else forms_payload
    if not isinstance(groups, dict):
        return []
    out: list[dict[str, Any]] = []
    for key in (
        "forms_from_project_funnel",
        "forms_from_project_funnel_steps",
        "forms_from_project_loose_forms",
    ):
        for item in groups.get(key) or []:
            if isinstance(item, dict):
                out.append(item)
    return out


def audit_bodies_for(payload: dict | None) -> dict[str, str]:
    """finalize-audit.json → {repo: markdown body}."""
    if not isinstance(payload, dict):
        return {}
    repos = payload.get("repos")
    if not isinstance(repos, dict):
        return {}
    out: dict[str, str] = {}
    for name, body in repos.items():
        if isinstance(name, str) and isinstance(body, str) and body.strip():
            out[name] = body.strip()
    return out


def push_stderr_is_non_fast_forward(stderr: str) -> bool:
    """True when git push failed because the tip diverged (typical after rebase)."""
    text = (stderr or "").lower()
    if "non-fast-forward" in text:
        return True
    if "failed to push some refs" in text and (
        "fetch first" in text or "updates were rejected" in text
    ):
        return True
    return False


def allow_force_with_lease(branch: str) -> bool:
    """Card branches only — never rewrite develop/preview/main/master."""
    name = (branch or "").strip()
    return bool(name) and name not in PROTECTED_PUSH_BRANCHES
