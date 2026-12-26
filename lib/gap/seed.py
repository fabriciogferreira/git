#!/usr/bin/env python3
"""Gap seed: Card Spec requirements + change-set tests from every card repo.

Problema: o seed só listava Pest do backend; o agente julgava o card sem Vitest,
Playwright, Cypress ou testes dos outros clones. Este módulo grava latest.json /
latest.md com testes de cada repo alterado; o agente só compara e lista gaps.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ARTIFACT_VERSION = 2
ROOT = Path(__file__).resolve().parents[2]

# it('…') / test('…') / describe('…') / test.describe('…') — Pest, Vitest, Playwright
TITLE_RE = re.compile(
    r"""(?:test\.)?(?P<kind>it|test|describe)(?:\.\w+)?\s*\(\s*(['"])(?P<title>(?:\\.|(?!\2).)*)\2""",
    re.M,
)

E2E_PREFIX = "olie/olie-front-tests/"
E2E_PREFIX_LEGACY = "olie/olie-e2e/"
TV_FRONT_E2E_PREFIX = "televisao/televisao-front-e2e/"
TV_MEET_E2E_PREFIX = "televisao/televisao-meet-front-e2e/"

# (name, git base, kind) — same table as manager Tests.
PROJECT_REPOS: dict[str, list[tuple[str, str, str]]] = {
    "olie": [
        ("api-main", "develop", "pest"),
        ("olie-fronts", "develop", "front"),
        ("backoffice", "master", "front"),
        ("landing", "develop", "front"),
        ("websocket", "develop", "front"),
        ("olie-front-tests", "main", "e2e"),
    ],
    "locav": [
        ("LocavApi", "preview", "pest"),
        ("locav-front", "preview", "front"),
    ],
    "televisao": [
        ("televisao-api", "preview", "pest"),
        ("televisao-front", "preview", "front"),
        ("televisao-meet-front", "preview", "front"),
        ("televisao-meet-core", "preview", "front"),
        ("televisao-front-e2e", "main", "e2e_tv_front"),
        ("televisao-meet-front-e2e", "main", "e2e_tv_meet"),
    ],
    "opbed": [
        ("opbed-backend", "main", "pest"),
        ("opbed-frontend", "main", "front"),
    ],
}

API_REPO = {
    "olie": "api-main",
    "locav": "LocavApi",
    "televisao": "televisao-api",
    "opbed": "opbed-backend",
}

# Projects with no board cards: Gap still collects the change-set; {{ feature }}
# in chat is the requirement, so a missing Card Spec is not an error.
CARDLESS_PROJECTS = frozenset({"opbed"})


def _load_coverage():
    path = ROOT / "lib" / "coverage" / "score.py"
    name = "workvm_coverage_score"
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def git_out(repo: Path, *args: str) -> str:
    r = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    return (r.stdout or "").strip()


def git_lines(repo: Path, *args: str) -> list[str]:
    r = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=False,
        capture_output=True,
        text=True,
    )
    if r.returncode != 0:
        return []
    return [ln for ln in (r.stdout or "").splitlines() if ln.strip()]


def git_root() -> Path:
    return Path(os.environ.get("GIT_ROOT") or str(Path.home() / "git")).expanduser()


def has_git(path: Path) -> bool:
    return (path / ".git").exists()


def extract_titles(path: Path) -> list[dict[str, str]]:
    text = path.read_text(encoding="utf-8", errors="replace")
    out: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for m in TITLE_RE.finditer(text):
        title = (
            m.group("title")
            .replace(r"\'", "'")
            .replace(r'\"', '"')
            .replace(r"\\", "\\")
        )
        item = (m.group("kind"), title)
        if item in seen:
            continue
        seen.add(item)
        out.append({"kind": m.group("kind"), "title": title})
    return out


def merge_base_ref(repo: Path, preferred: str) -> str | None:
    for name in (preferred, "develop", "preview", "main", "master"):
        for ref in (f"origin/{name}", name):
            if git_out(repo, "rev-parse", "--verify", "--quiet", ref):
                return ref
    return None


def changed_paths(repo: Path, base: str) -> list[str]:
    """Commits vs base + staged + unstaged + untracked."""
    if not has_git(repo):
        return []
    paths: set[str] = set()
    ref = merge_base_ref(repo, base)
    if ref:
        paths.update(git_lines(repo, "diff", "--name-only", "--find-renames", f"{ref}...HEAD"))
    paths.update(git_lines(repo, "diff", "--cached", "--name-only", "--find-renames"))
    paths.update(git_lines(repo, "diff", "--name-only", "--find-renames"))
    paths.update(git_lines(repo, "ls-files", "--others", "--exclude-standard"))
    return sorted(paths)


def infer_worktree(api_main: Path, worktree: Path | None) -> Path:
    if worktree is not None:
        return worktree
    return api_main.parent


def resolve_repo_dir(
    project: str,
    worktree: Path,
    api_main: Path,
    name: str,
    kind: str,
) -> Path:
    """Same layout as manager Tests: card worktree, then live GIT_ROOT."""
    api_name = API_REPO.get(project, "api-main")
    if name == api_name:
        return api_main
    if kind == "e2e":
        # Clone privado com .git próprio (host-card). O meta ignora olie/*.
        for cand in (
            worktree / "olie-front-tests",
            worktree / "olie-e2e",
            worktree / "git" / "olie" / "olie-front-tests",
            worktree / "git" / "olie" / "olie-e2e",
        ):
            if has_git(cand):
                return cand
        card_git = worktree / "git"
        if has_git(card_git):
            return card_git
        for cand in (
            git_root() / "olie" / "olie-front-tests",
            git_root() / "olie" / "olie-e2e",
        ):
            if has_git(cand):
                return cand
        live = git_root()
        if has_git(live):
            return live
        return card_git
    if kind in ("e2e_tv_front", "e2e_tv_meet"):
        for cand in (
            worktree / "git" / "televisao" / name,
            worktree / name,
            git_root() / "televisao" / name,
        ):
            if has_git(cand) or (cand / "package.json").is_file():
                return cand
        return git_root() / "televisao" / name
    card = worktree / name
    if has_git(card):
        return card
    if project in ("televisao", "locav", "opbed"):
        live = git_root() / project / name
        if has_git(live):
            return live
    live = git_root() / project / name
    if has_git(live):
        return live
    return card


def find_git_dir(path: Path) -> Path | None:
    cur = path.resolve()
    for _ in range(8):
        if has_git(cur):
            return cur
        if cur.parent == cur:
            return None
        cur = cur.parent
    return None


def suite_prefixes(project: str, name: str, kind: str) -> tuple[str, ...]:
    if kind == "e2e":
        return (E2E_PREFIX, E2E_PREFIX_LEGACY)
    if kind == "e2e_tv_front":
        return (TV_FRONT_E2E_PREFIX,)
    if kind == "e2e_tv_meet":
        return (TV_MEET_E2E_PREFIX,)
    return ()


def repo_changed_paths(
    repo: Path,
    base: str,
    prefixes: tuple[str, ...],
    *,
    meta_suite: bool,
) -> list[str]:
    """Changed paths relative to the product/suite root."""
    if not repo.exists():
        return []
    git_dir = repo if has_git(repo) else find_git_dir(repo)
    if git_dir is None:
        return []
    raw = changed_paths(git_dir, base)
    if meta_suite:
        out: list[str] = []
        for path in raw:
            rel = suite_rel(path, prefixes)
            if rel is not None:
                out.append(rel)
        return out
    if git_dir.resolve() == repo.resolve():
        return raw
    # Package nested in a parent git (TV e2e without own .git).
    try:
        nested = str(repo.resolve().relative_to(git_dir.resolve())).replace("\\", "/")
    except ValueError:
        return raw
    if nested in (".", ""):
        return raw
    prefix = nested.rstrip("/") + "/"
    return [p[len(prefix) :] for p in raw if p.startswith(prefix)]


def is_change_set_test(kind: str, rel: str) -> bool:
    if kind == "pest":
        return is_backend_test(rel)
    if kind in ("e2e", "e2e_tv_front", "e2e_tv_meet"):
        return is_suite_test(rel) or is_front_test(rel)
    return is_front_test(rel)


def test_file_root(repo: Path, kind: str, prefixes: tuple[str, ...]) -> Path:
    if kind == "e2e" and prefixes:
        if (repo / "playwright.config.ts").is_file() or (repo / "unit").is_dir():
            return repo
        for pref in prefixes:
            cand = repo / pref.rstrip("/")
            if cand.is_dir():
                return cand
        return repo / prefixes[0].rstrip("/")
    return repo


def is_backend_test(rel: str) -> bool:
    return rel.startswith("tests/") and rel.endswith("Test.php")


FRONT_TEST_SUFFIXES = (
    ".test.ts",
    ".test.tsx",
    ".test.js",
    ".test.jsx",
    ".test.mjs",
    ".spec.ts",
    ".spec.tsx",
    ".spec.js",
    ".spec.jsx",
    ".cy.ts",
    ".cy.tsx",
    ".cy.js",
)


def is_front_test(rel: str) -> bool:
    lower = rel.lower()
    if "/node_modules/" in f"/{lower}/" or lower.startswith("node_modules/"):
        return False
    name = Path(rel).name
    if name.endswith(FRONT_TEST_SUFFIXES):
        return True
    return "/cypress/" in f"/{rel}" and (
        name.endswith(".ts") or name.endswith(".tsx") or name.endswith(".js")
    )


def suite_rel(path: str, prefixes: tuple[str, ...]) -> str | None:
    for prefix in prefixes:
        if path.startswith(prefix):
            return path[len(prefix) :]
    return None


def is_suite_test(rel: str) -> bool:
    name = Path(rel).name
    unit = rel.startswith("unit/") and name.endswith(FRONT_TEST_SUFFIXES)
    e2e = rel.startswith("tests/") and (
        name.endswith(".spec.ts")
        or name.endswith(".spec.tsx")
        or name.endswith(".spec.js")
    )
    return unit or e2e


def test_kind(repo: str, rel: str) -> str:
    if is_backend_test(rel):
        return "pest"
    if (
        repo.endswith("e2e")
        or repo in ("olie-front-tests", "televisao-front-e2e", "televisao-meet-front-e2e")
        or rel.endswith(".spec.ts")
    ):
        if rel.startswith("unit/"):
            return "vitest"
        if rel.endswith(".spec.ts"):
            return "playwright"
    if "/cypress/" in f"/{rel}" or rel.endswith(".cy.ts") or rel.endswith(".cy.js"):
        return "cypress"
    return "unit"


def cardless_requirements(project: str) -> dict[str, Any]:
    excerpt = (
        f"{project} has no Card Spec. Judge the change-set against "
        "{{ feature }} from the user/chat (implement.md / correct.md)."
    )
    return {
        "project_md": None,
        "project_excerpt": excerpt,
        "project_truncated": False,
        "notebook_index": None,
        "notebook_titles": [],
    }


def read_requirements(spec_dir: Path) -> dict[str, Any]:
    project = spec_dir / "project.md"
    notebook_index = spec_dir / "notebook" / "index.md"
    project_text = ""
    if project.is_file():
        project_text = project.read_text(encoding="utf-8", errors="replace")
    # Cap very large dumps so the artifact stays agent-readable
    max_chars = 60_000
    truncated = len(project_text) > max_chars
    if truncated:
        project_text = project_text[:max_chars] + "\n\n… [truncated]\n"

    notebook_titles: list[str] = []
    if notebook_index.is_file():
        for ln in notebook_index.read_text(encoding="utf-8", errors="replace").splitlines():
            s = ln.strip()
            if s.startswith("- ") or s.startswith("* ") or s.startswith("#"):
                notebook_titles.append(s.lstrip("#*- ").strip())
            if len(notebook_titles) >= 80:
                break

    return {
        "project_md": str(project) if project.is_file() else None,
        "project_excerpt": project_text,
        "project_truncated": truncated,
        "notebook_index": str(notebook_index) if notebook_index.is_file() else None,
        "notebook_titles": notebook_titles,
    }


def write_md(path: Path, data: dict[str, Any]) -> None:
    lines = [
        f"# Gap seed — {data.get('code')}",
        "",
        f"- status: `{data.get('status')}`",
        f"- measured_at: {data.get('measured_at')}",
        f"- tip: `{data.get('tip')}`",
        f"- api_main: `{data.get('api_main')}`",
        f"- worktree: `{data.get('worktree')}`",
        f"- spec_dir: `{data.get('spec_dir')}`",
        "",
        f"**agent_action:** {data.get('agent_action')}",
        "",
        "## Repos (change-set)",
        "",
    ]
    repos = data.get("repos") or []
    if not repos:
        lines.append("_none_")
    else:
        for repo in repos:
            changed = repo.get("changed") or []
            flag = "changed" if repo.get("changed_count") else "clean"
            lines.append(
                f"- `{repo.get('name')}` ({repo.get('kind')}, {flag}, "
                f"{repo.get('changed_count', 0)} path(s))"
            )
            for p in changed[:40]:
                lines.append(f"  - `{p}`")
            extra = len(changed) - 40
            if extra > 0:
                lines.append(f"  - … {extra} more")
    lines.extend(["", "## App files (api-main change-set)", ""])
    apps = data.get("app_files") or []
    if not apps:
        lines.append("_none_")
    else:
        for p in apps:
            lines.append(f"- `{p}`")
    lines.extend(["", "## Tests (change-set, every repo)", ""])
    tests = data.get("tests") or []
    if not tests:
        lines.append("_none_")
    else:
        for t in tests:
            repo = t.get("repo") or "?"
            kind = t.get("kind") or "test"
            lines.append(f"### `{repo}` / `{t['path']}` ({kind})")
            titles = t.get("titles") or []
            if not titles:
                lines.append("- _(no it/test/describe titles found)_")
            else:
                for tit in titles:
                    lines.append(f"- **{tit['kind']}:** {tit['title']}")
            lines.append("")
    req = data.get("requirements") or {}
    lines.extend(["## Notebook titles", ""])
    ntitles = req.get("notebook_titles") or []
    if not ntitles:
        lines.append("_none / no notebook index_")
    else:
        for t in ntitles:
            lines.append(f"- {t}")
    lines.extend(
        [
            "",
            "## project.md excerpt",
            "",
            "```markdown",
            (req.get("project_excerpt") or "_missing project.md_").rstrip(),
            "```",
            "",
        ]
    )
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def collect_repos(
    *,
    project: str,
    code: str,
    api_main: Path,
    worktree: Path,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str], bool]:
    cov = _load_coverage()
    repos_out: list[dict[str, Any]] = []
    tests: list[dict[str, Any]] = []
    app_files: list[str] = []
    any_changed = False
    table = PROJECT_REPOS.get(project) or PROJECT_REPOS["olie"]

    for name, base, kind in table:
        repo = resolve_repo_dir(project, worktree, api_main, name, kind)
        prefixes = suite_prefixes(project, name, kind)
        suite_clone = kind == "e2e" and has_git(repo) and (
            (repo / "playwright.config.ts").is_file() or (repo / "unit").is_dir()
        )
        changed = repo_changed_paths(
            repo, base, prefixes, meta_suite=(kind == "e2e" and not suite_clone)
        )
        pest_tests: list[str] = []
        if kind == "pest" and repo.is_dir():
            all_paths, _hunks = cov.change_set_paths(repo, code)
            app_here = [
                p for p in all_paths if p.startswith("app/") and p.endswith(".php")
            ]
            pest_tests = [
                p
                for p in all_paths
                if p.startswith("tests/") and p.endswith("Test.php")
            ]
            if name == API_REPO.get(project, "api-main"):
                app_files = app_here
            # Merged-tip fallback can list Pest files the three-dot miss.
            changed = sorted(set(changed) | set(all_paths) | set(pest_tests))

        file_root = test_file_root(repo, kind, prefixes)
        test_rels = [p for p in changed if is_change_set_test(kind, p)]
        if kind == "pest":
            test_rels = sorted(set(test_rels) | set(pest_tests))

        if changed:
            any_changed = True

        repos_out.append(
            {
                "name": name,
                "kind": kind,
                "root": str(file_root if kind == "e2e" else repo),
                "changed_count": len(changed),
                "changed": changed,
            }
        )

        for rel in test_rels:
            path = file_root / rel
            tests.append(
                {
                    "repo": name,
                    "path": rel,
                    "kind": test_kind(name, rel),
                    "root": str(file_root),
                    "titles": extract_titles(path) if path.is_file() else [],
                }
            )

    return repos_out, tests, app_files, any_changed


