#!/usr/bin/env python3
"""Selective Olie host-card product repos (workspace + card clones).

Open/ensure keep api-main (+ meta `git` outside this list) for author/QA work.
Extra product repos are inferred from this card's title/description and Caderno
pages (not media/PR chatter or child titles), Card Spec PRs, card branches on
base clones, an existing `repos.json`, and explicit adds — then written to
`olie/cards/<CODE>/repos.json` so prepare/bind only mount what the card needs.

Exception: when the Card Spec says the card is in production review
('Revisão produção' / variants), the Cursor workspace is **meta-only** (`git`)
so gui1 review does not pay product-repo Rules tokens. `repos.json` stays sticky
for later Corrigir / Expand Repos.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Iterable

OLIE_PRODUCT_REPOS: tuple[str, ...] = (
    "api-main",
    "olie-fronts",
    "backoffice",
    "landing",
    "docker-workspace",
    "websocket",
    "docs",
)

ALWAYS_REPOS: tuple[str, ...] = ("api-main",)

# Sentinel for bind/workspace: no product folders (meta `git` only).
META_ONLY_SENTINEL = "__meta_only__"

# Logical production-review stages (Olie / Locav / Televisão labels).
PRODUCTION_REVIEW_STAGES: frozenset[str] = frozenset(
    {
        "Revisão produção",
        "Revisão de produção",
        "Revisão em Produção",
    }
)

# GitHub slug → workspace folder name under worktree/
_GITHUB_SLUG_TO_REPO: dict[str, str] = {
    "api-main": "api-main",
    "olie-fronts": "olie-fronts",
    "backoffice": "backoffice",
    "landing": "landing",
    "docker-workspace": "docker-workspace",
    "websocket": "websocket",
    "docs": "docs",
}

_PR_HEADING_RE = re.compile(
    r"^##\s+olie-ai/(?P<slug>[A-Za-z0-9._-]+)#\d+\s*$",
    re.MULTILINE,
)

# Clear Card Spec signals → product repo, no LLM. `tela` alone is not enough:
# backend cards often name the screen they must leave unchanged.
# Bare `front` is trusted on this card's title/description only — Caderno pages
# of an epic list child titles ("1.14 Front da configuração…").
_SPEC_IDENTITY_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "olie-fronts",
        re.compile(
            r"(?i)(?:"
            r"\bolie-fronts\b|front[\s-]?end|\bfront\b|\bvue\b|\bprimevue\b|"
            r"\bcockpit\b|\bplaywright\b|\be2e\b"
            r")"
        ),
    ),
    ("backoffice", re.compile(r"(?i)(?:\bbackoffice\b|\berp\b)")),
    ("landing", re.compile(r"(?i)\blanding(?:[\s-]?page)?\b")),
    ("websocket", re.compile(r"(?i)\bwebsocket\b")),
    ("docs", re.compile(r"(?i)\bmintlify\b")),
    ("docker-workspace", re.compile(r"(?i)\bdocker-workspace\b")),
)
_SPEC_NOTEBOOK_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "olie-fronts",
        re.compile(
            r"(?i)(?:"
            r"\bolie-fronts\b|front[\s-]?end|\bvue\b|\bprimevue\b|"
            r"\bcockpit\b|\bplaywright\b|\be2e\b"
            r")"
        ),
    ),
    ("backoffice", re.compile(r"(?i)(?:\bbackoffice\b|\berp\b)")),
    ("landing", re.compile(r"(?i)\blanding(?:[\s-]?page)?\b")),
    ("websocket", re.compile(r"(?i)\bwebsocket\b")),
    ("docs", re.compile(r"(?i)\bmintlify\b")),
    ("docker-workspace", re.compile(r"(?i)\bdocker-workspace\b")),
)
_PROJECT_MD_DUMP_RE = re.compile(
    r"^## (?:Meta|Description|Current funnel step|Tags|Docs form|Parent|Children)\s*$",
    re.MULTILINE,
)

# Weaker hints: maybe an extra repo, so the LLM pass may still run.
# Do not treat dump boilerplate (`docs` form, Postman question) as a signal.
_SPEC_KEYWORD_RE = re.compile(
    r"(?i)\b("
    r"olie-fronts|front[\s-]?end|\bfront\b|vue|primevue|management\b|cockpit|"
    r"backoffice|\berp\b|landing|mintlify|websocket|"
    r"playwright|e2e\b"
    r")\b"
)

_JSON_FENCE_RE = re.compile(
    r"```(?:json)?\s*(\{.*?\})\s*```",
    re.DOTALL | re.IGNORECASE,
)

BranchDetector = Callable[[Path, str], bool]


def known_repo(name: str) -> bool:
    return name in OLIE_PRODUCT_REPOS


def is_production_review_stage(name: str | None) -> bool:
    return (name or "").strip() in PRODUCTION_REVIEW_STAGES


def funnel_step_names_from_slim(cards_dir: Path, code: str) -> list[str]:
    """Current funnel step labels from Card Spec `project.slim.json`."""
    code_u = (code or "").strip().upper()
    if not code_u:
        return []
    path = Path(cards_dir) / code_u / "project.slim.json"
    if not path.is_file():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    project = raw.get("project") if isinstance(raw, dict) else None
    if not isinstance(project, dict):
        return []
    names: list[str] = []
    for step in project.get("funnel_steps") or []:
        if not isinstance(step, dict):
            continue
        for key in ("catalog_name", "name"):
            label = step.get(key)
            if isinstance(label, str) and label.strip():
                text = label.strip()
                if text not in names:
                    names.append(text)
                break
    return names


def is_production_review_card(cards_dir: Path, code: str) -> bool:
    """True when Card Spec current step is production review (gui1-only open)."""
    return any(is_production_review_stage(n) for n in funnel_step_names_from_slim(cards_dir, code))


def workspace_mode_for_card(cards_dir: Path, code: str) -> str:
    """Return `meta-only` (production review) or `product` (author/QA)."""
    if is_production_review_card(cards_dir, code):
        return "meta-only"
    return "product"


def normalize_repo_list(names: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for raw in names:
        name = (raw or "").strip()
        if not name or name in seen or not known_repo(name):
            continue
        seen.add(name)
        out.append(name)
    # Stable product order, always with ALWAYS first when present.
    order = {n: i for i, n in enumerate(OLIE_PRODUCT_REPOS)}
    out.sort(key=lambda n: order.get(n, 999))
    for always in reversed(ALWAYS_REPOS):
        if always in out:
            out.remove(always)
            out.insert(0, always)
        else:
            out.insert(0, always)
    return out


def parse_prs_md(text: str) -> set[str]:
    found: set[str] = set()
    for match in _PR_HEADING_RE.finditer(text or ""):
        slug = match.group("slug")
        repo = _GITHUB_SLUG_TO_REPO.get(slug)
        if repo:
            found.add(repo)
    return found


def default_branch_detector(base_clone: Path, code: str) -> bool:
    """True when the base clone has a local/remote branch whose name contains code."""
    git_meta = base_clone / ".git"
    if not code or not (git_meta.exists() or git_meta.is_file()):
        return False
    try:
        proc = subprocess.run(
            ["git", "-C", str(base_clone), "branch", "-a", "--list", f"*{code}*"],
            check=False,
            capture_output=True,
            text=True,
            timeout=20,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    return bool((proc.stdout or "").strip())


def detect_branch_repos(
    git_root: Path,
    code: str,
    *,
    detector: BranchDetector | None = None,
) -> set[str]:
    detect = detector or default_branch_detector
    code_u = (code or "").strip()
    if not code_u:
        return set()
    found: set[str] = set()
    for name in OLIE_PRODUCT_REPOS:
        base = git_root / "olie" / name
        if detect(base, code_u):
            found.add(name)
    return found


def load_repos_json(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return raw if isinstance(raw, dict) else {}


def repos_from_payload(payload: dict) -> list[str]:
    repos = payload.get("repos")
    if not isinstance(repos, list):
        return []
    return normalize_repo_list(str(x) for x in repos if isinstance(x, str))


def merge_sources(*maps: dict[str, list[str]]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for mapping in maps:
        for repo, tags in mapping.items():
            bucket = out.setdefault(repo, [])
            for tag in tags:
                if tag not in bucket:
                    bucket.append(tag)
    return out


def build_repos_payload(
    *,
    code: str,
    repos: Iterable[str],
    sources: dict[str, list[str]] | None = None,
) -> dict:
    normalized = normalize_repo_list(repos)
    src = sources or {}
    trimmed_sources = {
        name: list(src.get(name) or (["always"] if name in ALWAYS_REPOS else ["manual"]))
        for name in normalized
    }
    for always in ALWAYS_REPOS:
        tags = trimmed_sources.setdefault(always, [])
        if "always" not in tags:
            tags.insert(0, "always")
    return {
        "version": 1,
        "code": code.strip().upper(),
        "repos": normalized,
        "sources": trimmed_sources,
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def write_repos_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2) + "\n"
    path.write_text(text, encoding="utf-8")


def resolve_olie_repos(
    *,
    cards_dir: Path,
    code: str,
    git_root: Path,
    extra: Iterable[str] | None = None,
    force_front: bool = False,
    detector: BranchDetector | None = None,
    write: bool = True,
) -> dict:
    """Union existing file + PRs + branches + Card Spec + extras; always api-main.

    Never shrinks an existing repos.json (sticky expand).
    """
    code_u = code.strip().upper()
    cards_dir = Path(cards_dir)
    path = cards_dir / code_u / "repos.json"
    existing = load_repos_json(path)
    existing_repos = set(repos_from_payload(existing))
    existing_sources = existing.get("sources") if isinstance(existing.get("sources"), dict) else {}

    sources: dict[str, list[str]] = {}
    for name in existing_repos:
        tags = existing_sources.get(name) if isinstance(existing_sources.get(name), list) else []
        sources[name] = [str(t) for t in tags] if tags else ["file"]

    prs_path = cards_dir / code_u / "prs.md"
    pr_repos: set[str] = set()
    if prs_path.is_file():
        pr_repos = parse_prs_md(prs_path.read_text(encoding="utf-8"))
        for name in pr_repos:
            sources.setdefault(name, [])
            if "prs" not in sources[name]:
                sources[name].append("prs")

    branch_repos = detect_branch_repos(Path(git_root), code_u, detector=detector)
    for name in branch_repos:
        sources.setdefault(name, [])
        if "branch" not in sources[name]:
            sources[name].append("branch")

    extras = {n.strip() for n in (extra or []) if n and known_repo(n.strip())}
    for name in extras:
        sources.setdefault(name, [])
        if "manual" not in sources[name]:
            sources[name].append("manual")

    spec_repos = spec_scope_repos(cards_dir, code_u)
    for name in spec_repos:
        sources.setdefault(name, [])
        if "spec" not in sources[name]:
            sources[name].append("spec")

    if force_front:
        sources.setdefault("olie-fronts", [])
        if "stack_front" not in sources["olie-fronts"]:
            sources["olie-fronts"].append("stack_front")

    for always in ALWAYS_REPOS:
        sources.setdefault(always, [])
        if "always" not in sources[always]:
            sources[always].insert(0, "always")

    merged = existing_repos | pr_repos | branch_repos | extras | spec_repos | set(ALWAYS_REPOS)
    if force_front:
        merged.add("olie-fronts")

    payload = build_repos_payload(code=code_u, repos=merged, sources=sources)
    if write:
        write_repos_json(path, payload)
    return payload


def _slim_identity_text(cards_dir: Path, code_u: str) -> str:
    """Card title and description from the slim dump (name is the usual front signal)."""
    path = Path(cards_dir) / code_u / "project.slim.json"
    if not path.is_file():
        return ""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ""
    project = raw.get("project") if isinstance(raw, dict) else None
    if not isinstance(project, dict):
        return ""
    parts: list[str] = []
    for key in ("name", "description"):
        value = project.get(key)
        if isinstance(value, str) and value.strip():
            parts.append(value.strip())
    return "\n".join(parts)


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def _project_md_scope_text(text: str) -> str:
    """Title + Description of a Card Spec dump; whole file for short fixtures."""
    if not text:
        return ""
    if not _PROJECT_MD_DUMP_RE.search(text):
        return text
    parts: list[str] = []
    for line in text.splitlines():
        if line.startswith("# "):
            parts.append(line)
            break
    match = re.search(
        r"^## Description\s*\n(.*?)(?=^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    if match and match.group(1).strip():
        parts.append(match.group(1).strip())
    return "\n".join(parts)


def _read_notebook_blob(cards_dir: Path, code_u: str) -> str:
    notebook = Path(cards_dir) / code_u / "notebook"
    if not notebook.is_dir():
        return ""
    parts: list[str] = []
    for path in sorted(notebook.glob("*.md")):
        if path.name == "index.md":
            continue
        text = _read_text(path)
        if text:
            parts.append(text)
    return "\n".join(parts)


def _read_identity_blob(cards_dir: Path, code_u: str) -> str:
    """This card's title and description — not children, media, or PR chatter."""
    parts: list[str] = []
    identity = _slim_identity_text(Path(cards_dir), code_u)
    if identity:
        parts.append(identity)
    project_md = Path(cards_dir) / code_u / "project.md"
    if project_md.is_file():
        scoped = _project_md_scope_text(_read_text(project_md))
        if scoped:
            parts.append(scoped)
    return "\n".join(parts)


