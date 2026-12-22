#!/usr/bin/env python3
"""Pre-QA mechanical runner: commitlint, gh PR, checklist, forms, move, media, Resolve.

Problema: pre-qa.md misturava UX/docs/evidência com I/O (gh, board). Manager
roda isto; o agente só grava textos (commits/PR body/evidence/audit) —
lib/pre_qa/ARTIFACT.md.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lib"))

from dev_funnel import load as load_funnel  # noqa: E402
from olie_dev_funnel import (  # noqa: E402
    DOCS_FIELD_DETAIL,
    DOCS_FIELD_RADIO,
    DOCS_FORM_ID,
    PRE_QA_DOCS_FILENAME,
)
from format.plan import parse_porcelain  # noqa: E402
from scribe.plan import is_scribe_path, non_scribe_paths  # noqa: E402
from pre_qa.plan import (  # noqa: E402
    AUDIT_FILENAME,
    COMMIT_FILENAME,
    DECISIONS_FILENAME,
    EVIDENCE_FILENAME,
    NOTEBOOK_COMO_VALIDAR_FILENAME,
    NOTEBOOK_COMO_VALIDAR_PAGE_NAME,
    PR_BODY_FILENAME,
    REVIEW_OUTCOME_FILENAME,
    SKIP_GATES_FILENAME,
    allow_force_with_lease,
    all_repos_for,
    assignee_github_hints,
    audit_bodies_for,
    author_handoff_blocker,
    base_branch,
    commit_entry_for,
    commit_message_problem,
    dirty_outside_allowlist,
    find_notebook_page_id,
    funnel_form_targets,
    handoff_kind,
    is_private_test_repo,
    parse_notebook_como_validar,
    pick_stage,
    porcelain_secrets,
    pr_body,
    pr_approve_outcome,
    pr_decision,
    pr_field_updates,
    previous_author_evidence_gap,
    private_test_base,
    push_stderr_is_non_fast_forward,
    repos_for,
    resolve_repo_path,
    restriction_needs_assignee,
    restriction_needs_revisor,
    review_destination,
    reviewers_from_config,
    should_toggle_checklist,
    skipped_gates_from_payload,
    tests_gate_blocks,
    typecheck_blocks,
)
from pre_qa.mgmt import (  # noqa: E402
    ensure_board_assignee,
    ensure_board_revisor,
    get_project_details,
    get_project_http,
    project_for_handoff,
    load_mcp_token,
    load_mgmt_token,
    mcp_call,
    move_project_http,
    move_project_mcp,
    toggle_checklist,
)

ARTIFACT_VERSION = 1

QA_STEP_NAMES = ("qa/cr", "qa / cr", "quality-review")
PR_CHECKLIST_NAMES = ("pull request criado", "pull request created")
DOCS_LABEL_HINTS = (
    "documentação do api-main",
    "documentacao do api-main",
    "postman",
    "atualizar a documentação",
)


def run(
    cmd: list[str],
    *,
    cwd: Path | None = None,
    check: bool = False,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        check=check,
        capture_output=True,
        text=True,
        env=env,
    )


def yarn_forward_shim_dir() -> Path:
    """Dir with a `yarn` shim that execs argv[1] from PATH (for husky commit-msg).

    Host-card Finalize often has no real yarn (mise/corepack absent). olie-fronts
    `.husky/commit-msg` runs `yarn commitlint --edit`; with repo
    `node_modules/.bin` prepended, the shim forwards to local commitlint.
    """
    cache = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "workvm" / "bin"
    cache.mkdir(parents=True, exist_ok=True)
    shim = cache / "yarn"
    body = (
        "#!/bin/sh\n"
        "# workvm Finalize: forward `yarn <cmd>` to <cmd> on PATH\n"
        'if [ "$#" -lt 1 ]; then\n'
        '  echo "workvm yarn shim: missing command" >&2\n'
        "  exit 127\n"
        "fi\n"
        "cmd=$1\n"
        "shift\n"
        'if command -v "$cmd" >/dev/null 2>&1; then\n'
        '  exec "$cmd" "$@"\n'
        "fi\n"
        'echo "workvm yarn shim: $cmd not found on PATH" >&2\n'
        "exit 127\n"
    )
    if not shim.is_file() or shim.read_text(encoding="utf-8") != body:
        shim.write_text(body, encoding="utf-8")
        shim.chmod(0o755)
    return cache


def commit_env_for(repo: Path) -> dict[str, str]:
    """PATH for git commit hooks: repo node_modules/.bin + yarn forward shim."""
    env = os.environ.copy()
    parts: list[str] = []
    nm_bin = repo / "node_modules" / ".bin"
    if nm_bin.is_dir():
        parts.append(str(nm_bin))
    parts.append(str(yarn_forward_shim_dir()))
    existing = env.get("PATH", "")
    env["PATH"] = ":".join([*parts, existing]) if existing else ":".join(parts)
    return env


def norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip().lower())


def find_qa_step(
    project_http: dict[str, Any], *, project: str = "olie"
) -> dict[str, Any] | None:
    qa_id = load_funnel(project).STEPS["QA/CR"]
    for funnel in project_http.get("funnels") or []:
        for step in funnel.get("steps") or []:
            try:
                if int(step.get("id")) == qa_id:
                    return step
            except (TypeError, ValueError):
                pass
            name = norm(str(step.get("name") or ""))
            if name in QA_STEP_NAMES or name.replace(" ", "") == "qa/cr":
                return step
    return None


def find_checklist(step: dict[str, Any]) -> dict[str, Any] | None:
    for ch in step.get("checklists") or []:
        if norm(str(ch.get("name") or "")) in PR_CHECKLIST_NAMES:
            return ch
    return None


def branch_from_forms(project: dict[str, Any]) -> str | None:
    for block in project.get("all_forms_answers") or []:
        for ans in block.get("answers") or []:
            if norm(str(ans.get("label") or "")) == "branch":
                val = ans.get("answer")
                if isinstance(val, str) and val.strip():
                    return val.strip()
                if isinstance(val, list) and val:
                    return str(val[0]).strip()
    return None


def label_from_branch(branch: str) -> str | None:
    prefix = branch.split("/", 1)[0].lower() if "/" in branch else ""
    # Map to labels that exist on olie-ai/* (GitHub defaults + common); never invent
    # repo-specific names like "feature" — api-main only has enhancement/bug/….
    mapping = {
        "feature": "enhancement",
        "feat": "enhancement",
        "fix": "bug",
        "bugfix": "bug",
        "hotfix": "bug",
        "chore": None,
        "refactor": None,
        "docs": "documentation",
        "test": None,
    }
    return mapping.get(prefix)


def detect_repos(worktree: Path, branch: str, project: str) -> list[dict[str, Any]]:
    found: list[dict[str, Any]] = []
    product_base = base_branch(project)
    for name in all_repos_for(project):
        private = is_private_test_repo(name)
        path = resolve_repo_path(worktree, name, private=private)
        if path is None:
            continue
        cur = run(["git", "-C", str(path), "branch", "--show-current"]).stdout.strip()
        # also accept detached if HEAD matches branch tip name via describe
        on_branch = cur == branch
        if not on_branch:
            # check if branch exists locally/remotely
            has_local = run(["git", "-C", str(path), "show-ref", "--verify", "--quiet", f"refs/heads/{branch}"]).returncode == 0
            has_remote = run(["git", "-C", str(path), "show-ref", "--verify", "--quiet", f"refs/remotes/origin/{branch}"]).returncode == 0
            if not has_local and not has_remote:
                continue
        remote = run(["git", "-C", str(path), "remote", "get-url", "origin"]).stdout.strip()
        tip = run(["git", "-C", str(path), "rev-parse", "HEAD"]).stdout.strip()
        base = private_test_base(name) if private else product_base
        ahead = run(["git", "-C", str(path), "rev-list", "--count", f"origin/{base}..HEAD"]).stdout.strip()
        try:
            ahead_n = int(ahead or "0")
        except ValueError:
            ahead_n = 0
        # only include if card branch checked out OR has commits vs base on that branch
        if not on_branch and ahead_n == 0:
            # switch check: log on branch vs base
            cnt = run(
                ["git", "-C", str(path), "rev-list", "--count", f"origin/{base}..origin/{branch}"]
            )
            try:
                ahead_n = int(cnt.stdout.strip() or "0")
            except ValueError:
                ahead_n = 0
            if ahead_n == 0 and not on_branch:
                continue
        found.append(
            {
                "name": name,
                "path": str(path),
                "branch": branch,
                "current_branch": cur or "(detached)",
                "on_card_branch": on_branch,
                "remote": remote,
                "tip": tip,
                "base": base,
                "commits_ahead": ahead_n,
                "private_test": private,
            }
        )
    return found


def repo_slug(remote: str) -> str | None:
    # git@github.com:olie-ai/api-main.git / https://github.com/olie-ai/api-main.git
    m = re.search(r"github\.com[:/]([^/]+)/([^/.]+)(?:\.git)?$", remote)
    if not m:
        return None
    return f"{m.group(1)}/{m.group(2)}"


def lint_commits(repo: dict[str, Any]) -> dict[str, Any]:
    path = Path(repo["path"])
    base = repo["base"]
    name = repo["name"]
    # ensure origin/base
    run(["git", "-C", str(path), "fetch", "origin", base, repo["branch"]], check=False)
    base_sha = run(["git", "-C", str(path), "rev-parse", f"origin/{base}"]).stdout.strip()
    head_sha = run(["git", "-C", str(path), "rev-parse", "HEAD"]).stdout.strip()
    if repo["current_branch"] != repo["branch"]:
        # lint the card branch tip if present
        alt = run(["git", "-C", str(path), "rev-parse", f"origin/{repo['branch']}"]
                  if run(["git", "-C", str(path), "show-ref", "--verify", "--quiet", f"refs/remotes/origin/{repo['branch']}"]).returncode == 0
                  else ["git", "-C", str(path), "rev-parse", repo["branch"]])
        if alt.returncode == 0 and alt.stdout.strip():
            head_sha = alt.stdout.strip()

    shas = run(
        ["git", "-C", str(path), "log", "--no-merges", "--format=%H", f"{base_sha}..{head_sha}"]
    ).stdout.splitlines()
    result: dict[str, Any] = {
        "base_sha": base_sha,
        "head_sha": head_sha,
        "commit_count": len(shas),
        "ok": True,
        "failures": [],
        "tool": None,
    }
    if not shas:
        result["ok"] = True
        result["tool"] = "none"
        result["note"] = "no non-merge commits in range"
        return result

    if name == "api-main":
        result["tool"] = "captainhook"
        hook = ROOT / "bin" / "workvm-host-card-captainhook"
        for sha in shas:
            msg = run(["git", "-C", str(path), "log", "-1", "--format=%B", sha]).stdout
            msg_file = Path(f"/tmp/workvm-pre-qa-msg-{sha[:12]}")
            msg_file.write_text(msg, encoding="utf-8")
            env = os.environ.copy()
            # CaptainHook resolves the PHP container from this path when cwd ≠ worktree
            # (manager Pre-QA runs outside api-main). See workvm-host-card-captainhook.
            env["WORKVM_HOST_CARD_API_MAIN"] = str(path)
            # Also derive card id when path matches host-cards/<project>/<id>/...
            m = re.search(r"/host-cards/[^/]+/([^/]+)/", str(path))
            if m:
                env.setdefault("WORKVM_HOST_CARD_ID", m.group(1))
            cp = subprocess.run(
                [str(hook), "commit-msg", str(msg_file)],
                capture_output=True,
                text=True,
                env=env,
                cwd=str(path),
            )
            msg_file.unlink(missing_ok=True)
            if cp.returncode != 0:
                result["ok"] = False
                result["failures"].append(
                    {
                        "sha": sha[:12],
                        "subject": msg.splitlines()[0] if msg else "",
                        "stderr": (cp.stderr or cp.stdout or "")[:500],
                    }
                )
        return result

    if name == "olie-fronts":
        result["tool"] = "commitlint"
        # Prefer host node_modules
        commitlint = path / "node_modules" / ".bin" / "commitlint"
        if commitlint.is_file():
            cp = run(
                [str(commitlint), "--from", base_sha, "--to", head_sha, "--verbose"],
                cwd=path,
            )
        else:
            # docker fallback if container exists
            cp = run(
                [
                    "docker",
                    "container",
                    "exec",
                    "-i",
                    "olie-front-management",
                    "yarn",
                    "commitlint",
                    "--from",
                    base_sha,
                    "--to",
                    head_sha,
                    "--verbose",
                ]
            )
        if cp.returncode != 0:
            result["ok"] = False
            result["failures"].append({"stderr": (cp.stderr or cp.stdout or "")[:800]})
        return result

    result["tool"] = "hard-rules-only"
    result["note"] = "no repo commit linter wired; apply conventional hard rules in agent review"
    return result


def list_prs(slug: str, branch: str) -> list[dict[str, Any]]:
    cp = run(
        [
            "gh",
            "pr",
            "list",
            "--repo",
            slug,
            "--head",
            branch,
            "--state",
            "all",
            "--json",
            "number,url,title,baseRefName,state",
            "--limit",
            "20",
        ]
    )
    if cp.returncode != 0:
        return []
    try:
        items = json.loads(cp.stdout or "[]")
    except json.JSONDecodeError:
        return []
    if not isinstance(items, list):
        return []
    items.sort(key=lambda it: int(it.get("number") or 0), reverse=True)
    return [it for it in items if isinstance(it, dict)]


def approve_open_prs(repos: list[dict[str, Any]], *, dry_run: bool) -> list[dict[str, Any]]:
    """Approve each open card-branch PR. Colleague Pass only — agent does not call gh."""
    out: list[dict[str, Any]] = []
    for repo in repos:
        if repo.get("private_test") or is_private_test_repo(str(repo.get("name") or "")):
            out.append(
                {
                    "repo": repo.get("name"),
                    "status": "skipped",
                    "reason": "private test suite — no company PR approve",
                }
            )
            continue
        slug = repo_slug(repo.get("remote") or "")
        item: dict[str, Any] = {
            "repo": repo.get("name"),
            "slug": slug,
            "branch": repo.get("branch"),
        }
        if not slug:
            item["status"] = "skipped"
            item["reason"] = "no github slug"
            out.append(item)
            continue
        prs = list_prs(slug, str(repo.get("branch") or ""))
        open_pr = next(
            (it for it in prs if str(it.get("state") or "").upper() == "OPEN"),
            None,
        )
        if not open_pr:
            item["status"] = "skipped"
            item["reason"] = "no open pull request"
            out.append(item)
            continue
        item["number"] = open_pr.get("number")
        item["url"] = open_pr.get("url")
        if dry_run:
            item["status"] = "would_approve"
            out.append(item)
            continue
        cp = run(
            [
                "gh",
                "pr",
                "review",
                str(open_pr.get("number")),
                "--repo",
                slug,
                "--approve",
                "--body",
                "Colleague review Pass.",
            ]
        )
        blob = (cp.stderr or "") + (cp.stdout or "")
        item["review_exit"] = cp.returncode
        item["status"] = pr_approve_outcome(cp.returncode, blob)
        if item["status"] == "needs_work":
            item["error"] = blob[:400]
        elif item["status"] == "skipped":
            item["reason"] = blob[:200]
        out.append(item)
    return out


def approvals_blocker(items: list[dict[str, Any]]) -> str | None:
    bad = [it for it in items if it.get("status") == "needs_work"]
    if not bad:
        return None
    return "; ".join(
        f"{it.get('repo')}: {it.get('error') or 'approve failed'}" for it in bad
    )


def existing_pr(slug: str, branch: str) -> dict[str, Any] | None:
    items = list_prs(slug, branch)
    for it in items:
        if str(it.get("state") or "").upper() == "OPEN":
            return it
    return items[0] if items else None


def ensure_pr_people(
    slug: str,
    number: Any,
    *,
    assignees: list[str],
    reviewers: list[str],
    label: str | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    """Idempotent gh pr edit --add-assignee / --add-reviewer (and optional label)."""
    meta: dict[str, Any] = {
        "assignees": list(assignees),
        "reviewers": list(reviewers),
    }
    if number is None:
        meta["status"] = "skipped"
        meta["reason"] = "missing pr number"
        return meta
    if dry_run:
        meta["status"] = "would_edit"
        return meta
    if not assignees and not reviewers and not label:
        meta["status"] = "skipped"
        meta["reason"] = "nothing to add"
        return meta
    edit_cmd = ["gh", "pr", "edit", str(number), "--repo", slug]
    for a in assignees:
        edit_cmd.extend(["--add-assignee", a])
    for r in reviewers:
        edit_cmd.extend(["--add-reviewer", r])
    if label:
        edit_cmd.extend(["--add-label", label])
    cp = run(edit_cmd)
    meta["edit_exit"] = cp.returncode
    if cp.returncode != 0:
        meta["status"] = "needs_work"
        meta["edit_stderr"] = (cp.stderr or "")[:400]
        return meta
    meta["status"] = "ok"
    return meta


def create_or_edit_pr(
    repo: dict[str, Any],
    *,
    code: str,
    assignees: list[str],
    reviewers: list[str],
    dry_run: bool,
    decision: str,
    body: str,
    known_prs: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    slug = repo_slug(repo["remote"] or "")
    out: dict[str, Any] = {
        "repo": repo["name"],
        "slug": slug,
        "branch": repo["branch"],
        "assignees": list(assignees),
        "reviewers": list(reviewers),
    }
    if not slug:
        out["status"] = "error"
        out["error"] = "cannot parse github slug from remote"
        return out

    label = label_from_branch(repo["branch"])
    title = f"{code}: {repo['name']} handoff"
    prs = known_prs if known_prs is not None else list_prs(slug, repo["branch"])
    open_pr = next((it for it in prs if str(it.get("state") or "").upper() == "OPEN"), None)

    if decision == "skip":
        out["status"] = "skipped"
        out["reason"] = "no pull request for this handoff"
        return out

    if not dry_run:
        pushed = push_card_branch(repo["path"], repo["branch"])
        out.update(pushed)
        if pushed.get("status") == "needs_work":
            return out

    if decision == "reuse" or open_pr:
        existing = open_pr
        if not existing:
            out["status"] = "needs_work"
            out["error"] = "expected an open pull request"
            return out
        out["status"] = "exists"
        out["number"] = existing.get("number")
        out["url"] = existing.get("url")
        if decision != "reuse":
            out["reason"] = "open pull request already exists"
        out["people"] = ensure_pr_people(
            slug,
            existing.get("number"),
            assignees=assignees,
            reviewers=reviewers,
            label=label,
            dry_run=dry_run,
        )
        if out["people"].get("status") == "needs_work":
            out["status"] = "needs_work"
            out["error"] = "gh pr edit assignees/reviewers failed"
        return out

    if dry_run:
        out["status"] = "would_create"
        out["title"] = title
        out["label"] = label
        return out

    cmd = [
        "gh",
        "pr",
        "create",
        "--repo",
        slug,
        "--base",
        repo["base"],
        "--head",
        repo["branch"],
        "--title",
        title,
        "--body",
        body,
    ]
    for a in assignees:
        cmd.extend(["--assignee", a])
    if reviewers:
        cmd.append("--reviewer")
        cmd.append(",".join(reviewers))
    if label:
        cmd.extend(["--label", label])
    cp = run(cmd)
    # Missing label must not block the PR (DOP-1138: "feature" did not exist on api-main).
    if cp.returncode != 0 and label and "not found" in (cp.stderr or "").lower():
        cmd_retry = [
            "gh",
            "pr",
            "create",
            "--repo",
            slug,
            "--base",
            repo["base"],
            "--head",
            repo["branch"],
            "--title",
            title,
            "--body",
            body,
        ]
        for a in assignees:
            cmd_retry.extend(["--assignee", a])
        if reviewers:
            cmd_retry.append("--reviewer")
            cmd_retry.append(",".join(reviewers))
        cp = run(cmd_retry)
        out["label_skipped"] = label
    out["create_exit"] = cp.returncode
    out["stdout"] = (cp.stdout or "").strip()
    out["stderr"] = (cp.stderr or "")[:500]
    if cp.returncode != 0:
        out["status"] = "needs_work"
        out["error"] = "gh pr create failed"
        return out
    out["status"] = "created"
    out["url"] = out["stdout"].splitlines()[-1] if out["stdout"] else None
    # re-list for number
    again = existing_pr(slug, repo["branch"])
    if again:
        out["number"] = again.get("number")
        out["url"] = again.get("url") or out["url"]
    # create flags can silently skip people; ensure via edit
    out["people"] = ensure_pr_people(
        slug,
        out.get("number"),
        assignees=assignees,
        reviewers=reviewers,
        dry_run=False,
    )
    if out["people"].get("status") == "needs_work":
        out["status"] = "needs_work"
        out["error"] = "gh pr edit assignees/reviewers failed"
    return out


def _resolve_card_spec_dir(root: Path, code: str) -> Path | None:
    """Find cards/<CODE> even when menu/tsv case differs from Card Spec (UPPERCASE)."""
    if not root.is_dir():
        return None
    want = code.casefold()
    candidates = [root / code, root / code.upper()]
    try:
        for child in root.iterdir():
            if child.is_dir() and child.name.casefold() == want:
                candidates.append(child)
    except OSError:
        pass
    seen: set[Path] = set()
    for candidate in candidates:
        try:
            resolved = candidate.resolve()
        except OSError:
            continue
        if resolved in seen:
            continue
        seen.add(resolved)
        if (resolved / PRE_QA_DOCS_FILENAME).is_file() or (resolved / "project.md").is_file() or (resolved / COMMIT_FILENAME).is_file() or (resolved / PR_BODY_FILENAME).is_file() or (resolved / REVIEW_OUTCOME_FILENAME).is_file():
            return resolved
    return None


def load_card_json(
    project: str,
    code: str,
    filename: str,
    cards_root: Path | None = None,
) -> dict[str, Any] | None:
    """Read a JSON file the agent saved under <project>/cards/<CODE>/."""
    roots: list[Path] = []
    if cards_root is not None:
        roots.append(cards_root)
    roots.append(ROOT / project / "cards")
    roots.append(Path.home() / "git" / project / "cards")
    for env_key in ("WORKVM_CARD_SPEC_ROOT", "GIT_ROOT"):
        raw = os.environ.get(env_key)
        if raw:
            roots.append(Path(raw) / project / "cards")
    seen: set[Path] = set()
    for root in roots:
        card_dir = _resolve_card_spec_dir(root, code)
        if card_dir is None:
            continue
        path = (card_dir / filename).resolve()
        if path in seen:
            continue
        seen.add(path)
        if not path.is_file():
            continue
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            return {"status": "error", "error": f"bad {path}: {e}", "path": str(path)}
        if isinstance(data, dict):
            data = dict(data)
            data["_path"] = str(path)
            return data
    return None


def funnel_step_names(*sources: dict[str, Any]) -> list[str]:
    names: list[str] = []
    for src in sources:
        for step in src.get("funnel_steps") or []:
            if isinstance(step, dict) and step.get("name"):
                names.append(str(step["name"]))
        for key in ("funnel_step", "current_step"):
            one = src.get(key)
            if isinstance(one, dict) and one.get("name"):
                names.append(str(one["name"]))
    return names


def find_named_step(
    project_http: dict[str, Any],
    canonical: str,
    *,
    project: str = "olie",
) -> dict[str, Any] | None:
    normalize = load_funnel(project).normalize_step_name
    for funnel in project_http.get("funnels") or []:
        for step in funnel.get("steps") or []:
            if normalize(str(step.get("name") or "")) == canonical:
                return step
    return None


_PRIVATE_SUITE_PROTECTED_BRANCHES = frozenset({"main", "master", "develop", "preview"})


def align_private_suite_to_card_branch(path: Path, branch: str) -> str | None:
    """Put a private suite clone on the card branch. Returns an error or None.

    Problema: ensure cai em ``main`` quando a suíte ainda não tem a branch do
    card. ``commit_dirty_repos`` pulava checkout ≠ card branch e o Finalize
    seguia pass, deixando specs do revisor sem commit.
    """
    if not branch or branch in _PRIVATE_SUITE_PROTECTED_BRANCHES:
        return f"refusing to use {branch!r} as private suite card branch"
    current = run(["git", "-C", str(path), "branch", "--show-current"]).stdout.strip()
    if current == branch:
        return None
    has_local = (
        run(
            ["git", "-C", str(path), "show-ref", "--verify", "--quiet", f"refs/heads/{branch}"]
        ).returncode
        == 0
    )
    has_remote = (
        run(
            [
                "git",
                "-C",
                str(path),
                "show-ref",
                "--verify",
                "--quiet",
                f"refs/remotes/origin/{branch}",
            ]
        ).returncode
        == 0
    )
    if has_local:
        checked = run(["git", "-C", str(path), "checkout", branch])
    elif has_remote:
        checked = run(["git", "-C", str(path), "checkout", "-B", branch, f"origin/{branch}"])
    else:
        checked = run(["git", "-C", str(path), "checkout", "-B", branch])
    if checked.returncode != 0:
        err = ((checked.stderr or "") + (checked.stdout or "")).strip()
        return err[:400] or f"could not checkout private suite onto {branch}"
    now = run(["git", "-C", str(path), "branch", "--show-current"]).stdout.strip()
    if now != branch:
        return f"private suite still on {now or '(detached)'}; expected {branch}"
    return None


def commit_dirty_repos(
    *,
    project: str,
    code: str,
    worktree: Path,
    branch: str,
    cards_root: Path | None,
    dry_run: bool,
) -> list[dict[str, Any]]:
    payload = load_card_json(project, code, COMMIT_FILENAME, cards_root)
    if payload and payload.get("status") == "error":
        return [{"repo": "*", "status": "needs_work", "error": payload.get("error")}]
    results: list[dict[str, Any]] = []
    for name in all_repos_for(project):
        private = is_private_test_repo(name)
        path = resolve_repo_path(worktree, name, private=private)
        if path is None:
            continue
        current = run(["git", "-C", str(path), "branch", "--show-current"]).stdout.strip()
        porcelain = run(["git", "-C", str(path), "status", "--porcelain"]).stdout
        if current != branch:
            # Product clones on the wrong branch stay skipped (shared TV/Locav).
            # Private suites often sit on main until the card branch exists.
            if not private or not porcelain.strip():
                continue
            if dry_run:
                align_error = None
            else:
                align_error = align_private_suite_to_card_branch(path, branch)
            if align_error:
                results.append(
                    {
                        "repo": name,
                        "status": "needs_work",
                        "error": align_error,
                        "private_test": True,
                    }
                )
                continue
            current = branch
            if not dry_run:
                porcelain = run(["git", "-C", str(path), "status", "--porcelain"]).stdout
        if not porcelain.strip():
            results.append(
                {
                    "repo": name,
                    "status": "clean",
                    **({"private_test": True} if private else {}),
                }
            )
            continue
        dirty = parse_porcelain(porcelain)
        # Televisão: saída Scribe fica para workvm-host-card-scribe (commit próprio).
        product_paths: list[str] | None = None
        if project == "televisao" and name == "televisao-api":
            product_paths = non_scribe_paths(dirty)
            if not product_paths:
                results.append(
                    {
                        "repo": name,
                        "status": "clean",
                        "note": "only Scribe output dirty; deferred to scribe commit",
                    }
                )
                continue
        secrets = porcelain_secrets(porcelain)
        if secrets:
            # Ignore secrets that are only under deferred Scribe paths.
            if product_paths is not None:
                secrets = [s for s in secrets if not is_scribe_path(s)]
            if secrets:
                results.append(
                    {
                        "repo": name,
                        "status": "needs_work",
                        "error": "refusing to commit secrets",
                        "paths": secrets,
                    }
                )
                continue
        message, allow_paths, entry_error = commit_entry_for(payload, name)
        if entry_error:
            results.append({"repo": name, "status": "needs_work", "error": entry_error})
            continue
        problem = commit_message_problem(message, name)
        if problem:
            results.append({"repo": name, "status": "needs_work", "error": problem})
            continue
        # Optional allowlist: commit only listed paths; leftover dirty aborts.
        if allow_paths is not None:
            scope = set(product_paths) if product_paths is not None else set(dirty)
            leftover = dirty_outside_allowlist(scope, allow_paths)
            if leftover:
                results.append(
                    {
                        "repo": name,
                        "status": "needs_work",
                        "error": (
                            "dirty paths outside finalize-commits.json allowlist — "
                            "add them to paths[] or clean the working tree"
                        ),
                        "paths": leftover,
                    }
                )
                continue
            product_paths = [p for p in allow_paths if p in scope]
            if not product_paths:
                results.append(
                    {
                        "repo": name,
                        "status": "needs_work",
                        "error": "allowlist paths are not dirty in this repo",
                        "paths": allow_paths,
                    }
                )
                continue
        if dry_run:
            results.append(
                {
                    "repo": name,
                    "status": "would_commit",
                    **({"paths": product_paths} if product_paths is not None else {}),
                    **({"private_test": True} if private else {}),
                }
            )
            continue
        if product_paths is not None:
            added = run(["git", "-C", str(path), "add", "--", *product_paths])
        else:
            added = run(["git", "-C", str(path), "add", "-A"])
        if added.returncode != 0:
            results.append(
                {
                    "repo": name,
                    "status": "needs_work",
                    "error": "git add failed",
                    "stderr": (added.stderr or "")[:400],
                }
            )
            continue
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False)
        msg_path = handle.name
        handle.write(message or "")
        if not (message or "").endswith("\n"):
            handle.write("\n")
        handle.close()
        try:
            committed = run(
                ["git", "-C", str(path), "commit", "-F", msg_path],
                env=commit_env_for(path),
            )
        finally:
            os.unlink(msg_path)
        if committed.returncode != 0:
            results.append(
                {
                    "repo": name,
                    "status": "needs_work",
                    "error": "git commit failed",
                    "stderr": (committed.stderr or "")[:400],
                }
            )
            continue
        results.append(
            {
                "repo": name,
                "status": "committed",
                **({"private_test": True} if private else {}),
            }
        )
    return results


def run_format(project: str, code: str, dry_run: bool) -> dict[str, Any]:
    if dry_run:
        return {"status": "skipped", "reason": "dry-run"}
    script = ROOT / "bin" / "workvm-host-card-format"
    cp = run(["bash", str(script), "--project", project, "--code", code])
    output = ((cp.stdout or "") + "\n" + (cp.stderr or "")).strip()
    if cp.returncode != 0:
        return {"status": "needs_work", "exit": cp.returncode, "output": output[-500:]}
    return {"status": "ok", "exit": 0, "output": output[-500:]}


def run_scribe(project: str, code: str, dry_run: bool) -> dict[str, Any]:
    """Televisão only: regenerate Scribe and commit output separately from Format."""
    if project != "televisao":
        return {"status": "skipped", "reason": "not televisao"}
    if dry_run:
        return {"status": "skipped", "reason": "dry-run"}
    script = ROOT / "bin" / "workvm-host-card-scribe"
    cp = run(["bash", str(script), "--project", project, "--code", code])
    output = ((cp.stdout or "") + "\n" + (cp.stderr or "")).strip()
    if cp.returncode != 0:
        return {"status": "needs_work", "exit": cp.returncode, "output": output[-500:]}
    return {"status": "ok", "exit": 0, "output": output[-500:]}


def tip_changed_after_handoff(
    commits: list[dict[str, Any]],
    format_result: dict[str, Any] | None,
    scribe_result: dict[str, Any] | None,
) -> bool:
    made_commits = any(
        item.get("status") in ("committed", "would_commit") for item in commits
    )
    format_ok = (format_result or {}).get("status") == "ok"
    scribe_ok = (scribe_result or {}).get("status") == "ok"
    return bool(made_commits or format_ok or scribe_ok)


def resolve_handoff_branch(
    project: dict[str, Any],
    project_http: dict[str, Any],
    *,
    worktree: Path,
    project_name: str,
) -> str | None:
    branch = branch_from_forms(project) or branch_from_forms(project_http)
    if branch:
        return branch
    for name in repos_for(project_name):
        path = worktree / name
        if not (path / ".git").exists():
            continue
        current = run(["git", "-C", str(path), "branch", "--show-current"]).stdout.strip()
        if current and current not in ("develop", "preview", "master", "main"):
            return current
    return None


def branch_diverged_from_remote(repo_path: str, branch: str) -> bool:
    """True when HEAD and origin/<branch> share no ancestry either way (rebase tip).

    Behind-only (HEAD ancestor of remote) must not force — that would drop remote commits.
    """
    remote_ref = f"refs/remotes/origin/{branch}"
    show = run(["git", "-C", repo_path, "rev-parse", "--verify", remote_ref])
    if show.returncode != 0:
        return False
    head_in_remote = run(
        ["git", "-C", repo_path, "merge-base", "--is-ancestor", "HEAD", remote_ref],
    )
    remote_in_head = run(
        ["git", "-C", repo_path, "merge-base", "--is-ancestor", remote_ref, "HEAD"],
    )
    return head_in_remote.returncode != 0 and remote_in_head.returncode != 0


def push_card_branch(repo_path: str, branch: str) -> dict[str, Any]:
    """Push HEAD to origin/<branch>; on NFF after rebase, retry --force-with-lease.

    Problema: correção faz rebase em develop e o tip diverge do remoto; Finalize
    só dava `git push` e saía needs_work (non-fast-forward).

    Locav/TV shared clones often sit on preview while the card branch exists
    only on origin. `git push HEAD:<branch>` would rewrite the remote feature
    tip with preview; `git push origin <branch>` fails without a local ref
    (src refspec). Skip in that case — open PR already tracks origin/<branch>.
    """
    out: dict[str, Any] = {"status": "ok"}
    current = run(["git", "-C", repo_path, "branch", "--show-current"]).stdout.strip()
    has_local = (
        run(
            ["git", "-C", repo_path, "show-ref", "--verify", "--quiet", f"refs/heads/{branch}"]
        ).returncode
        == 0
    )
    if current != branch and not has_local:
        out["status"] = "skipped"
        out["reason"] = (
            f"clone on {current or '(detached)'}; no local {branch} — "
            "refuse push that would rewrite remote tip from wrong HEAD"
        )
        return out
    push = run(
        ["git", "-C", repo_path, "push", "-u", "origin", f"HEAD:{branch}"],
    )
    out["push_exit"] = push.returncode
    if push.returncode == 0:
        return out

    push2 = run(
        ["git", "-C", repo_path, "push", "-u", "origin", branch],
    )
    out["push_exit"] = push2.returncode
    stderr = push2.stderr or push.stderr or ""
    out["push_stderr"] = stderr[:400]
    if push2.returncode == 0:
        return out

    if not (
        allow_force_with_lease(branch) and push_stderr_is_non_fast_forward(stderr)
    ):
        out["status"] = "needs_work"
        out["error"] = "git push failed"
        return out

    fetch = run(["git", "-C", repo_path, "fetch", "origin", branch])
    if fetch.returncode != 0:
        out["status"] = "needs_work"
        out["error"] = "git fetch before force-with-lease failed"
        out["push_stderr"] = (fetch.stderr or stderr)[:400]
        return out

    if not branch_diverged_from_remote(repo_path, branch):
        out["status"] = "needs_work"
        out["error"] = "git push failed (not diverged; refuse force-with-lease)"
        return out

    lease = run(
        [
            "git",
            "-C",
            repo_path,
            "push",
            "--force-with-lease",
            "-u",
            "origin",
            f"HEAD:{branch}",
        ],
    )
    out["push_exit"] = lease.returncode
    out["push_stderr"] = (lease.stderr or stderr)[:400]
    out["force_with_lease"] = True
    if lease.returncode == 0:
        out["status"] = "ok"
        return out
    out["status"] = "needs_work"
    out["error"] = "git push --force-with-lease failed"
    return out


def push_repos(repos: list[dict[str, Any]], *, dry_run: bool) -> list[dict[str, Any]]:
    """Push card-branch tips so open PRs pick up colleague Pass commits / Format."""
    results: list[dict[str, Any]] = []
    for repo in repos:
        out: dict[str, Any] = {
            "repo": repo["name"],
            "branch": repo["branch"],
            "status": "ok",
        }
        if dry_run:
            out["status"] = "would_push"
            results.append(out)
            continue
        pushed = push_card_branch(repo["path"], repo["branch"])
        out.update(pushed)
        results.append(out)
    return results


def commit_needs_work_hint(commits: list[dict[str, Any]]) -> str:
    details: list[str] = []
    for item in commits:
        if item.get("status") != "needs_work":
            continue
        repo = item.get("repo") or "?"
        err = (item.get("error") or "commit failed").strip()
        stderr = item.get("stderr") or ""
        if "Invalid Commit Message" in stderr:
            err = "CaptainHook rejected the message (api-main scope = one [a-z]+ word, no hyphens)"
        details.append(f"{repo}: {err}")
    return "; ".join(details) if details else "commit needs_work"


def _attempt_move(
    *,
    mcp_token: str,
    mgmt_token: str,
    project_id: str,
    code: str,
    step: dict[str, Any],
) -> dict[str, Any]:
    try:
        res = move_project_http(mgmt_token, project_id, int(step["id"]))
        return {
            "status": "moved",
            "via": "http",
            "step_id": step.get("id"),
            "step_name": step.get("name"),
            "response": res if not isinstance(res, dict) else {k: res.get(k) for k in list(res)[:8]},
        }
    except Exception as e_http:  # noqa: BLE001
        try:
            res = move_project_mcp(mcp_token, code, int(step["id"]))
            return {
                "status": "moved",
                "via": "mcp",
                "step_id": step.get("id"),
                "step_name": step.get("name"),
                "response": str(res)[:400],
            }
        except Exception as e_mcp:  # noqa: BLE001
            return {
                "status": "error",
                "error_http": str(e_http)[:500],
                "error_mcp": str(e_mcp)[:500],
            }


def move_card(
    *,
    mcp_token: str,
    mgmt_token: str,
    project_id: str,
    code: str,
    step: dict[str, Any],
    expect_name: str,
    dry_run: bool,
    skip: bool,
    project: dict[str, Any] | None = None,
    ensure_assignee: bool = False,
    ensure_revisor: bool = False,
    host_project: str = "olie",
) -> dict[str, Any]:
    if skip:
        return {"status": "skipped"}
    if dry_run:
        out: dict[str, Any] = {
            "status": "would_move",
            "step_id": step.get("id"),
            "step_name": step.get("name"),
        }
        if ensure_assignee and project is not None:
            out["assignee"] = ensure_board_assignee(mcp_token, project, code, dry_run=True)
        if ensure_revisor and project is not None:
            out["revisor"] = ensure_board_revisor(
                mcp_token, project, project_id, dry_run=True
            )
        return out

    assignee_meta: dict[str, Any] | None = None
    revisor_meta: dict[str, Any] | None = None
    live = project
    if ensure_assignee or ensure_revisor:
        if live is None:
            live = get_project_details(mcp_token, code)
    if ensure_assignee:
        assignee_meta = ensure_board_assignee(mcp_token, live, code, dry_run=False)
        if assignee_meta.get("status") == "error":
            return {
                "status": "error",
                "assignee": assignee_meta,
                "error": "card sem assignee e falha ao atribuir o usuário autenticado",
            }
    if ensure_revisor:
        revisor_meta = ensure_board_revisor(
            mcp_token, live, project_id, dry_run=False
        )
        if revisor_meta.get("status") == "error":
            return {
                "status": "error",
                "revisor": revisor_meta,
                "error": "card sem Revisor e falha ao setar o usuário autenticado",
            }

    moved = _attempt_move(
        mcp_token=mcp_token,
        mgmt_token=mgmt_token,
        project_id=project_id,
        code=code,
        step=step,
    )
    if assignee_meta is not None:
        moved["assignee"] = assignee_meta
    if revisor_meta is not None:
        moved["revisor"] = revisor_meta

    # Retry once: first attempt may have raced before assignee/revisor write.
    if moved.get("status") == "error":
        blob = f"{moved.get('error_http') or ''}\n{moved.get('error_mcp') or ''}"
        if restriction_needs_assignee(blob):
            retry_assign = ensure_board_assignee(
                mcp_token,
                get_project_details(mcp_token, code),
                code,
                dry_run=False,
            )
            moved = _attempt_move(
                mcp_token=mcp_token,
                mgmt_token=mgmt_token,
                project_id=project_id,
                code=code,
                step=step,
            )
            moved["assignee"] = retry_assign
            moved["assignee_retry"] = True
        elif restriction_needs_revisor(blob):
            retry_rev = ensure_board_revisor(
                mcp_token,
                get_project_details(mcp_token, code),
                project_id,
                dry_run=False,
            )
            moved = _attempt_move(
                mcp_token=mcp_token,
                mgmt_token=mgmt_token,
                project_id=project_id,
                code=code,
                step=step,
            )
            moved["revisor"] = retry_rev
            moved["revisor_retry"] = True

    if moved.get("status") == "error":
        return moved

    try:
        again = get_project_details(mcp_token, code)
        steps = [(s.get("id"), s.get("name")) for s in (again.get("funnel_steps") or [])]
        moved["verified_steps"] = steps
        normalize = load_funnel(host_project).normalize_step_name
        expect = normalize(expect_name)
        found = {normalize(str(name)) for _, name in steps}
        moved["verified"] = expect in found
    except Exception as e:  # noqa: BLE001
        moved["verify_error"] = str(e)[:200]
    return moved


def flattened_answers(project: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for block in project.get("all_forms_answers") or []:
        for ans in block.get("answers") or []:
            if isinstance(ans, dict):
                rows.append(ans)
    return rows


def write_split_pr_forms(
    mcp_token: str,
    project: dict[str, Any],
    project_id: str,
    project_name: str,
    prs: list[dict[str, Any]],
    *,
    dry_run: bool,
) -> dict[str, Any]:
    updates = pr_field_updates(project_name, flattened_answers(project), prs)
    out: dict[str, Any] = {"updates": updates}
    if not updates:
        out["status"] = "skipped"
        out["reason"] = "no matching pull request fields"
        return out
    forms = mcp_call(
        mcp_token,
        "get-model-dynamic-forms-tool",
        {"model": "project", "model_id": project_id},
    )
    targets = funnel_form_targets(forms if isinstance(forms, dict) else None)
    # Um target de funil por projeto: o form Code Review (front/back) vive aí.
    target = targets[0] if targets else None
    written: list[dict[str, Any]] = []
    for update in updates:
        if target is None:
            written.append({"id": update.get("id"), "repo": update.get("repo"), "status": "skipped"})
            continue
        if dry_run:
            written.append({**update, "status": "would_set"})
            continue
        res = mcp_call(
            mcp_token,
            "set-form-answers-tool",
            {"target": target, "form_answers": [{"id": int(update["id"]), "answer": update["answer"]}]},
        )
        written.append(
            {
                "id": update.get("id"),
                "repo": update.get("repo"),
                "status": "set",
                "result_message": (res.get("message") if isinstance(res, dict) else str(res))[:300],
            }
        )
    out["written"] = written
    out["status"] = "set" if any(item.get("status") in ("set", "would_set") for item in written) else "skipped"
    return out


def read_card_text_file(project: str, code: str, filename: str, cards_root: Path | None = None) -> str | None:
    """Read markdown/text the agent saved under cards/<CODE>/ (same roots as load_card_json)."""
    roots: list[Path] = []
    if cards_root is not None:
        roots.append(Path(cards_root))
    roots.append(ROOT / project / "cards")
    roots.append(Path.home() / "git" / project / "cards")
    for env_key in ("WORKVM_CARD_SPEC_ROOT", "GIT_ROOT"):
        raw = os.environ.get(env_key)
        if raw:
            roots.append(Path(raw) / project / "cards")
    seen: set[Path] = set()
    for root in roots:
        card_dir = _resolve_card_spec_dir(root, code)
        if card_dir is None:
            continue
        path = (card_dir / filename).resolve()
        if path in seen or not path.is_file():
            continue
        seen.add(path)
        text = path.read_text(encoding="utf-8").strip()
        return text or None
    return None


def post_project_media(mcp_token: str, code: str, text: str, *, dry_run: bool) -> dict[str, Any]:
    if dry_run:
        return {"status": "would_post", "chars": len(text)}
    res = mcp_call(
        mcp_token,
        "save-media-tool",
        {"project_identifier": code, "text": text},
    )
    media_id = None
    if isinstance(res, dict):
        media = res.get("media") if isinstance(res.get("media"), dict) else {}
        media_id = media.get("id")
    return {
        "status": "posted",
        "media_id": media_id,
        "message": (res.get("message") if isinstance(res, dict) else str(res))[:200],
    }


def post_notebook_como_validar(
    mcp_token: str,
    project: str,
    code: str,
    *,
    cards_root: Path | None,
    dry_run: bool,
) -> dict[str, Any]:
    """Upsert Caderno page «Como validar em produção» from agent JSON (no agent MCP)."""
    raw = read_card_text_file(project, code, NOTEBOOK_COMO_VALIDAR_FILENAME, cards_root)
    parsed = parse_notebook_como_validar(raw)
    if parsed is None:
        return {
            "status": "skipped",
            "reason": f"no/invalid {NOTEBOOK_COMO_VALIDAR_FILENAME}",
        }
    if dry_run:
        return {
            "status": "would_post",
            "name": parsed["name"],
            "chars": len(parsed["markdown"]),
        }
    try:
        notebook_payload = mcp_call(
            mcp_token,
            "get-notebook-tool",
            {"model_type": "project", "model_id": code},
        )
    except RuntimeError as exc:
        return {"status": "needs_work", "error": f"get-notebook-tool: {exc}"}

    pages = notebook_payload.get("pages") if isinstance(notebook_payload, dict) else None
    page_id = find_notebook_page_id(pages, parsed["name"])

    if page_id is None:
        try:
            created = mcp_call(
                mcp_token,
                "create-notebook-page-tool",
                {
                    "model_type": "project",
                    "model_id": code,
                    "name": parsed["name"],
                    "markdown": parsed["markdown"],
                },
            )
        except RuntimeError as exc:
            return {"status": "needs_work", "error": f"create-notebook-page-tool: {exc}"}
        created_id = None
        if isinstance(created, dict):
            created_id = created.get("id") or (created.get("page") or {}).get("id")
        return {
            "status": "created",
            "page_id": created_id,
            "name": parsed["name"],
        }

    try:
        current = mcp_call(
            mcp_token,
            "read-notebook-page-tool",
            {"page_id": int(page_id)},
        )
    except RuntimeError as exc:
        return {"status": "needs_work", "error": f"read-notebook-page-tool: {exc}"}

    if not isinstance(current, dict):
        return {"status": "needs_work", "error": "read-notebook-page-tool: bad payload"}

    revision = current.get("revision")
    blocks = current.get("blocks") or []
    if revision is None:
        return {"status": "needs_work", "error": "read-notebook-page-tool: missing revision"}

    refs = [
        str(block.get("ref"))
        for block in blocks
        if isinstance(block, dict) and block.get("ref")
    ]
    operations: list[dict[str, Any]] = []
    if refs:
        operations.append({"type": "delete_blocks", "refs": refs})
    operations.append(
        {
            "type": "insert_blocks",
            "position": "start",
            "markdown": parsed["markdown"],
        }
    )
    try:
        mcp_call(
            mcp_token,
            "edit-notebook-page-tool",
            {
                "page_id": int(page_id),
                "base_revision": int(revision),
                "operations": operations,
            },
        )
    except RuntimeError as exc:
        return {"status": "needs_work", "error": f"edit-notebook-page-tool: {exc}"}
    return {
        "status": "updated",
        "page_id": int(page_id),
        "name": parsed["name"],
    }


def post_finalize_card_texts(
    mcp_token: str,
    project: str,
    code: str,
    *,
    cards_root: Path | None,
    dry_run: bool,
    require_evidence: bool,
    post_notebook: bool = False,
) -> dict[str, Any]:
    """Post Decisões, Evidência, optional Caderno from agent text files (no agent MCP)."""
    out: dict[str, Any] = {"decisions": {}, "evidence": {}, "notebook": {}}
    decisions = read_card_text_file(project, code, DECISIONS_FILENAME, cards_root)
    evidence = read_card_text_file(project, code, EVIDENCE_FILENAME, cards_root)
    if decisions:
        out["decisions"] = post_project_media(mcp_token, code, decisions, dry_run=dry_run)
    else:
        out["decisions"] = {"status": "skipped", "reason": f"no {DECISIONS_FILENAME}"}
    if evidence:
        out["evidence"] = post_project_media(mcp_token, code, evidence, dry_run=dry_run)
    elif require_evidence:
        out["evidence"] = {
            "status": "needs_work",
            "error": f"missing {EVIDENCE_FILENAME} (agent writes text; script posts)",
        }
    else:
        out["evidence"] = {"status": "skipped", "reason": f"no {EVIDENCE_FILENAME}"}
    if post_notebook:
        out["notebook"] = post_notebook_como_validar(
            mcp_token,
            project,
            code,
            cards_root=cards_root,
            dry_run=dry_run,
        )
    else:
        out["notebook"] = {
            "status": "skipped",
            "reason": "notebook page only on author handoff",
        }
    return out


def gh_unresolved_thread_ids(slug: str, number: int) -> list[str]:
    query = (
        "query($owner:String!,$name:String!,$n:Int!){"
        "repository(owner:$owner,name:$name){pullRequest(number:$n){"
        "reviewThreads(first:50){nodes{id isResolved}}}}}"
    )
    owner, _, name = slug.partition("/")
    cp = run(
        [
            "gh",
            "api",
            "graphql",
            "-f",
            f"query={query}",
            "-F",
            f"owner={owner}",
            "-F",
            f"name={name}",
            "-F",
            f"n={number}",
        ]
    )
    if cp.returncode != 0:
        return []
    try:
        data = json.loads(cp.stdout or "{}")
        nodes = (
            data.get("data", {})
            .get("repository", {})
            .get("pullRequest", {})
            .get("reviewThreads", {})
            .get("nodes")
            or []
        )
    except json.JSONDecodeError:
        return []
    return [str(n["id"]) for n in nodes if isinstance(n, dict) and not n.get("isResolved") and n.get("id")]


def gh_resolve_thread(thread_id: str, *, dry_run: bool) -> dict[str, Any]:
    if dry_run:
        return {"id": thread_id, "status": "would_resolve"}
    mutation = (
        "mutation($id:ID!){resolveReviewThread(input:{threadId:$id})"
        "{thread{id isResolved}}}"
    )
    cp = run(
        [
            "gh",
            "api",
            "graphql",
            "-f",
            f"query={mutation}",
            "-F",
            f"id={thread_id}",
        ]
    )
    if cp.returncode != 0:
        return {"id": thread_id, "status": "error", "stderr": (cp.stderr or "")[:200]}
    return {"id": thread_id, "status": "resolved"}


def resolve_pr_review_threads(
    repos: list[dict[str, Any]],
    *,
    dry_run: bool,
) -> dict[str, Any]:
    """Resolve unresolved GitHub review threads on card PRs (Corrigir → QA/CR)."""
    results: list[dict[str, Any]] = []
    for repo in repos:
        pr = repo.get("pr") or {}
        slug = str(pr.get("slug") or "")
        number = pr.get("number")
        branch = str(repo.get("branch") or "")
        if not slug:
            continue
        # Also close threads on older PRs of the same head (e.g. closed #111 after #124).
        known = list_prs(slug, branch) if branch else []
        numbers: list[int] = []
        if isinstance(number, int):
            numbers.append(number)
        for item in known:
            n = item.get("number")
            if isinstance(n, int) and n not in numbers:
                numbers.append(n)
        for n in numbers:
            ids = gh_unresolved_thread_ids(slug, n)
            resolved = [gh_resolve_thread(tid, dry_run=dry_run) for tid in ids]
            results.append(
                {
                    "slug": slug,
                    "number": n,
                    "unresolved_before": len(ids),
                    "threads": resolved,
                }
            )
    status = "ok"
    if any(
        t.get("status") == "error"
        for row in results
        for t in (row.get("threads") or [])
    ):
        status = "needs_work"
    elif not results:
        status = "skipped"
    return {"status": status, "prs": results}


def post_finalize_audits(
    project: str,
    code: str,
    repos: list[dict[str, Any]],
    *,
    cards_root: Path | None,
    dry_run: bool,
) -> dict[str, Any]:
    payload = load_card_json(project, code, AUDIT_FILENAME, cards_root)
    bodies = audit_bodies_for(payload if isinstance(payload, dict) else None)
    if not bodies:
        return {"status": "skipped", "reason": f"no {AUDIT_FILENAME}"}
    posted: list[dict[str, Any]] = []
    for repo in repos:
        name = str(repo.get("name") or "")
        body = bodies.get(name)
        pr = repo.get("pr") or {}
        number = pr.get("number")
        slug = str(pr.get("slug") or "")
        if not body or not isinstance(number, int) or not slug:
            continue
        if dry_run:
            posted.append({"repo": name, "number": number, "status": "would_comment"})
            continue
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False, suffix=".md") as fh:
            fh.write(body)
            path = fh.name
        try:
            cp = run(["gh", "pr", "comment", str(number), "--repo", slug, "--body-file", path])
        finally:
            Path(path).unlink(missing_ok=True)
        posted.append(
            {
                "repo": name,
                "number": number,
                "status": "posted" if cp.returncode == 0 else "error",
                "stderr": (cp.stderr or "")[:200] if cp.returncode != 0 else "",
            }
        )
    status = "ok"
    if any(item.get("status") == "error" for item in posted):
        status = "needs_work"
    elif not posted:
        status = "skipped"
    return {"status": status, "comments": posted}


def load_pre_qa_docs(code: str, cards_root: Path | None = None) -> dict[str, Any] | None:
    """Read answers written by implementation.md into cards/<CODE>/pre-qa-docs.json."""
    return load_card_json("olie", code, PRE_QA_DOCS_FILENAME, cards_root)


def docs_answers_from_file(payload: dict[str, Any]) -> tuple[str, str | None, list[dict[str, Any]]]:
    """Return (sim|nao, detail_markdown|None, form_answers list for set-form)."""
    answers = payload.get("answers") or []
    radio = None
    detail = None
    for a in answers:
        if not isinstance(a, dict):
            continue
        aid = a.get("id")
        try:
            aid_i = int(aid)
        except (TypeError, ValueError):
            continue
        if aid_i == DOCS_FIELD_RADIO:
            radio = a.get("answer")
        elif aid_i == DOCS_FIELD_DETAIL:
            detail = a.get("answer") or a.get("answer_markdown")
    # top-level shortcuts
    if radio is None and payload.get("docs") in ("sim", "nao", "Sim", "Não", "Nao"):
        radio = payload.get("docs")
    if detail is None and payload.get("detail") is not None:
        detail = payload.get("detail")

    raw = norm(str(radio or ""))
    if raw in ("sim", "s", "yes", "true", "1"):
        docs = "sim"
        answer_radio = "Sim"
    elif raw in ("nao", "não", "n", "no", "false", "0"):
        docs = "nao"
        answer_radio = "Não"
    else:
        raise ValueError(f"pre-qa-docs radio answer invalid: {radio!r}")

    form_answers: list[dict[str, Any]] = [{"id": DOCS_FIELD_RADIO, "answer": answer_radio}]
    detail_text = None if detail is None else str(detail).strip()
    if docs == "sim":
        if not detail_text:
            raise ValueError("pre-qa-docs: docs=sim requires non-empty detail (field 4164)")
        form_answers.append({"id": DOCS_FIELD_DETAIL, "answer": detail_text})
    elif detail_text:
        form_answers.append({"id": DOCS_FIELD_DETAIL, "answer": detail_text})
    return docs, detail_text, form_answers


def write_docs_form(
    mcp_token: str,
    project_id: str,
    qa_step_id: int,
    docs: str,
    *,
    dry_run: bool,
    file_payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    out: dict[str, Any] = {"docs": docs}
    form_answers: list[dict[str, Any]] | None = None
    if file_payload and file_payload.get("status") != "error":
        try:
            docs, detail, form_answers = docs_answers_from_file(file_payload)
            out["docs"] = docs
            out["detail"] = detail
            out["source"] = file_payload.get("_path") or PRE_QA_DOCS_FILENAME
        except ValueError as e:
            out["status"] = "error"
            out["error"] = str(e)
            return out
    if docs not in ("sim", "nao"):
        out["status"] = "skipped"
        out["reason"] = f"missing {PRE_QA_DOCS_FILENAME} and --docs not sim|nao"
        return out
    if form_answers is None:
        answer = "Sim" if docs == "sim" else "Não"
        form_answers = [{"id": DOCS_FIELD_RADIO, "answer": answer}]

    forms = mcp_call(
        mcp_token,
        "get-model-dynamic-forms-tool",
        {"model": "project", "model_id": project_id},
    )
    groups = (forms.get("forms") or forms) if isinstance(forms, dict) else {}
    targets = groups.get("forms_from_project_funnel_steps") or []
    target = None
    for t in targets:
        if int(t.get("funnel_step_id") or 0) == int(qa_step_id) and int(t.get("form_id") or 0) == DOCS_FORM_ID:
            target = t
            break
    if target is None:
        for t in targets:
            if int(t.get("funnel_step_id") or 0) == int(qa_step_id):
                target = t
                break
    if target is None:
        out["status"] = "error"
        out["error"] = "docs form target not found on QA/CR step"
        return out

    out["field_ids"] = [a["id"] for a in form_answers]
    out["target_form_id"] = target.get("form_id")
    if dry_run:
        out["status"] = "would_set"
        out["form_answers"] = form_answers
        return out
    res = mcp_call(
        mcp_token,
        "set-form-answers-tool",
        {"target": target, "form_answers": form_answers},
    )
    out["status"] = "set"
    out["result_message"] = (res.get("message") if isinstance(res, dict) else str(res))[:300]
    return out


def write_pr_urls_form(
    mcp_token: str,
    project: dict[str, Any],
    project_id: str,
    prs: list[dict[str, Any]],
    *,
    dry_run: bool,
) -> dict[str, Any]:
    """Write 'Pull Requests por repositório' when field exists (JSON map)."""
    out: dict[str, Any] = {}
    urls_by_repo: dict[str, list[str]] = {}
    for p in prs:
        if p.get("url") and p.get("repo"):
            urls_by_repo.setdefault(p["repo"], []).append(p["url"])
    if not urls_by_repo:
        out["status"] = "skipped"
        out["reason"] = "no PR urls"
        return out

    # Find field in all_forms_answers
    field_id = None
    current: Any = None
    for block in project.get("all_forms_answers") or []:
        for ans in block.get("answers") or []:
            label = norm(str(ans.get("label") or ""))
            if "pull request" in label and "reposit" in label:
                field_id = ans.get("id")
                current = ans.get("answer")
                break
    if field_id is None:
        out["status"] = "skipped"
        out["reason"] = "no PR-by-repo form field; agent may append to description"
        out["urls"] = urls_by_repo
        return out

    payload: dict[str, Any] = {}
    if isinstance(current, str):
        try:
            payload = json.loads(current)
        except json.JSONDecodeError:
            payload = {}
    elif isinstance(current, dict):
        payload = dict(current)
    for repo, urls in urls_by_repo.items():
        entry = payload.get(repo) if isinstance(payload.get(repo), dict) else {}
        existing = list(entry.get("prs") or [])
        for u in urls:
            if u not in existing:
                existing.append(u)
        payload[repo] = {"prs": existing}

    forms = mcp_call(
        mcp_token,
        "get-model-dynamic-forms-tool",
        {"model": "project", "model_id": project_id},
    )
    groups = (forms.get("forms") or forms) if isinstance(forms, dict) else {}
    target = None
    for t in groups.get("forms_from_project_funnel_steps") or []:
        if int(t.get("form_id") or 0) == 394:
            target = t
            break
    if target is None:
        out["status"] = "error"
        out["error"] = "repo form target (394) not found"
        out["payload"] = payload
        return out

    out["field_id"] = field_id
    out["payload"] = payload
    if dry_run:
        out["status"] = "would_set"
        return out
    # link fields want JSON-encoded array sometimes; this field stores object JSON string
    res = mcp_call(
        mcp_token,
        "set-form-answers-tool",
        {
            "target": target,
            "form_answers": [{"id": int(field_id), "answer": json.dumps(payload, ensure_ascii=False)}],
        },
    )
    out["status"] = "set"
    out["result_message"] = (res.get("message") if isinstance(res, dict) else str(res))[:300]
    return out


def read_gate(data_dir: Path, kind: str, project: str, code: str) -> dict[str, Any]:
    safe = re.sub(r"[^a-z0-9._-]+", "_", code.lower())
    path = data_dir / kind / project / safe / "latest.json"
    if not path.is_file():
        return {"status": "missing", "path": str(path)}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"status": "error", "path": str(path)}
    return {"status": data.get("status"), "path": str(path), "measured_at": data.get("measured_at")}


def write_artifact(out_dir: Path, data: dict[str, Any]) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "latest.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    lines = [
        f"# Finalize — {data.get('code')}",
        "",
        f"- status: `{data.get('status')}`",
        f"- stage: `{data.get('stage')}`",
        f"- handoff: `{data.get('handoff')}`",
        f"- dry_run: `{data.get('dry_run')}`",
        f"- docs_update: `{data.get('docs_update')}`",
        f"- measured_at: {data.get('measured_at')}",
        "",
        "## Gates",
        "",
    ]
    for k, v in (data.get("gates") or {}).items():
        lines.append(f"- **{k}:** `{v.get('status')}` ({v.get('path')})")
    lines.extend(["", "## Repos / PRs", ""])
    for r in data.get("repos") or []:
        lint = r.get("commitlint") or {}
        pr = r.get("pr") or {}
        lines.append(
            f"- `{r.get('name')}` branch `{r.get('branch')}` lint=`{lint.get('ok')}` "
            f"pr=`{pr.get('status')}` {pr.get('url') or ''}"
        )
    lines.extend(["", "## Checklist / forms / move", ""])
    lines.append(f"- checklist: `{json.dumps(data.get('checklist'), ensure_ascii=False)[:200]}`")
    lines.append(f"- forms.docs: `{json.dumps(data.get('forms', {}).get('docs'), ensure_ascii=False)[:200]}`")
    lines.append(f"- forms.prs: `{json.dumps(data.get('forms', {}).get('prs'), ensure_ascii=False)[:200]}`")
    lines.append(f"- media: `{json.dumps(data.get('media'), ensure_ascii=False)[:200]}`")
    lines.append(f"- audit: `{json.dumps(data.get('audit'), ensure_ascii=False)[:200]}`")
    lines.append(f"- approvals: `{json.dumps(data.get('approvals'), ensure_ascii=False)[:300]}`")
    lines.append(f"- resolve: `{json.dumps(data.get('resolve'), ensure_ascii=False)[:200]}`")
    lines.append(f"- move: `{json.dumps(data.get('move'), ensure_ascii=False)[:300]}`")
    lines.extend(["", "## Agent actions", ""])
    for a in data.get("agent_actions") or []:
        lines.append(f"- {a}")
    lines.append("")
    (out_dir / "latest.md").write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True)
    p.add_argument("--code", required=True)
    p.add_argument("--api-worktree", required=True, type=Path)
    p.add_argument("--out-dir", required=True, type=Path)
    p.add_argument(
        "--docs",
        choices=("sim", "nao", "unknown"),
        default="unknown",
        help="Fallback if cards/<CODE>/pre-qa-docs.json is missing",
    )
    p.add_argument(
        "--cards-root",
        type=Path,
        default=None,
        help="Where to read pre-qa-docs.json (default ~/git/olie/cards)",
    )
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--skip-pr", action="store_true")
    p.add_argument("--skip-move", action="store_true")
    p.add_argument("--skip-checklist", action="store_true")
    p.add_argument("--skip-commitlint", action="store_true")
    args = p.parse_args(argv)

    code = args.code.strip().upper()
    if args.project in ("televisao", "locav"):
        script = ROOT / "lib" / "host-card.sh"
        if script.is_file():
            subprocess.run(
                [
                    "bash",
                    "-c",
                    'source "$1" && workvm_host_card_align_shared_branches "$2" "$3"',
                    "align",
                    str(script),
                    args.project,
                    code,
                ],
                check=False,
            )
    data_dir = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local/share")) / "project-card-manager"
    measured_at = datetime.now().isoformat(timespec="seconds")
    agent_actions: list[str] = [
        "Phase A: agent writes texts only (finalize-commits / pr-bodies / evidence / audit).",
        "Phase B: confirm artifact (approvals/repos/move/media) — do not gh pr review, Resolve, forms, or save-media.",
    ]

    artifact: dict[str, Any] = {
        "version": ARTIFACT_VERSION,
        "project": args.project,
        "code": code,
        "measured_at": measured_at,
        "dry_run": bool(args.dry_run),
        "docs_update": args.docs,
        "status": "error",
        "gates": {},
        "repos": [],
        "checklist": {},
        "forms": {},
        "move": {},
        "agent_actions": agent_actions,
    }

    # Gates (backend)
    for kind in ("tests", "coverage", "mutation", "gap", "typecheck"):
        artifact["gates"][kind] = read_gate(data_dir, kind, args.project, code)

    mcp_token = load_mcp_token()
    mgmt_token = load_mgmt_token()
    project = get_project_details(mcp_token, code)
    project_id = str(project.get("id") or "")
    if not project_id:
        artifact["error"] = "project id missing"
        write_artifact(args.out_dir, artifact)
        return 1
    artifact["project_id"] = project_id

    project_http = project_for_handoff(mgmt_token, project_id, project)
    # merge forms from whichever has them
    if not project.get("all_forms_answers") and project_http.get("all_forms_answers"):
        project["all_forms_answers"] = project_http["all_forms_answers"]

    stage = pick_stage(funnel_step_names(project, project_http), args.project)
    artifact["stage"] = stage
    kind = handoff_kind(stage)
    artifact["handoff"] = kind
    if kind == "stop" and (stage or "") == "Validação":
        # Card already left QA/CR (older Finalize moved without approving).
        # Re-run only approves open PRs; it does not move again.
        outcome = load_card_json(args.project, code, REVIEW_OUTCOME_FILENAME, args.cards_root)
        result = outcome.get("result") if isinstance(outcome, dict) else None
        passed = isinstance(result, str) and result.strip().lower() == "pass"
        if passed:
            branch = resolve_handoff_branch(
                project,
                project_http,
                worktree=args.api_worktree,
                project_name=args.project,
            )
            artifact["branch"] = branch
            artifact["review"] = {"result": "pass", "repair": "approve"}
            if not branch:
                artifact["status"] = "needs_work"
                artifact["error"] = "Branch field missing; cannot approve pull requests"
                agent_actions.append("Fill Branch on the repository form, then re-run Finalize.")
                artifact["agent_actions"] = agent_actions
                write_artifact(args.out_dir, artifact)
                return 1
            # Repair leftover dirty private suite after a Pass that moved
            # while the suite was still on main (commit skipped).
            commits = commit_dirty_repos(
                project=args.project,
                code=code,
                worktree=args.api_worktree,
                branch=branch,
                cards_root=args.cards_root,
                dry_run=args.dry_run,
            )
            artifact["commits"] = commits
            if any(item.get("status") == "needs_work" for item in commits):
                artifact["status"] = "needs_work"
                hint = commit_needs_work_hint(commits)
                agent_actions.append(
                    f"Fix {COMMIT_FILENAME} ({hint}), then re-run Finalize. "
                    "api-main scope must be one lowercase word (CaptainHook scopeCase=lower)."
                )
                artifact["agent_actions"] = agent_actions
                write_artifact(args.out_dir, artifact)
                return 1
            repos = detect_repos(args.api_worktree, branch, args.project)
            if repos and tip_changed_after_handoff(commits, None, None):
                pushes = push_repos(repos, dry_run=args.dry_run)
                artifact["pushes"] = pushes
                if any(item.get("status") == "needs_work" for item in pushes):
                    artifact["status"] = "needs_work"
                    failed = [
                        f"{item.get('repo')}: {item.get('error') or 'push failed'}"
                        for item in pushes
                        if item.get("status") == "needs_work"
                    ]
                    agent_actions.append(
                        "Push failed after Validação leftover commit "
                        f"({'; '.join(failed)}). Fix remote access / divergence, "
                        "then re-run Finalize."
                    )
                    artifact["agent_actions"] = agent_actions
                    write_artifact(args.out_dir, artifact)
                    return 1
            approvals = approve_open_prs(repos, dry_run=args.dry_run)
            artifact["approvals"] = approvals
            approve_problem = approvals_blocker(approvals)
            if approve_problem:
                artifact["status"] = "needs_work"
                artifact["error"] = approve_problem
                agent_actions.append(
                    "gh pr review --approve failed "
                    f"({approve_problem}). Re-run Finalize. Do not approve from the agent."
                )
                artifact["agent_actions"] = agent_actions
                write_artifact(args.out_dir, artifact)
                return 1
            artifact["status"] = "pass"
            artifact["agent_actions"] = agent_actions
            write_artifact(args.out_dir, artifact)
            print(json.dumps({"status": artifact["status"], "out": str(args.out_dir / "latest.json")}))
            return 0

    if kind == "stop":
        artifact["status"] = "blocked"
        artifact["error"] = f"Finalize does not move from stage {stage or 'unknown'}"
        write_artifact(args.out_dir, artifact)
        return 1

    if kind in ("colleague", "production"):
        outcome = load_card_json(args.project, code, REVIEW_OUTCOME_FILENAME, args.cards_root)
        result = outcome.get("result") if isinstance(outcome, dict) else None
        if isinstance(outcome, dict) and outcome.get("status") == "error":
            artifact["status"] = "blocked"
            artifact["error"] = outcome.get("error")
            write_artifact(args.out_dir, artifact)
            return 1
        dest_name = review_destination(stage, result if isinstance(result, str) else None)
        artifact["review"] = {
            "result": result,
            "destination": dest_name,
            "path": (outcome or {}).get("_path") if isinstance(outcome, dict) else None,
        }
        if not dest_name:
            # Author Finalize already moved / pushed but stopped on missing evidence —
            # allow a media-only repair without inventing a colleague review-outcome.
            prev_path = args.out_dir / "latest.json"
            prev: dict[str, Any] | None = None
            if prev_path.is_file():
                try:
                    loaded = json.loads(prev_path.read_text(encoding="utf-8"))
                    prev = loaded if isinstance(loaded, dict) else None
                except (OSError, json.JSONDecodeError):
                    prev = None
            if previous_author_evidence_gap(prev):
                artifact["media"] = post_finalize_card_texts(
                    mcp_token,
                    args.project,
                    code,
                    cards_root=args.cards_root,
                    dry_run=args.dry_run,
                    require_evidence=True,
                    post_notebook=True,
                )
                evidence_status = (artifact["media"].get("evidence") or {}).get("status")
                if evidence_status == "needs_work":
                    artifact["status"] = "needs_work"
                    agent_actions.append(
                        f"Write {EVIDENCE_FILENAME} in cards/{code}/ (markdown Evidência), then re-run Finalize."
                    )
                notebook_status = (artifact["media"].get("notebook") or {}).get("status")
                if notebook_status == "needs_work":
                    artifact["status"] = "needs_work"
                    agent_actions.append(
                        f"Fix {NOTEBOOK_COMO_VALIDAR_FILENAME} in cards/{code}/ "
                        f"(Caderno «{NOTEBOOK_COMO_VALIDAR_PAGE_NAME}»), then re-run Finalize."
                    )
                else:
                    artifact["status"] = "pass"
                    artifact["move"] = {
                        "status": "skipped",
                        "reason": "already on QA/CR; repaired author evidence only",
                    }
                    agent_actions[:] = [
                        "Phase B: confirm media/evidence in latest.json (card already on QA/CR).",
                    ]
                artifact["agent_actions"] = agent_actions
                write_artifact(args.out_dir, artifact)
                print(json.dumps({"status": artifact["status"], "out": str(args.out_dir / "latest.json")}))
                return 0 if artifact["status"] == "pass" else 1

            artifact["status"] = "blocked"
            artifact["error"] = "review-outcome.json must say pass or fail; reviewer-fix and blocked stay"
            agent_actions.append(
                f"Write {REVIEW_OUTCOME_FILENAME} ({{\"result\": \"pass\"|\"fail\"}}) and re-run Finalize."
            )
            write_artifact(args.out_dir, artifact)
            return 1

        # Colleague Pass/Fail: agent writes finalize-evidence.md; script posts
        # (same contract as author). Abort before commit/move if missing.
        # Production posts when the file exists; does not require it yet.
        require_colleague_evidence = kind == "colleague"
        if require_colleague_evidence:
            evidence_probe = read_card_text_file(
                args.project, code, EVIDENCE_FILENAME, args.cards_root
            )
            evidence_blocker = author_handoff_blocker(evidence=evidence_probe)
            if evidence_blocker:
                artifact["status"] = "needs_work"
                artifact["error"] = evidence_blocker
                artifact["media"] = {
                    "decisions": {
                        "status": "skipped",
                        "reason": f"no {DECISIONS_FILENAME}",
                    },
                    "evidence": {"status": "needs_work", "error": evidence_blocker},
                }
                agent_actions.append(
                    f"Write {EVIDENCE_FILENAME} in cards/{code}/ (markdown Evidência), "
                    "then re-run Finalize. Do not save-media for Evidência in the review paste."
                )
                artifact["agent_actions"] = agent_actions
                write_artifact(args.out_dir, artifact)
                print(
                    json.dumps(
                        {
                            "status": artifact["status"],
                            "out": str(args.out_dir / "latest.json"),
                        }
                    )
                )
                return 1

        # Colleague Pass: commit dirty product trees + Format (own commit) + push,
        # then move — same as author handoff for WIP left after reviewer-fix.
        # Fail and production stay move-only.
        if kind == "colleague" and isinstance(result, str) and result == "pass":
            branch = resolve_handoff_branch(
                project,
                project_http,
                worktree=args.api_worktree,
                project_name=args.project,
            )
            artifact["branch"] = branch
            if not branch:
                artifact["status"] = "blocked"
                artifact["error"] = "Branch field missing on card; fill form or checkout card branch"
                agent_actions.append("Fill Branch on the repository form, then re-run Finalize.")
                write_artifact(args.out_dir, artifact)
                return 1

            commits = commit_dirty_repos(
                project=args.project,
                code=code,
                worktree=args.api_worktree,
                branch=branch,
                cards_root=args.cards_root,
                dry_run=args.dry_run,
            )
            artifact["commits"] = commits
            if any(item.get("status") == "needs_work" for item in commits):
                artifact["status"] = "needs_work"
                hint = commit_needs_work_hint(commits)
                agent_actions.append(
                    f"Fix {COMMIT_FILENAME} ({hint}), then re-run Finalize. "
                    "api-main scope must be one lowercase word (CaptainHook scopeCase=lower)."
                )
                artifact["agent_actions"] = agent_actions
                write_artifact(args.out_dir, artifact)
                return 1

            artifact["format"] = run_format(args.project, code, args.dry_run)
            if artifact["format"].get("status") == "needs_work":
                artifact["status"] = "needs_work"
                agent_actions.append("Format failed. Open the card and re-run Finalize.")
                artifact["agent_actions"] = agent_actions
                write_artifact(args.out_dir, artifact)
                return 1

            artifact["scribe"] = run_scribe(args.project, code, args.dry_run)
            if artifact["scribe"].get("status") == "needs_work":
                artifact["status"] = "needs_work"
                agent_actions.append(
                    "Scribe generate/commit failed. Open the card and re-run Finalize."
                )
                artifact["agent_actions"] = agent_actions
                write_artifact(args.out_dir, artifact)
                return 1

            repos = detect_repos(args.api_worktree, branch, args.project)
            if repos and tip_changed_after_handoff(
                commits, artifact.get("format"), artifact.get("scribe")
            ):
                pushes = push_repos(repos, dry_run=args.dry_run)
                artifact["pushes"] = pushes
                if any(item.get("status") == "needs_work" for item in pushes):
                    artifact["status"] = "needs_work"
                    failed = [
                        f"{item.get('repo')}: {item.get('error') or 'push failed'}"
                        for item in pushes
                        if item.get("status") == "needs_work"
                    ]
                    agent_actions.append(
                        "Push failed after colleague Pass commit/Format/Scribe "
                        f"({'; '.join(failed)}). Fix remote access / divergence, "
                        "then re-run Finalize "
                        "(script retries --force-with-lease when tips diverge after rebase)."
                    )
                    artifact["agent_actions"] = agent_actions
                    write_artifact(args.out_dir, artifact)
                    return 1

            approvals = approve_open_prs(repos, dry_run=args.dry_run)
            artifact["approvals"] = approvals
            approve_problem = approvals_blocker(approvals)
            if approve_problem:
                artifact["status"] = "needs_work"
                artifact["error"] = approve_problem
                agent_actions.append(
                    "gh pr review --approve failed "
                    f"({approve_problem}). Re-run Finalize. Do not approve from the agent."
                )
                artifact["agent_actions"] = agent_actions
                write_artifact(args.out_dir, artifact)
                return 1

        # Post Evidência before move so a missing/failed post does not leave
        # the card already on Validação/Corrigir without media.
        artifact["media"] = post_finalize_card_texts(
            mcp_token,
            args.project,
            code,
            cards_root=args.cards_root,
            dry_run=args.dry_run,
            require_evidence=require_colleague_evidence,
        )
        evidence_status = (artifact["media"].get("evidence") or {}).get("status")
        if evidence_status == "needs_work":
            artifact["status"] = "needs_work"
            agent_actions.append(
                f"Write {EVIDENCE_FILENAME} in cards/{code}/ (markdown Evidência), "
                "then re-run Finalize."
            )
            artifact["agent_actions"] = agent_actions
            write_artifact(args.out_dir, artifact)
            print(
                json.dumps(
                    {
                        "status": artifact["status"],
                        "out": str(args.out_dir / "latest.json"),
                    }
                )
            )
            return 1

        step = find_named_step(project_http, dest_name, project=args.project)
        if not step:
            artifact["status"] = "blocked"
            artifact["error"] = f"funnel step {dest_name} not found"
            write_artifact(args.out_dir, artifact)
            return 1
        # Olie QA/CR outgoing 8665 / Corrigir incoming 8664: campo Revisor (form 254).
        need_revisor = args.project == "olie" and dest_name in ("Validação", "Corrigir")
        artifact["move"] = move_card(
            mcp_token=mcp_token,
            mgmt_token=mgmt_token,
            project_id=project_id,
            code=code,
            step=step,
            expect_name=dest_name,
            dry_run=args.dry_run,
            skip=args.skip_move,
            project=project,
            ensure_revisor=need_revisor,
            host_project=args.project,
        )
        if artifact["move"].get("status") == "error":
            agent_actions.append(
                "Move failed. Olie: check Revisor (form 254 / filter 8665|8664) and "
                "incoming forms, then re-run Finalize."
            )
        if artifact["move"].get("verified") is False:
            agent_actions.append(f"Card not on {dest_name} after move; steps={artifact['move'].get('verified_steps')}")
        move_ok = args.skip_move or args.dry_run or (
            artifact["move"].get("status") == "moved" and artifact["move"].get("verified") is not False
        )
        # Production Pass → Concluído: o host-card fica. O login (purge-done)
        # destrói cards Concluído ≥10d com worktree limpo.
        artifact["status"] = "pass" if move_ok else "needs_work"
        artifact["agent_actions"] = agent_actions
        write_artifact(args.out_dir, artifact)
        print(json.dumps({"status": artifact["status"], "out": str(args.out_dir / "latest.json")}))
        return 0 if artifact["status"] == "pass" else 1

    branch = resolve_handoff_branch(
        project,
        project_http,
        worktree=args.api_worktree,
        project_name=args.project,
    )
    artifact["branch"] = branch
    if not branch:
        artifact["status"] = "blocked"
        artifact["error"] = "Branch field missing on card; fill form or checkout card branch"
        agent_actions.append("Fill Branch on the repository form, then re-run Finalize.")
        write_artifact(args.out_dir, artifact)
        return 1

    qa_step = find_named_step(
        project_http, "QA/CR", project=args.project
    ) or find_qa_step(project_http, project=args.project)
    if not qa_step:
        artifact["status"] = "blocked"
        artifact["error"] = "QA/CR step not found on live funnel"
        write_artifact(args.out_dir, artifact)
        return 1
    artifact["qa_step"] = {"id": qa_step.get("id"), "name": qa_step.get("name")}

    type_status = (artifact["gates"].get("typecheck") or {}).get("status")
    type_problem = typecheck_blocks(type_status)
    if type_problem:
        artifact["status"] = "blocked"
        artifact["error"] = type_problem
        write_artifact(args.out_dir, artifact)
        return 1

    if args.project == "olie" and args.docs not in ("sim", "nao"):
        docs_probe = load_pre_qa_docs(code, args.cards_root)
        if not isinstance(docs_probe, dict) or docs_probe.get("status") == "error":
            artifact["status"] = "blocked"
            artifact["error"] = f"{PRE_QA_DOCS_FILENAME} missing"
            agent_actions.append(
                "On i run after Tests and Typecheck, write pre-qa-docs.json, then re-run Finalize."
            )
            write_artifact(args.out_dir, artifact)
            return 1

    evidence_probe = read_card_text_file(args.project, code, EVIDENCE_FILENAME, args.cards_root)
    evidence_blocker = author_handoff_blocker(evidence=evidence_probe)
    if evidence_blocker:
        artifact["status"] = "needs_work"
        artifact["error"] = evidence_blocker
        artifact["media"] = {
            "decisions": {"status": "skipped", "reason": f"no {DECISIONS_FILENAME}"},
            "evidence": {"status": "needs_work", "error": evidence_blocker},
        }
        agent_actions.append(
            f"Write {EVIDENCE_FILENAME} in cards/{code}/ (markdown Evidência), then re-run Finalize."
        )
        artifact["agent_actions"] = agent_actions
        write_artifact(args.out_dir, artifact)
        print(json.dumps({"status": artifact["status"], "out": str(args.out_dir / "latest.json")}))
        return 1

    commits = commit_dirty_repos(
        project=args.project,
        code=code,
        worktree=args.api_worktree,
        branch=branch,
        cards_root=args.cards_root,
        dry_run=args.dry_run,
    )
    artifact["commits"] = commits
    if any(item.get("status") == "needs_work" for item in commits):
        artifact["status"] = "needs_work"
        hint = commit_needs_work_hint(commits)
        agent_actions.append(
            f"Fix {COMMIT_FILENAME} ({hint}), then re-run Finalize. "
            "api-main scope must be one lowercase word (CaptainHook scopeCase=lower)."
        )
        artifact["agent_actions"] = agent_actions
        write_artifact(args.out_dir, artifact)
        return 1

    artifact["format"] = run_format(args.project, code, args.dry_run)
    if artifact["format"].get("status") == "needs_work":
        artifact["status"] = "needs_work"
        agent_actions.append("Format failed. Open the card and re-run Finalize.")
        artifact["agent_actions"] = agent_actions
        write_artifact(args.out_dir, artifact)
        return 1

    artifact["scribe"] = run_scribe(args.project, code, args.dry_run)
    if artifact["scribe"].get("status") == "needs_work":
        artifact["status"] = "needs_work"
        agent_actions.append(
            "Scribe generate/commit failed. Open the card and re-run Finalize."
        )
        artifact["agent_actions"] = agent_actions
        write_artifact(args.out_dir, artifact)
        return 1

    repos = detect_repos(args.api_worktree, branch, args.project)
    # Author: push tip after product commit / Format / Scribe so open PRs update.
    if repos and tip_changed_after_handoff(
        commits, artifact.get("format"), artifact.get("scribe")
    ):
        pushes = push_repos(repos, dry_run=args.dry_run)
        artifact["pushes"] = pushes
        if any(item.get("status") == "needs_work" for item in pushes):
            artifact["status"] = "needs_work"
            failed = [
                f"{item.get('repo')}: {item.get('error') or 'push failed'}"
                for item in pushes
                if item.get("status") == "needs_work"
            ]
            agent_actions.append(
                "Push failed after author commit/Format/Scribe "
                f"({'; '.join(failed)}). Fix remote access / divergence, "
                "then re-run Finalize "
                "(script retries --force-with-lease when tips diverge after rebase)."
            )
            artifact["agent_actions"] = agent_actions
            write_artifact(args.out_dir, artifact)
            return 1

    if repos:
        tests = artifact["gates"].get("tests") or {}
        skip_payload = load_card_json(args.project, code, SKIP_GATES_FILENAME, args.cards_root)
        skipped = skipped_gates_from_payload(skip_payload if isinstance(skip_payload, dict) else None)
        if skipped:
            artifact["skipped_gates"] = sorted(skipped)
        tests_problem = tests_gate_blocks(tests.get("status"), skipped=skipped)
        if tests_problem:
            artifact["status"] = "blocked"
            artifact["error"] = tests_problem
            agent_actions.append(
                f"Or write {SKIP_GATES_FILENAME} with "
                '{"version":1,"skipped":["tests"],"note":"…"} if the user skipped Tests.'
            )
            artifact["agent_actions"] = agent_actions
            write_artifact(args.out_dir, artifact)
            return 1
        if "tests" in skipped and tests.get("status") in ("needs_work", "fail", "error"):
            agent_actions.append(
                f"Tests gate {tests.get('status')} — skipped (user) via {SKIP_GATES_FILENAME}."
            )
        elif tests.get("status") == "missing":
            agent_actions.append("Manager Tests artifact missing — run Tests before claiming handoff complete.")

    assignees = assignee_github_hints(project)
    reviewers = reviewers_from_config(assignees)
    if not reviewers:
        agent_actions.append(
            "Set WORKVM_PR_REVIEWERS=login1,login2 or ~/.config/workvm/pr-defaults.json "
            '{"reviewers":["login"]} so Finalize requests GitHub reviewers.'
        )

    bodies = load_card_json(args.project, code, PR_BODY_FILENAME, args.cards_root)
    body_payload = bodies if isinstance(bodies, dict) and bodies.get("status") != "error" else None
    pr_results: list[dict[str, Any]] = []
    for repo in repos:
        entry = dict(repo)
        if repo.get("private_test") or is_private_test_repo(str(repo.get("name") or "")):
            # Personal suite: commit+push only — never company PR / forms / checklist.
            entry["commitlint"] = {"ok": True, "skipped": True, "reason": "private test suite"}
            entry["pr"] = {
                "status": "skipped",
                "reason": "private test suite — push tip only (no company PR)",
            }
            pr_results.append(entry)
            continue
        if args.skip_commitlint:
            entry["commitlint"] = {"ok": True, "skipped": True}
        else:
            entry["commitlint"] = lint_commits(repo)
        if args.skip_pr:
            entry["pr"] = {"status": "skipped"}
        elif not entry["commitlint"].get("ok"):
            entry["pr"] = {"status": "blocked", "reason": "commitlint failed"}
            agent_actions.append(
                f"Fix commit messages on {repo['name']} ({len(entry['commitlint'].get('failures') or [])} failures), then re-run Finalize."
            )
        else:
            slug = repo_slug(repo.get("remote") or "")
            known = list_prs(slug, repo["branch"]) if slug else []
            decision = pr_decision(stage, known)
            chosen, body_err = pr_body(args.project, body_payload, repo["name"])
            fallback = (
                f"Card `{code}`.\n\n"
                f"Handoff for `{repo['name']}` (`{repo['branch']}` → `{repo['base']}`)."
            )
            ahead = int(repo.get("commits_ahead") or 0)
            # Merged prior PR + tip already on base: don't demand pr-bodies / empty create.
            if decision == "create" and ahead <= 0:
                entry["pr"] = {
                    "status": "skipped",
                    "reason": "no commits ahead of base (nothing to open)",
                }
            elif decision == "create" and body_err:
                entry["pr"] = {"status": "needs_work", "error": body_err}
                agent_actions.append(
                    f"Fill {PR_BODY_FILENAME} repos.{repo['name']} from that repo's pull request template, then re-run Finalize."
                )
            else:
                entry["pr"] = create_or_edit_pr(
                    repo,
                    code=code,
                    assignees=assignees,
                    reviewers=reviewers,
                    dry_run=args.dry_run,
                    decision=decision,
                    body=chosen or fallback,
                    known_prs=known,
                )
            if entry["pr"].get("url"):
                pr_results.append(
                    {"repo": repo["name"], "url": entry["pr"]["url"], "number": entry["pr"].get("number")}
                )
        artifact["repos"].append(entry)

    if args.project != "olie":
        artifact["forms"]["docs"] = {"status": "skipped", "reason": "docs form is olie-only"}
    else:
        docs_file = load_pre_qa_docs(code, args.cards_root)
        docs_flag = args.docs
        if docs_file and docs_file.get("status") != "error":
            try:
                docs_flag, _, _ = docs_answers_from_file(docs_file)
                artifact["docs_update"] = docs_flag
            except ValueError as e:
                artifact["forms"]["docs"] = {"status": "error", "error": str(e), "path": docs_file.get("_path")}
                agent_actions.append(f"Fix {PRE_QA_DOCS_FILENAME}: {e}")
                docs_file = {"status": "error", "error": str(e)}
        elif docs_file and docs_file.get("status") == "error":
            artifact["forms"]["docs"] = docs_file
            agent_actions.append(f"Fix {PRE_QA_DOCS_FILENAME}: {docs_file.get('error')}")

        if artifact["forms"].get("docs", {}).get("status") != "error":
            artifact["forms"]["docs"] = write_docs_form(
                mcp_token,
                project_id,
                int(qa_step["id"]),
                docs_flag,
                dry_run=args.dry_run,
                file_payload=docs_file if docs_file and docs_file.get("status") != "error" else None,
            )
        if artifact["forms"]["docs"].get("status") == "skipped":
            agent_actions.append(
                f"Write {PRE_QA_DOCS_FILENAME} at end of implementation (or pass --docs sim|nao), then re-run Finalize."
            )

    if args.project == "olie":
        artifact["forms"]["prs"] = write_pr_urls_form(
            mcp_token,
            project,
            project_id,
            pr_results,
            dry_run=args.dry_run,
        )
    else:
        artifact["forms"]["prs"] = write_split_pr_forms(
            mcp_token,
            project,
            project_id,
            args.project,
            pr_results,
            dry_run=args.dry_run,
        )
    if (artifact.get("forms") or {}).get("prs", {}).get("status") == "skipped":
        written = (artifact["forms"]["prs"].get("written") or [])
        if any(item.get("status") == "skipped" for item in written):
            agent_actions.append(
                "PR form fields were not written (funnel form target). Re-run Finalize after meta update."
            )

    # Agent texts → board/GitHub (Corrigir return: Resolve + audit + Evidência + Caderno).
    from_corrigir = (stage or "").strip().lower() == "corrigir"
    artifact["media"] = post_finalize_card_texts(
        mcp_token,
        args.project,
        code,
        cards_root=args.cards_root,
        dry_run=args.dry_run,
        require_evidence=True,
        post_notebook=True,
    )
    media_bad = (artifact["media"].get("evidence") or {}).get("status") == "needs_work"
    if media_bad:
        agent_actions.append(
            f"Write {EVIDENCE_FILENAME} in cards/{code}/ (markdown Evidência), then re-run Finalize."
        )
    notebook_bad = (artifact["media"].get("notebook") or {}).get("status") == "needs_work"
    if notebook_bad:
        agent_actions.append(
            f"Fix {NOTEBOOK_COMO_VALIDAR_FILENAME} in cards/{code}/ "
            f"(Caderno «{NOTEBOOK_COMO_VALIDAR_PAGE_NAME}»), then re-run Finalize."
        )
    artifact["audit"] = post_finalize_audits(
        args.project,
        code,
        artifact["repos"],
        cards_root=args.cards_root,
        dry_run=args.dry_run,
    )
    if from_corrigir and artifact["audit"].get("status") == "skipped":
        agent_actions.append(
            f"Optional: write {AUDIT_FILENAME} with repos.{{clone}} audit markdown for gh pr comment."
        )
    artifact["resolve"] = (
        resolve_pr_review_threads(artifact["repos"], dry_run=args.dry_run)
        if from_corrigir
        else {"status": "skipped", "reason": "Resolve only when leaving Corrigir"}
    )
    if artifact["resolve"].get("status") == "needs_work":
        agent_actions.append("Resolve review threads failed (gh graphql). Re-run Finalize or resolve manually.")

    resolve_bad = (artifact.get("resolve") or {}).get("status") == "needs_work"
    audit_bad = (artifact.get("audit") or {}).get("status") == "needs_work"
    block_move = media_bad or notebook_bad or resolve_bad or audit_bad

    created_new = any(
        (row.get("pr") or {}).get("status") in ("created", "would_create") for row in artifact["repos"]
    )
    ch = find_checklist(qa_step)
    if block_move:
        artifact["checklist"] = {
            "status": "skipped",
            "reason": "blocked until evidence/resolve/audit are ok",
        }
    elif args.skip_checklist or not should_toggle_checklist(args.project, created_new):
        artifact["checklist"] = {
            "status": "skipped",
            "reason": "checklist runs only when Olie creates a new pull request",
        }
    elif not ch:
        artifact["checklist"] = {"status": "error", "error": "Pull Request criado checklist missing"}
    elif args.dry_run:
        artifact["checklist"] = {
            "status": "would_toggle",
            "id": ch.get("id"),
            "name": ch.get("name"),
        }
    else:
        try:
            res = toggle_checklist(mgmt_token, project_id, int(ch["id"]))
            artifact["checklist"] = {
                "status": "toggled",
                "id": ch.get("id"),
                "name": ch.get("name"),
                "response": res,
            }
        except Exception as e:  # noqa: BLE001
            artifact["checklist"] = {"status": "error", "error": str(e)[:400]}

    if block_move:
        artifact["move"] = {
            "status": "skipped",
            "reason": "blocked until evidence/resolve/audit are ok",
        }
    else:
        artifact["move"] = move_card(
            mcp_token=mcp_token,
            mgmt_token=mgmt_token,
            project_id=project_id,
            code=code,
            step=qa_step,
            expect_name="QA/CR",
            dry_run=args.dry_run,
            skip=args.skip_move,
            project=project,
            ensure_assignee=True,
            host_project=args.project,
        )
    if artifact["move"].get("status") == "error":
        agent_actions.append(
            "Move failed. Check docs form (incoming), board assignee (Em progresso outgoing 8663), then re-run Finalize."
        )
    if artifact["move"].get("verified") is False:
        agent_actions.append(
            f"Card not on QA/CR after move; current steps={artifact['move'].get('verified_steps')}"
        )

    # Final status
    lint_ok = all((r.get("commitlint") or {}).get("ok", True) for r in artifact["repos"]) or not artifact["repos"]
    pr_bad = any(
        (r.get("pr") or {}).get("status") in ("needs_work", "error", "blocked") for r in artifact["repos"]
    )
    moved = artifact.get("move") or {}
    move_ok = args.skip_move or args.dry_run or (
        moved.get("status") == "moved" and moved.get("verified") is not False
    )
    ch_ok = (artifact.get("checklist") or {}).get("status") in ("toggled", "would_toggle", "skipped")
    media_bad = (artifact.get("media") or {}).get("evidence", {}).get("status") == "needs_work"
    resolve_bad = (artifact.get("resolve") or {}).get("status") == "needs_work"
    audit_bad = (artifact.get("audit") or {}).get("status") == "needs_work"
    forms_prs = (artifact.get("forms") or {}).get("prs") or {}
    forms_written = forms_prs.get("written") or []
    forms_bad = forms_prs.get("status") == "error" or (
        bool(forms_prs.get("updates"))
        and bool(forms_written)
        and all(item.get("status") == "skipped" for item in forms_written)
    )

    if not lint_ok or pr_bad or media_bad or resolve_bad or audit_bad or forms_bad:
        artifact["status"] = "needs_work"
    elif not move_ok or not ch_ok:
        artifact["status"] = "needs_work"
    elif args.dry_run:
        artifact["status"] = "pass"  # plan ok
        artifact["note"] = "dry-run plan only; re-run without --dry-run to apply"
    else:
        artifact["status"] = "pass"
        # Script owned I/O — Phase B is confirm-only.
        agent_actions[:] = [
            "Phase B: confirm repos/PRs/move/media/resolve in latest.json (no MCP/gh re-drive).",
        ]

    artifact["agent_actions"] = agent_actions
    write_artifact(args.out_dir, artifact)
    print(json.dumps({"status": artifact["status"], "out": str(args.out_dir / "latest.json")}))
    return 0 if artifact["status"] in ("pass",) or args.dry_run else 1


if __name__ == "__main__":
    raise SystemExit(main())
