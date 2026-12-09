"""Decisões do Format, sem Docker e sem git commit.

O prompt não formata. O script formata o PHP tocado e commita só o arquivo
que estava limpo — o que já estava sujo continua no working tree.
"""

from __future__ import annotations

import os

from scribe.plan import is_scribe_path

_BLOCKED = ("vendor/", "storage/", "node_modules/", "bootstrap/cache/")


def base_branch(project: str) -> str:
    if project == "olie":
        return "develop"
    return "preview"


def resolve_repo(project: str, api_worktree: str) -> str | None:
    rels = {
        "olie": ("api-main", ""),
        "locav": ("LocavApi", ""),
        "televisao": ("televisao-api", ""),
    }.get(project)
    if rels is None or not api_worktree:
        return None
    for rel in rels:
        path = api_worktree if rel == "" else os.path.join(api_worktree, rel)
        git_path = os.path.join(path, ".git")
        if os.path.isdir(git_path) or os.path.isfile(git_path):
            return os.path.abspath(path)
    return None


def is_php(path: str) -> bool:
    normal = path.replace("\\", "/")
    while normal.startswith("./"):
        normal = normal[2:]
    if not normal.endswith(".php"):
        return False
    # Scribe blade/output is a dedicated Finalize commit (Televisão), not style.
    if is_scribe_path(normal):
        return False
    return not normal.startswith(_BLOCKED)


def parse_porcelain(text: str) -> set[str]:
    found: set[str] = set()
    for raw in text.splitlines():
        if len(raw) < 4:
            continue
        path = raw[3:]
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        if len(path) >= 2 and path[0] == '"' and path[-1] == '"':
            path = path[1:-1].replace('\\"', '"')
        found.add(path)
    return found


def php_targets(changed: list[str], dirty: set[str]) -> list[str]:
    seen: list[str] = []
    for path in list(changed) + sorted(dirty):
        if is_php(path) and path not in seen:
            seen.append(path)
    return seen


def paths_to_commit(before: set[str], after: set[str]) -> list[str]:
    return sorted(path for path in (after - before) if is_php(path))


def workdir_for(mounts: list[dict], repo: str) -> str | None:
    repo_real = os.path.realpath(repo)
    best_len = -1
    best: str | None = None
    for mount in mounts:
        source = mount.get("Source") or ""
        dest = (mount.get("Destination") or "").rstrip("/")
        if not source or not dest:
            continue
        source_real = os.path.realpath(source)
        if repo_real != source_real and not repo_real.startswith(source_real + os.sep):
            continue
        rel = os.path.relpath(repo_real, source_real)
        if rel == ".":
            candidate = dest
        else:
            candidate = dest + "/" + rel.replace(os.sep, "/")
        if len(source_real) > best_len:
            best_len = len(source_real)
            best = candidate
    return best


def formatter_for(repo: str) -> str:
    for name in (".php-cs-fixer.php", ".php-cs-fixer.dist.php"):
        if os.path.isfile(os.path.join(repo, name)):
            return "php-cs-fixer"
    return "pint"


def fixer_config(repo: str) -> str:
    for name in (".php-cs-fixer.php", ".php-cs-fixer.dist.php"):
        if os.path.isfile(os.path.join(repo, name)):
            return name
    return ""


def commit_message(tool: str) -> str:
    if tool == "php-cs-fixer":
        return "style: format PHP with PHP CS Fixer"
    if tool == "pint":
        return "style: format PHP with Pint"
    raise ValueError(tool)
