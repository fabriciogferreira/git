"""Decisões do Scribe, sem Docker e sem git commit.

Problema: o agente regenerava Scribe e misturava o diff no commit de
comportamento (ou no Format, porque index.blade.php é .php). Finalize
Televisão gera e commita só a saída do Scribe, separado do Format.
"""

from __future__ import annotations

# Prefixed paths committed by `php artisan scribe:generate` (laravel theme).
SCRIBE_PREFIXES = (
    ".scribe/",
    "resources/views/scribe/",
    "public/vendor/scribe/",
    "storage/app/scribe/",
)


def _normalize(path: str) -> str:
    normal = path.replace("\\", "/")
    while normal.startswith("./"):
        normal = normal[2:]
    return normal


def is_scribe_path(path: str) -> bool:
    normal = _normalize(path)
    for prefix in SCRIBE_PREFIXES:
        root = prefix.rstrip("/")
        if normal == root or normal.startswith(prefix):
            return True
    return False


def should_generate(*, changed_php: list[str], dirty: set[str]) -> bool:
    """Gera quando a API PHP mudou no change-set ou já há saída Scribe suja."""
    if any(is_scribe_path(path) for path in dirty):
        return True
    if changed_php:
        return True
    return False


def paths_to_commit(dirty_after: set[str]) -> list[str]:
    return sorted(path for path in dirty_after if is_scribe_path(path))


def commit_message() -> str:
    return "docs: regenerate Scribe"


def non_scribe_paths(paths: set[str]) -> list[str]:
    return sorted(path for path in paths if not is_scribe_path(path))
