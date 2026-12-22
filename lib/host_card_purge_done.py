#!/usr/bin/env python3
"""GC de host-cards em Concluído há ≥ N dias (login / project-start).

Problema: cards “mortos” no funil ainda ocupam worktree, mut/cov e redes;
destroy no finish/Finalize às vezes não roda. Purge no login limpa o backlog
sem acoplar ao open.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

LIB = Path(__file__).resolve().parent
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))

from dev_funnel import load as load_funnel  # noqa: E402
from host_card_e2e_strip_code import strip_project_features  # noqa: E402
from pre_qa.mgmt import get_project_details, load_mcp_token  # noqa: E402

FUNNEL_PROJECTS = ("olie", "locav", "televisao")
DEFAULT_DAYS = 10

# Personal private test suites (branch per card). Purge should eventually
# merge matching remote branches into suite `main` before destroy.
# See olie/prompts/workflow-policy/private-test-repos.md § Auto-merge.
PRIVATE_TEST_REPOS: dict[str, tuple[str, ...]] = {
    "olie": ("fabriciogferreira/olie-fronts-tests",),
    "televisao": (
        "fabriciogferreira/televisao-front-tests",
        "fabriciogferreira/televisao-meet-front-tests",
    ),
}


def host_card_root() -> Path:
    raw = os.environ.get("WORKVM_HOST_CARD_ROOT") or ""
    if raw:
        return Path(raw)
    xdg = os.environ.get("XDG_DATA_HOME") or str(Path.home() / ".local" / "share")
    return Path(xdg) / "workvm" / "host-cards"


def meta_repo() -> Path:
    return LIB.parent


def parse_iso(raw: str | None) -> datetime | None:
    if not raw or not isinstance(raw, str):
        return None
    text = raw.strip().replace(" ", "T")
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def days_since(then: datetime, now: datetime | None = None) -> int:
    now = now or datetime.now(timezone.utc)
    return max(0, int((now - then).total_seconds() // 86400))


def concluido_entered_at(project: dict[str, Any], host_project: str) -> datetime | None:
    """Quando o card entrou em Concluído (pivot.created_at), ou None se não estiver."""
    funnel = load_funnel(host_project)
    done_id = int(funnel.STEPS["Concluído"])
    for step in project.get("funnel_steps") or []:
        if not isinstance(step, dict):
            continue
        try:
            sid = int(step.get("id") or 0)
        except (TypeError, ValueError):
            continue
        if sid != done_id:
            continue
        pivot = step.get("pivot") if isinstance(step.get("pivot"), dict) else {}
        return parse_iso(
            (pivot or {}).get("created_at")
            or (pivot or {}).get("linked_at")
            or project.get("updated_at")
        )
    return None


def list_local_funnel_cards(root: Path | None = None) -> list[tuple[str, str, Path]]:
    root = root or host_card_root()
    out: list[tuple[str, str, Path]] = []
    for project in FUNNEL_PROJECTS:
        base = root / project
        if not base.is_dir():
            continue
        for meta in sorted(base.glob("*/meta.json")):
            try:
                data = json.loads(meta.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            code = str(data.get("code") or "").strip()
            proj = str(data.get("project") or project).strip().lower()
            if not code or proj not in FUNNEL_PROJECTS:
                continue
            out.append((proj, code, meta.parent))
    return out


def card_dirty_repos(card_dir: Path) -> list[str]:
    """Repos git sujos sob worktree/<repo> (depth 1) + worktree/git."""
    wt = card_dir / "worktree"
    if not wt.is_dir():
        return []
    candidates: list[Path] = []
    for child in sorted(wt.iterdir()):
        if (child / ".git").exists():
            candidates.append(child)
    git_meta = wt / "git"
    if (git_meta / ".git").exists() and git_meta not in candidates:
        candidates.append(git_meta)

    dirty: list[str] = []
    for repo in candidates:
        try:
            proc = subprocess.run(
                ["git", "-C", str(repo), "status", "--porcelain", "-uall"],
                check=False,
                capture_output=True,
                text=True,
                timeout=60,
            )
        except (OSError, subprocess.TimeoutExpired):
            continue
        if (proc.stdout or "").strip():
            dirty.append(str(repo))
    return dirty


@dataclass
class PurgeDecision:
    project: str
    code: str
    card_dir: Path
    action: str  # purge|skip_not_done|skip_young|skip_dirty|skip_error|destroyed|dry_run
    days: int | None = None
    detail: str = ""


def decide_card(
    project: str,
    code: str,
    card_dir: Path,
    *,
    mcp_token: str,
    min_days: int,
    now: datetime | None = None,
) -> PurgeDecision:
    now = now or datetime.now(timezone.utc)
    try:
        details = get_project_details(mcp_token, code)
    except Exception as exc:  # noqa: BLE001 — login best-effort
        return PurgeDecision(project, code, card_dir, "skip_error", detail=str(exc)[:200])

    entered = concluido_entered_at(details, project)
    if entered is None:
        return PurgeDecision(project, code, card_dir, "skip_not_done")

    age = days_since(entered, now)
    if age < min_days:
        return PurgeDecision(
            project,
            code,
            card_dir,
            "skip_young",
            days=age,
            detail=f"concluído há {age}d (<{min_days})",
        )

    dirty = card_dirty_repos(card_dir)
    if dirty:
        short = ", ".join(Path(p).name for p in dirty[:4])
        return PurgeDecision(
            project,
            code,
            card_dir,
            "skip_dirty",
            days=age,
            detail=f"dirty: {short}",
        )

    return PurgeDecision(project, code, card_dir, "purge", days=age)


def destroy_card(project: str, code: str, *, dry_run: bool) -> tuple[bool, str]:
    bin_path = meta_repo() / "bin" / "workvm-host-card"
    if dry_run:
        return True, "dry-run"
    if not bin_path.is_file():
        return False, f"bin ausente: {bin_path}"
    proc = subprocess.run(
        [str(bin_path), "destroy", "--project", project, "--code", code],
        check=False,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        err = (proc.stderr or proc.stdout or f"exit {proc.returncode}").strip()
        return False, err[:300]
    return True, "destroyed"


def merge_private_test_branches_for_card(
    project: str,
    code: str,
    *,
    branch: str | None = None,
    dry_run: bool = False,
) -> list[str]:
    """Merge private suite branches for a purged card into suite ``main``.

    TODO(private-test-repos): implement with ``gh`` / git:
      - resolve product card branch name (``branch`` or from meta / MCP)
      - for each repo in PRIVATE_TEST_REPOS[project]: find remote branch
        (exact name, else containing ``code``)
      - ff-only (or clean merge) into ``main``; delete remote branch on success
      - on conflict: log only — never fail purge/destroy

    Returns human log lines (empty until implemented).
    """
    repos = PRIVATE_TEST_REPOS.get(project.lower(), ())
    if not repos:
        return []
    label = branch or code
    mode = "dry-run" if dry_run else "todo"
    return [
        f"private-suite merge {mode}: {repo} branch~{label} → main "
        f"(not implemented yet; see private-test-repos.md)"
        for repo in repos
    ]


def run_purge(
    *,
    min_days: int = DEFAULT_DAYS,
    dry_run: bool = False,
    root: Path | None = None,
) -> int:
    if os.environ.get("WORKVM_HOST_CARD_PURGE_DONE", "1").strip() in ("0", "false", "no"):
        print("workvm-host-card-purge-done: disabled (WORKVM_HOST_CARD_PURGE_DONE=0)", file=sys.stderr)
        return 0

    try:
        token = load_mcp_token()
    except SystemExit as exc:
        print(f"workvm-host-card-purge-done: skip ({exc})", file=sys.stderr)
        return 0

    cards = list_local_funnel_cards(root)
    if not cards:
        print("workvm-host-card-purge-done: nenhum host-card funnel local", file=sys.stderr)
        return 0

    purged = 0
    skipped = 0
    errors = 0
    for project, code, card_dir in cards:
        decision = decide_card(
            project, code, card_dir, mcp_token=token, min_days=min_days
        )
        if decision.action == "purge":
            # Spec e2e deixa de ser da branch: tira CODE do nome em tests/features/.
            for row in strip_project_features(project, code=code, dry_run=dry_run):
                print(
                    f"workvm-host-card-purge-done: e2e {row['status']} "
                    f"{row['from']} → {row['to']}",
                    file=sys.stderr,
                )
            # Private suite branches → main (non-fatal). See private-test-repos.md.
            for line in merge_private_test_branches_for_card(
                project, code, dry_run=dry_run
            ):
                print(f"workvm-host-card-purge-done: {line}", file=sys.stderr)
            ok, detail = destroy_card(project, code, dry_run=dry_run)
            if ok:
                purged += 1
                tag = "dry-run" if dry_run else "purged"
                print(
                    f"workvm-host-card-purge-done: {tag} {code} "
                    f"(concluído há {decision.days}d)",
                    file=sys.stderr,
                )
            else:
                errors += 1
                print(
                    f"workvm-host-card-purge-done: destroy falhou {code}: {detail}",
                    file=sys.stderr,
                )
            continue

        skipped += 1
        if decision.action == "skip_dirty":
            print(
                f"workvm-host-card-purge-done: skip {code} "
                f"(concluído há {decision.days}d, {decision.detail})",
                file=sys.stderr,
            )
        elif decision.action == "skip_error":
            errors += 1
            print(
                f"workvm-host-card-purge-done: skip {code} (MCP: {decision.detail})",
                file=sys.stderr,
            )
        elif decision.action == "skip_young" and os.environ.get("WORKVM_HOST_CARD_PURGE_DONE_VERBOSE"):
            print(
                f"workvm-host-card-purge-done: keep {code} ({decision.detail})",
                file=sys.stderr,
            )

    print(
        f"workvm-host-card-purge-done: done purged={purged} skipped={skipped} errors={errors}",
        file=sys.stderr,
    )
    return 0 if errors == 0 else 1


def main(argv: list[str] | None = None) -> int:
    env_days = os.environ.get("WORKVM_HOST_CARD_PURGE_DONE_DAYS", "").strip()
    default_days = DEFAULT_DAYS
    if env_days.isdigit():
        default_days = int(env_days)

    parser = argparse.ArgumentParser(
        description="Destroy local host-cards in Concluído for ≥ N days (skip dirty)."
    )
    parser.add_argument(
        "--days",
        type=int,
        default=default_days,
        help=f"minimum days in Concluído (default {default_days})",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="decide and log without calling destroy",
    )
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="override WORKVM_HOST_CARD_ROOT (tests)",
    )
    args = parser.parse_args(argv)
    if args.days < 0:
        print("error: --days must be ≥ 0", file=sys.stderr)
        return 2
    return run_purge(min_days=args.days, dry_run=args.dry_run, root=args.root)


if __name__ == "__main__":
    raise SystemExit(main())
