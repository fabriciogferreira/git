#!/usr/bin/env python3
"""Finalize Opbed: gates → CS Fixer → commit → push main."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lib"))

from opbed_finalize.plan import (  # noqa: E402
    artifact_status,
    blockers,
    commit_message,
    dirty_commit_paths,
    needs_coverage,
    needs_mutation,
    skip_mutation,
    skip_tests,
)
from tests.run import changed_paths, git_root, resolve_repo_dir  # noqa: E402

VERSION = 1


def log(msg: str) -> None:
    print(msg, flush=True)


def git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(repo), *args], text=True, capture_output=True)


def load_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None
    return payload if isinstance(payload, dict) else None


def data_dir() -> Path:
    return Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share"))) / "project-card-manager"


def card_meta_git(code: str) -> Path:
    host = Path(
        os.environ.get("WORKVM_HOST_CARD_ROOT")
        or str(Path.home() / ".local/share/workvm/host-cards")
    )
    return host / "opbed" / f"opbed-{code}" / "worktree" / "git"


def resolve_meta(code: str) -> Path:
    card = card_meta_git(code)
    if (card / ".git").exists():
        return card
    return ROOT


def run_cs_fixer(card_id: str, backend: Path) -> dict[str, Any]:
    container = f"hc-{card_id}-backend-1"
    probe = subprocess.run(
        ["docker", "inspect", "-f", "{{.State.Running}}", container],
        text=True,
        capture_output=True,
    )
    if probe.returncode != 0 or probe.stdout.strip() != "true":
        return {"status": "error", "reason": f"container {container} parado"}
    cp = subprocess.run(
        [
            "docker", "exec", "-w", "/srv", container,
            "vendor/bin/php-cs-fixer", "fix",
            "--config=.php-cs-fixer.dist.php", "--diff", "--ansi",
        ],
        text=True,
        capture_output=True,
    )
    return {
        "status": "ok" if cp.returncode == 0 else "needs_work",
        "exit_code": cp.returncode,
        "tail": (cp.stdout or cp.stderr or "").splitlines()[-20:],
        "repo": str(backend),
    }


def commit_repo(repo: Path, message: str, paths: list[str]) -> dict[str, Any]:
    if not paths:
        return {"status": "clean"}
    present = [path for path in paths if (repo / path).exists() or (repo / path).is_symlink()]
    missing = [path for path in paths if path not in present]
    if present:
        add = git(repo, "add", "--", *present)
        if add.returncode != 0:
            return {"status": "needs_work", "reason": add.stderr.strip() or "git add falhou"}
    if missing:
        # Already-staged deletions are gone from index + worktree; `git add` then fails the pathspec.
        remove = git(repo, "rm", "--cached", "--ignore-unmatch", "--", *missing)
        if remove.returncode != 0:
            return {"status": "needs_work", "reason": remove.stderr.strip() or "git rm falhou"}
    staged = git(repo, "diff", "--cached", "--name-only")
    if not staged.stdout.strip():
        return {"status": "clean"}
    commit = git(repo, "commit", "-m", message)
    if commit.returncode != 0:
        return {"status": "needs_work", "reason": (commit.stderr or commit.stdout).strip()}
    sha = git(repo, "rev-parse", "--short=12", "HEAD").stdout.strip()
    return {"status": "committed", "sha": sha, "message": message}


def push_repo(repo: Path) -> dict[str, Any]:
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
    if branch != "main":
        return {"status": "needs_work", "reason": f"branch `{branch}` (esperado main)"}
    ahead = git(repo, "rev-list", "--count", "origin/main..HEAD")
    if ahead.returncode == 0 and ahead.stdout.strip() == "0":
        dirty = git(repo, "status", "--porcelain").stdout.strip()
        if not dirty:
            return {"status": "clean"}
    push = git(repo, "push", "origin", "HEAD")
    if push.returncode != 0:
        return {"status": "needs_work", "reason": (push.stderr or push.stdout).strip()}
    return {"status": "ok"}


def render_md(data: dict[str, Any]) -> str:
    lines = [
        f"# Finalize — {data['code']}",
        "",
        f"- status: `{data['status']}`",
        f"- measured_at: {data['measured_at']}",
        "",
    ]
    if data.get("blockers"):
        lines.append("## Blockers")
        lines.append("")
        for item in data["blockers"]:
            lines.append(f"- {item}")
        lines.append("")
    lines += ["| Repo | Commit | Push |", "| --- | --- | --- |"]
    for name, info in (data.get("repos") or {}).items():
        lines.append(
            f"| {name} | `{info.get('commit', {}).get('status', '')}` | "
            f"`{info.get('push', {}).get('status', '')}` |"
        )
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--code", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    if args.project != "opbed":
        log("opbed-finalize: só --project opbed")
        return 1

    code = args.code.lower()
    meta_git = resolve_meta(code)
    host = Path(
        os.environ.get("WORKVM_HOST_CARD_ROOT")
        or str(Path.home() / ".local/share/workvm/host-cards")
    )
    card_id = f"opbed-{code}"
    wt_root = host / "opbed" / card_id / "worktree"
    backend = resolve_repo_dir("opbed", wt_root, "opbed-backend", "pest")
    frontend = resolve_repo_dir("opbed", wt_root, "opbed-frontend", "opbed_front")
    repos = {
        "opbed-backend": backend,
        "opbed-frontend": frontend,
        "git": meta_git,
    }

    artifacts = data_dir()
    tests_payload = load_json(artifacts / "tests" / "opbed" / code / "latest.json")
    tests = artifact_status(tests_payload)
    tests_measured_at = str((tests_payload or {}).get("measured_at") or "")
    typecheck = artifact_status(load_json(artifacts / "typecheck" / "opbed" / code / "latest.json"))
    coverage = artifact_status(load_json(artifacts / "coverage" / "opbed" / code / "latest.json"))
    mutation_payload = load_json(artifacts / "mutation" / "opbed" / code / "latest.json")
    mutation = artifact_status(mutation_payload)
    ledger = artifacts / "ledgers" / "opbed" / "mutation-ledger.md"
    ledger_text = ledger.read_text(encoding="utf-8") if ledger.is_file() else ""
    if skip_mutation(ledger_text) and mutation not in {"pass", "empty"}:
        mutation = "skipped"
    tests_ledger = artifacts / "ledgers" / "opbed" / "tests-ledger.md"
    tests_ledger_text = tests_ledger.read_text(encoding="utf-8") if tests_ledger.is_file() else ""
    if skip_tests(tests_ledger_text, tests_measured_at) and tests not in {"pass", "empty"}:
        tests = "skipped"

    backend_paths, _ = changed_paths(backend, "main", base_required=False) if (backend / ".git").exists() else ([], None)
    frontend_paths, _ = changed_paths(frontend, "main", base_required=False) if (frontend / ".git").exists() else ([], None)
    meta_paths, _ = changed_paths(meta_git, "main", base_required=False) if (meta_git / ".git").exists() else ([], None)

    commits_json = load_json(meta_git / "opbed" / "finalize-commits.json")
    dirty: dict[str, list[str]] = {}
    branches: dict[str, str] = {}
    messages: dict[str, str | None] = {}
    for name, path in repos.items():
        if not (path / ".git").exists():
            continue
        porcelain = git(path, "status", "--porcelain").stdout
        dirty_paths = dirty_commit_paths(porcelain)
        if dirty_paths:
            dirty[name] = dirty_paths
        branches[name] = git(path, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        messages[name] = commit_message(commits_json, name)

    found = blockers(
        tests=tests,
        typecheck=typecheck,
        coverage=coverage,
        mutation=mutation,
        require_coverage=needs_coverage(backend_paths),
        require_mutation=needs_mutation(backend_paths) and not skip_mutation(ledger_text),
        dirty_repos=list(dirty),
        messages=messages,
        branches=branches,
    )

    out_dir = artifacts / "pre-qa" / "opbed" / code
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir = out_dir / stamp
    run_dir.mkdir(parents=True, exist_ok=True)

    result_repos: dict[str, Any] = {}
    format_info: dict[str, Any] = {"status": "skipped"}
    status = "needs_work" if found else "pass"

    if not found and dirty.get("opbed-backend") and not args.dry_run:
        format_info = run_cs_fixer(card_id, backend)
        if format_info.get("status") != "ok":
            found.append(format_info.get("reason") or "PHP CS Fixer falhou")
            status = "needs_work" if format_info.get("status") == "needs_work" else "error"
        else:
            porcelain = git(backend, "status", "--porcelain").stdout
            dirty["opbed-backend"] = dirty_commit_paths(porcelain)
            if dirty["opbed-backend"] and not messages.get("opbed-backend"):
                found.append("opbed-backend sujo sem mensagem em opbed/finalize-commits.json")
                status = "needs_work"

    if not found:
        for name, path in repos.items():
            info: dict[str, Any] = {"path": str(path)}
            paths = dirty.get(name) or []
            if args.dry_run:
                info["commit"] = {"status": "would_commit" if paths else "clean", "paths": paths}
                info["push"] = {"status": "would_push" if paths else "clean"}
            else:
                message = messages.get(name) or ""
                info["commit"] = commit_repo(path, message, paths) if paths else {"status": "clean"}
                if info["commit"]["status"] == "needs_work":
                    found.append(f"{name}: {info['commit'].get('reason')}")
                    status = "needs_work"
                    info["push"] = {"status": "skipped"}
                else:
                    info["push"] = push_repo(path)
                    if info["push"]["status"] == "needs_work":
                        found.append(f"{name} push: {info['push'].get('reason')}")
                        status = "needs_work"
            result_repos[name] = info
        if found:
            status = "needs_work"
        elif args.dry_run:
            status = "pass"

    data = {
        "version": VERSION,
        "project": "opbed",
        "code": code,
        "measured_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "status": status if not found else ("error" if status == "error" else "needs_work"),
        "gates": {
            "tests": tests,
            "typecheck": typecheck,
            "coverage": coverage,
            "mutation": mutation,
        },
        "changed": {
            "opbed-backend": backend_paths,
            "opbed-frontend": frontend_paths,
            "git": meta_paths,
        },
        "format": format_info,
        "repos": result_repos,
        "blockers": found,
        "agent_action": None if not found else "Fix blockers, then re-run manager Finalize.",
        "git_root": str(git_root()),
    }
    md = render_md(data)
    for target in (out_dir, run_dir):
        (target / "latest.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (target / "latest.md").write_text(md, encoding="utf-8")
    log(md)
    log(f"JSON: {out_dir / 'latest.json'}")
    return 0 if data["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