def _read_spec_blob(cards_dir: Path, code_u: str, limit: int = 80_000) -> str:
    """Identity + Caderno. Media/PRs/README stay out: they cite other cards and review tables."""
    parts = [
        _read_identity_blob(cards_dir, code_u),
        _read_notebook_blob(cards_dir, code_u),
    ]
    return "\n".join(p for p in parts if p)[:limit]


def _repos_matching(blob: str, patterns: tuple[tuple[str, re.Pattern[str]], ...]) -> set[str]:
    found: set[str] = set()
    if not blob:
        return found
    for repo, pattern in patterns:
        if pattern.search(blob):
            found.add(repo)
    return found


def spec_scope_repos(cards_dir: Path, code: str) -> set[str]:
    """Product repos the Card Spec clearly names. Empty when the text is API-only."""
    code_u = code.strip().upper()
    cards_dir = Path(cards_dir)
    return _repos_matching(
        _read_identity_blob(cards_dir, code_u),
        _SPEC_IDENTITY_PATTERNS,
    ) | _repos_matching(
        _read_notebook_blob(cards_dir, code_u),
        _SPEC_NOTEBOOK_PATTERNS,
    )


def spec_keyword_hit(cards_dir: Path, code: str) -> bool:
    return bool(_SPEC_KEYWORD_RE.search(_read_spec_blob(Path(cards_dir), code.strip().upper())))


