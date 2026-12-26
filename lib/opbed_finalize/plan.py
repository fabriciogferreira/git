"""Decisões do Finalize Opbed, sem git commit.

Opbed não tem cards. O script commita e faz push em `main` depois dos gates.
"""

from __future__ import annotations

from typing import Any

GATE_OK = frozenset({"pass", "empty", "skipped"})
SECRET_NAMES = frozenset({".env", ".env.testing", ".env.local", ".env.production"})


def artifact_status(payload: dict[str, Any] | None) -> str:
    if not payload:
        return "missing"
    return str(payload.get("status") or "missing")


def gate_ok(status: str) -> bool:
    return status in GATE_OK


def needs_coverage(backend_paths: list[str]) -> bool:
    return any(
        path.startswith("app/") and path.endswith(".php")
        for path in backend_paths
    )


def needs_mutation(backend_paths: list[str]) -> bool:
    return bool(backend_paths)


def skip_mutation(ledger_text: str) -> bool:
    lowered = ledger_text.lower()
    return "skip mutation" in lowered or "status: skipped" in lowered


def skip_tests(ledger_text: str, tests_measured_at: str | None) -> bool:
    """Skip Tests só com ledger explícito amarrado ao measured_at atual."""
    lowered = ledger_text.lower()
    if "skip tests" not in lowered:
        return False
    stamp = (tests_measured_at or "").strip()
    if not stamp:
        return False
    return stamp in ledger_text


def is_secret_path(path: str) -> bool:
    name = path.replace("\\", "/").rsplit("/", 1)[-1]
    if name in SECRET_NAMES:
        return True
    return name.startswith(".env.") and name not in {".env.example"}


def dirty_commit_paths(porcelain: str) -> list[str]:
    paths: list[str] = []
    for raw in porcelain.splitlines():
        if len(raw) < 4:
            continue
        path = raw[3:]
        if " -> " in path:
            path = path.split(" -> ", 1)[1]
        path = path.strip()
        if path and not is_secret_path(path):
            paths.append(path)
    return paths


def commit_message(payload: dict[str, Any] | None, repo: str) -> str | None:
    if not payload:
        return None
    repos = payload.get("repos") or {}
    value = repos.get(repo)
    if isinstance(value, str) and value.strip():
        return value.strip()
    if isinstance(value, dict):
        message = str(value.get("message") or "").strip()
        return message or None
    return None


def blockers(
    *,
    tests: str,
    typecheck: str,
    coverage: str,
    mutation: str,
    require_coverage: bool,
    require_mutation: bool,
    dirty_repos: list[str],
    messages: dict[str, str | None],
    branches: dict[str, str],
) -> list[str]:
    found: list[str] = []
    if not gate_ok(tests):
        found.append(f"Tests `{tests}` — rode Tests até pass/empty (ou skip tests)")
    if not gate_ok(typecheck):
        found.append(f"Typecheck `{typecheck}` — rode Typecheck até pass/empty")
    if require_coverage and not gate_ok(coverage):
        found.append(f"Coverage `{coverage}` — rode Coverage até pass/empty")
    if require_mutation and not gate_ok(mutation):
        found.append(f"Mutation `{mutation}` — rode Mutation até pass/empty (ou skip mutation)")
    for repo in dirty_repos:
        branch = branches.get(repo) or ""
        if branch and branch != "main":
            found.append(f"{repo} está em `{branch}` — Opbed Finalize só commita `main`")
        if not messages.get(repo):
            found.append(f"{repo} sujo sem mensagem em opbed/finalize-commits.json")
    return found
