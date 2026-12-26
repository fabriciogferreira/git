"""Decisões do Typecheck, sem Docker.

O script roda o checador e grava o artefato. O prompt só corrige finding
com in_changeset. Erro fora do change-set não derruba o gate.
"""

from __future__ import annotations

import json
import re

TS_EXT = (".ts", ".tsx", ".vue", ".mts")

_TSC_PAREN = re.compile(
    r"^(?P<file>.+?)\((?P<line>\d+),\d+\): error (?P<code>TS\d+): (?P<msg>.*)$"
)
_TSC_DASH = re.compile(
    r"^(?P<file>.+?):(?P<line>\d+):\d+ - error (?P<code>TS\d+): (?P<msg>.*)$"
)


def is_ts(path: str) -> bool:
    return path.endswith(TS_EXT)


def app_php(paths: list[str]) -> list[str]:
    found: list[str] = []
    for path in paths:
        if path.startswith("app/") and path.endswith(".php") and "/views/" not in path:
            found.append(path)
    return found


def front_packages(paths: list[str]) -> list[str]:
    typed = [path for path in paths if is_ts(path)]
    packages: list[str] = []
    if any(path.startswith(("packages/management/", "packages/ui/")) for path in typed):
        packages.append("management")
    if any(path.startswith("packages/cockpit/") for path in typed):
        packages.append("cockpit")
    return packages


def php_paths(paths: list[str]) -> list[str]:
    return [path for path in paths if path.endswith(".php")]


def repo_targets(name: str, paths: list[str]) -> list[str]:
    """O que checar neste repo. Lista vazia = pular."""
    if name == "api-main":
        return app_php(paths)
    if name == "televisao-api":
        return app_php(paths) or [p for p in paths if p.endswith(".php") and "tests/" not in p][:50]
    if name == "opbed-backend":
        return php_paths(paths)
    if name == "LocavApi":
        # Sem PHPStan no produto hoje — typecheck empty.
        return []
    if name == "olie-fronts":
        return front_packages(paths)
    if name in ("backoffice", "landing", "websocket") and any(is_ts(path) for path in paths):
        return ["typecheck"]
    if name in ("locav-front", "televisao-front", "televisao-meet-front", "televisao-meet-core"):
        return ["typecheck"] if any(is_ts(path) for path in paths) else []
    if name == "opbed-frontend":
        return ["typecheck"] if any(is_ts(path) or path.endswith(".tsx") for path in paths) else []
    return []


def relativize(path: str, prefixes: tuple[str, ...]) -> str:
    normal = path.replace("\\", "/")
    for prefix in prefixes:
        root = prefix.replace("\\", "/").rstrip("/") + "/"
        if normal.startswith(root):
            return normal[len(root):]
    return normal.lstrip("./")


def in_changeset(path: str, changed: list[str]) -> bool:
    if not path:
        return True
    normal = path.replace("\\", "/").lstrip("./")
    for item in changed:
        other = item.replace("\\", "/").lstrip("./")
        if normal == other or other.endswith("/" + normal) or normal.endswith("/" + other):
            return True
    return False


def annotate(findings: list[dict], changed: list[str], prefixes: tuple[str, ...] = ()) -> list[dict]:
    marked: list[dict] = []
    for finding in findings:
        file_name = relativize(str(finding.get("file") or ""), prefixes)
        marked.append({
            "file": file_name,
            "line": finding.get("line"),
            "code": finding.get("code") or "",
            "message": finding.get("message") or "",
            "in_changeset": in_changeset(file_name, changed),
        })
    return marked


def phpstan_findings(payload: dict) -> list[dict]:
    found: list[dict] = []
    for path, body in (payload.get("files") or {}).items():
        for message in body.get("messages") or []:
            found.append({
                "file": path,
                "line": message.get("line"),
                "code": message.get("identifier") or "",
                "message": message.get("message") or "",
            })
    for error in payload.get("errors") or []:
        if isinstance(error, str) and error.strip():
            found.append({"file": "", "line": None, "code": "", "message": error.strip()})
    return found


def extract_json_object(text: str) -> dict | None:
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        payload = json.loads(text[start:end + 1])
    except json.JSONDecodeError:
        return None
    return payload if isinstance(payload, dict) else None


def tsc_findings(text: str) -> list[dict]:
    found: list[dict] = []
    for raw in text.splitlines():
        line = raw.strip()
        match = _TSC_PAREN.match(line) or _TSC_DASH.match(line)
        if match is None:
            continue
        found.append({
            "file": match.group("file"),
            "line": int(match.group("line")),
            "code": match.group("code"),
            "message": match.group("msg").strip(),
        })
    return found


def checker_env_failure(exit_code: int, findings: list[dict]) -> bool:
    """tsc exits 2 when it reports diagnostics. Install failure also exits 2, with no TS lines."""
    if exit_code in (125, 126, 127):
        return True
    return exit_code == 2 and not findings


def judge(exit_code: int | None, findings: list[dict], parsed: bool, env_error: str | None) -> tuple[str, str]:
    if env_error:
        return "error", env_error
    in_set = [item for item in findings if item.get("in_changeset")]
    if in_set:
        return "fail", ""
    if exit_code not in (0, None) and not parsed:
        return "fail", "saída sem diagnóstico; veja o log"
    outside = len(findings) - len(in_set)
    if outside:
        return "pass", f"{outside} erro(s) fora do change-set"
    return "pass", ""


def aggregate(repos: list[dict]) -> tuple[str, str | None]:
    failing = [repo["name"] for repo in repos if repo["status"] == "fail"]
    errored = [repo for repo in repos if repo["status"] == "error"]
    ran = [repo for repo in repos if repo["status"] == "pass"]
    if failing:
        return "needs_work", (
            "Fix in_changeset findings in: " + ", ".join(failing) + ". "
            "Do not run PHPStan, vue-tsc, or tsc. User re-runs Typecheck."
        )
    if errored:
        why = "; ".join(f"{repo['name']}: {repo.get('reason') or 'error'}" for repo in errored)
        return "error", f"Environment problem, not a type fix: {why}."
    return ("pass" if ran else "empty"), None