def is_ambiguous(payload: dict, cards_dir: Path, code: str) -> tuple[bool, str]:
    """Whether an LLM pass may add product repos beyond script infer.

    Clear API-only (PR/branch on api-main, no UI/docs keywords) → False.
    No PR/branch signal, or keywords without non-api evidence → True.
    """
    repos = set(repos_from_payload(payload))
    if repos - set(ALWAYS_REPOS):
        return False, "has_extra_repos"

    sources = payload.get("sources") if isinstance(payload.get("sources"), dict) else {}
    api_tags = {
        str(t)
        for t in (sources.get("api-main") or [])
        if isinstance(t, str)
    }
    strong_api = bool(api_tags & {"prs", "branch"})
    keywords = spec_keyword_hit(Path(cards_dir), code)

    if keywords and not strong_api:
        return True, "keywords_without_signal"
    if not strong_api:
        return True, "no_prs_or_branch"
    # Strong api-main PR/branch and no other repos → trust script; Expand Repos later.
    return False, "api_only_clear"


def llm_mode_from_env(raw: str | None) -> str:
    """Return auto|force|off."""
    text = (raw or "auto").strip().lower()
    if text in ("0", "off", "false", "no", "never"):
        return "off"
    if text in ("1", "on", "true", "yes", "force", "always"):
        return "force"
    return "auto"