def build(
    *,
    project: str,
    code: str,
    api_main: Path,
    spec_dir: Path,
    out_dir: Path,
    worktree: Path | None = None,
) -> dict[str, Any]:
    wt = infer_worktree(api_main, worktree)
    tip = git_out(api_main, "rev-parse", "HEAD") or None
    measured_at = datetime.now().isoformat(timespec="seconds")

    spec_missing = not (spec_dir / "README.md").is_file() and not (
        spec_dir / "project.md"
    ).is_file()
    if spec_missing and project not in CARDLESS_PROJECTS:
        data: dict[str, Any] = {
            "version": ARTIFACT_VERSION,
            "project": project,
            "code": code,
            "measured_at": measured_at,
            "api_main": str(api_main),
            "worktree": str(wt),
            "tip": tip,
            "status": "error",
            "spec_dir": str(spec_dir),
            "requirements": {},
            "tests": [],
            "app_files": [],
            "repos": [],
            "agent_action": (
                f"Card Spec missing under {spec_dir}. "
                "User: manager → Card Spec for this code, then re-run Gap."
            ),
            "error": "card_spec_missing",
        }
        out_dir.mkdir(parents=True, exist_ok=True)
        (out_dir / "latest.json").write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        write_md(out_dir / "latest.md", data)
        return data

    repos, tests, app_files, any_changed = collect_repos(
        project=project,
        code=code,
        api_main=api_main,
        worktree=wt,
    )
    requirements = (
        cardless_requirements(project)
        if project in CARDLESS_PROJECTS
        else read_requirements(spec_dir)
    )

    if not any_changed:
        data = {
            "version": ARTIFACT_VERSION,
            "project": project,
            "code": code,
            "measured_at": measured_at,
            "api_main": str(api_main),
            "worktree": str(wt),
            "tip": tip,
            "status": "empty",
            "spec_dir": str(spec_dir),
            "requirements": requirements,
            "tests": [],
            "app_files": [],
            "repos": repos,
            "agent_action": (
                "No product or test repo in the change-set. Skip gap analysis "
                "(confirm Open checkouts + dirty/untracked files)."
            ),
        }
    else:
        data = {
            "version": ARTIFACT_VERSION,
            "project": project,
            "code": code,
            "measured_at": measured_at,
            "api_main": str(api_main),
            "worktree": str(wt),
            "tip": tip,
            "status": "ready",
            "spec_dir": str(spec_dir),
            "requirements": requirements,
            "tests": tests,
            "app_files": app_files,
            "repos": repos,
            "agent_action": (
                "Compare requirements (project.md excerpt + notebook titles + "
                "spec_dir files) with tests[] from every changed repo "
                "(Pest, Vitest, Playwright, Cypress, other suite files). "
                "Report exactly one exit: **No tests to add** or "
                "**Tests to add** (title + description + repo/layer each). "
                "Missing front tests are gaps even when Pest is complete. "
                "Do not MCP-rebuild the card. Do not implement unless user sends `add`."
            ),
        }

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "latest.json").write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    write_md(out_dir / "latest.md", data)

    # Human copy next to Card Spec when possible
    if spec_dir.is_dir() and data.get("status") != "error":
        seed_md = spec_dir / "gap-seed.md"
        write_md(seed_md, data)
        data["gap_seed_md"] = str(seed_md)
        (out_dir / "latest.json").write_text(
            json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    return data


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Build gap seed artifact")
    p.add_argument("--project", required=True)
    p.add_argument("--code", required=True)
    p.add_argument("--api-main", required=True, type=Path)
    p.add_argument("--worktree", type=Path, default=None)
    p.add_argument("--spec-dir", required=True, type=Path)
    p.add_argument("--out-dir", required=True, type=Path)
    args = p.parse_args(argv)

    if not args.api_main.is_dir():
        print(f"api-main ausente: {args.api_main}", file=sys.stderr)
        return 1

    data = build(
        project=args.project,
        code=args.code,
        api_main=args.api_main,
        spec_dir=args.spec_dir,
        out_dir=args.out_dir,
        worktree=args.worktree,
    )
    print(json.dumps({"status": data["status"], "out": str(args.out_dir / "latest.json")}))
    if data["status"] == "error":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