def should_run_llm(
    payload: dict,
    cards_dir: Path,
    code: str,
    *,
    mode: str | None = None,
) -> tuple[bool, str]:
    resolved_mode = llm_mode_from_env(mode)
    if resolved_mode == "off":
        return False, "disabled"
    if resolved_mode == "force":
        return True, "forced"
    ambiguous, reason = is_ambiguous(payload, Path(cards_dir), code)
    return ambiguous, reason


def build_llm_prompt(*, code: str, cards_rel: str, known: Iterable[str]) -> str:
    code_u = code.strip().upper()
    known_list = ", ".join(known)
    return f"""You are selecting which Olie product git repos a host-card will need in the Cursor workspace.

Card code: {code_u}
Card Spec directory (relative to cwd): {cards_rel}

Read at least:
- {cards_rel}/project.md (this card's title and Description only)
- {cards_rel}/project.slim.json name + description
- every {cards_rel}/notebook/*.md page (if present)

Do **not** use media.md, prs.md, README dump notes, Children/Parent lists, or other cards' titles to pick repos.

Allowed repo names ONLY:
{known_list}

Rules:
- Always include api-main.
- Include olie-fronts only if THIS card needs management/cockpit UI or front e2e.
- Include backoffice only for ERP/backoffice work.
- Include landing / docs / websocket / docker-workspace only when clearly needed.
- Prefer the smallest set that covers the Spec. Do not guess every repo.
- A child or sibling title that mentions Front is not this card's scope.

Reply with ONE JSON object only (no markdown, no prose), shape:
{{"repos":["api-main","olie-fronts"],"reason":"short why"}}
"""


def extract_repos_from_llm_text(text: str) -> list[str]:
    """Parse repos list from model stdout (raw JSON or fenced)."""
    blob = (text or "").strip()
    if not blob:
        return []

    candidates: list[str] = [blob]
    fence = _JSON_FENCE_RE.search(blob)
    if fence:
        candidates.insert(0, fence.group(1).strip())
    # Last {...} fallback
    start = blob.rfind("{")
    end = blob.rfind("}")
    if start >= 0 and end > start:
        candidates.append(blob[start : end + 1])

    for cand in candidates:
        try:
            raw = json.loads(cand)
        except json.JSONDecodeError:
            continue
        if not isinstance(raw, dict):
            continue
        repos = raw.get("repos")
        if isinstance(repos, list):
            return normalize_repo_list(str(x) for x in repos if isinstance(x, str))
    return []


def apply_llm_repos(
    *,
    cards_dir: Path,
    code: str,
    git_root: Path,
    llm_repos: Iterable[str],
    force_front: bool = False,
    write: bool = True,
) -> dict:
    """Merge LLM picks as sticky extras (source tag: llm)."""
    extras = [n for n in llm_repos if known_repo(n)]
    payload = resolve_olie_repos(
        cards_dir=cards_dir,
        code=code,
        git_root=git_root,
        extra=extras,
        force_front=force_front,
        write=write,
    )
    # Tag llm sources for extras the model added.
    sources = payload.get("sources") if isinstance(payload.get("sources"), dict) else {}
    for name in extras:
        if name in ALWAYS_REPOS:
            continue
        tags = sources.setdefault(name, [])
        if isinstance(tags, list) and "llm" not in tags:
            tags.append("llm")
    payload["sources"] = sources
    if write:
        write_repos_json(Path(cards_dir) / code.strip().upper() / "repos.json", payload)
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Resolve Olie host-card repos.json")
    parser.add_argument("--cards-dir", required=True, type=Path)
    parser.add_argument("--code", required=True)
    parser.add_argument("--git-root", required=True, type=Path)
    parser.add_argument("--extra", action="append", default=[])
    parser.add_argument("--force-front", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument(
        "--print",
        choices=("json", "names", "ambiguous", "prompt", "workspace-mode", "spec"),
        default="names",
    )
    parser.add_argument("--llm-mode", default=None, help="auto|force|off (default env/auto)")
    args = parser.parse_args(argv)

    if args.print == "workspace-mode":
        print(workspace_mode_for_card(args.cards_dir, args.code))
        return 0

    if args.print == "spec":
        print(" ".join(sorted(spec_scope_repos(args.cards_dir, args.code))))
        return 0

    payload = resolve_olie_repos(
        cards_dir=args.cards_dir,
        code=args.code,
        git_root=args.git_root,
        extra=args.extra,
        force_front=args.force_front,
        write=not args.dry_run and args.print not in ("ambiguous", "prompt"),
    )
    if args.print == "json":
        print(json.dumps(payload, indent=2))
    elif args.print == "ambiguous":
        mode = args.llm_mode if args.llm_mode is not None else None
        run, reason = should_run_llm(
            payload,
            args.cards_dir,
            args.code,
            mode=mode,
        )
        print(json.dumps({"run": run, "reason": reason, "repos": payload.get("repos")}, indent=2))
    elif args.print == "prompt":
        code_u = args.code.strip().upper()
        print(
            build_llm_prompt(
                code=code_u,
                cards_rel=f"olie/cards/{code_u}",
                known=OLIE_PRODUCT_REPOS,
            )
        )
    else:
        print(" ".join(payload["repos"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

