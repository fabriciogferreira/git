#!/usr/bin/env python3
"""Typecheck do card (host-card): grava o diagnóstico para o prompt corrigir.

Problema: PHPStan / vue-tsc / tsc rodavam dentro do prompt e gastavam token.
Aqui o manager roda o checador dos repos alterados e grava latest.json.
O agente só lê (contrato em lib/typecheck/ARTIFACT.md).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lib"))

from format.plan import workdir_for  # noqa: E402
from tests.run import (  # noqa: E402
    CACHE_ROOT,
    PNPM_PRELUDE,
    _docker_node,
    ensure_node_modules_writable,
    _has_git,
    _node_script,
    align_shared_branches,
    changed_paths,
    resolve_repo_dir,
    run_logged,
    tail,
    tip_and_dirty,
)
from typecheck.plan import (  # noqa: E402
    aggregate,
    annotate,
    checker_env_failure,
    extract_json_object,
    judge,
    phpstan_findings,
    repo_targets,
    tsc_findings,
)

VERSION = 1

# (repo, branch base, kind). Igual ao Tests, sem e2e.
OLIE_REPOS: list[tuple[str, str, str]] = [
    ("api-main", "develop", "phpstan"),
    ("olie-fronts", "develop", "yarn"),
    ("backoffice", "master", "pnpm"),
    ("landing", "develop", "pnpm"),
    ("websocket", "develop", "npm"),
]

LOCAV_REPOS: list[tuple[str, str, str]] = [
    ("LocavApi", "preview", "phpstan"),
    ("locav-front", "preview", "bun_tsc"),
]

TELEVISAO_REPOS: list[tuple[str, str, str]] = [
    ("televisao-api", "preview", "phpstan"),
    ("televisao-front", "preview", "bun_tsc"),
    ("televisao-meet-front", "preview", "bun_typecheck"),
    ("televisao-meet-core", "preview", "bun_tsc"),
]

OPBED_REPOS: list[tuple[str, str, str]] = [
    ("opbed-backend", "main", "phpstan"),
    ("opbed-frontend", "main", "bun_tsc"),
]

PROJECT_REPOS: dict[str, list[tuple[str, str, str]]] = {
    "olie": OLIE_REPOS,
    "locav": LOCAV_REPOS,
    "televisao": TELEVISAO_REPOS,
    "opbed": OPBED_REPOS,
}

# Host-card PHP container service name per project.
PHP_CONTAINER_SERVICE = {
    "olie": "app",
    "locav": "app",
    "televisao": "backend",
    "opbed": "backend",
}

PHPSTAN_CONFIG = {
    "api-main": "phpstan.app.dist",
    "televisao-api": "phpstan.neon",
    "LocavApi": "phpstan.neon",
    "opbed-backend": "phpstan.neon",
}

YARN_CMD = {
    "management": "yarn workspace @olie/management ts-check",
    "cockpit": "yarn workspace @olie/cockpit ts-check",
}


def log(msg: str) -> None:
    print(msg, flush=True)


def node_argv(kind: str, repo_dir: Path, commands: list[tuple[str, str]]) -> list[str]:
    caches = {str(CACHE_ROOT / kind): f"/cache/{kind}"}
    if kind == "pnpm":
        install = "pnpm install --frozen-lockfile --store-dir /cache/pnpm"
        script = _node_script(PNPM_PRELUDE, install, commands)
        return _docker_node("node:22-alpine", repo_dir, script, caches)
    if kind == "yarn":
        install = "yarn install --frozen-lockfile --cache-folder /cache/yarn"
        script = _node_script("", install, commands)
        return _docker_node("node:22", repo_dir, script, caches)
    install = "npm ci --cache /cache/npm --no-audit --no-fund"
    script = _node_script("", install, commands)
    return _docker_node("node:20", repo_dir, script, caches)


def container_workdir(container: str, repo: Path) -> str | None:
    inspected = subprocess.run(
        ["docker", "inspect", container, "--format", "{{json .Mounts}}"],
        text=True,
        capture_output=True,
    )
    if inspected.returncode != 0:
        return None
    try:
        mounts = json.loads(inspected.stdout or "[]")
    except json.JSONDecodeError:
        return None
    return workdir_for(mounts, str(repo))


def container_running(container: str) -> bool:
    state = subprocess.run(
        ["docker", "inspect", container, "--format", "{{.State.Running}}"],
        text=True,
        capture_output=True,
    )
    return state.returncode == 0 and state.stdout.strip() == "true"


def container_has_file(container: str, path: str) -> bool:
    """Presence check inside the running container (host worktree vendor is a stub)."""
    probe = subprocess.run(
        ["docker", "exec", container, "test", "-f", path],
        capture_output=True,
    )
    return probe.returncode == 0


def read_log(path: Path) -> str:
    if not path.is_file():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def apply_judge(res: dict[str, Any], exit_code: int, findings: list[dict], parsed: bool, prefixes: tuple[str, ...], changed: list[str]) -> None:
    marked = annotate(findings, changed, prefixes)
    res["findings"] = marked
    res["exit_code"] = exit_code
    status, reason = judge(exit_code, marked, parsed, None)
    res["status"] = status
    if reason:
        res["reason"] = reason


def run_phpstan_locav_sandbox(
    repo: Path,
    files: list[str],
    log_path: Path,
    res: dict[str, Any],
    changed: list[str],
    config: str,
) -> None:
    phpstan = repo / "vendor" / "bin" / "phpstan"
    if not phpstan.is_file():
        res.update(status="skipped", reason="vendor/bin/phpstan ausente no clone do card")
        return
    cfg = config if (repo / config).is_file() else "phpstan.neon"
    if not (repo / cfg).is_file():
        res.update(status="skipped", reason="sem phpstan.neon no repo")
        return
    workdir = "/work/LocavApi"
    argv = [
        "docker", "run", "--rm",
        "-v", f"{repo}:{workdir}",
        "-w", workdir,
        "locav/api-sandbox:latest",
        "vendor/bin/phpstan", "analyse",
        f"--configuration={cfg}",
        "--error-format=json",
        "--no-progress",
        "--memory-limit=1G",
        *files,
    ]
    code = run_logged(argv, log_path)
    payload = extract_json_object(read_log(log_path))
    findings = phpstan_findings(payload) if payload else []
    parsed = payload is not None and (code == 0 or bool(findings))
    apply_judge(res, code, findings, parsed, (workdir, str(repo)), changed)
    res["tool"] = "phpstan"
    cache = repo / "storage" / "phpstan"
    if cache.is_dir():
        shutil.rmtree(cache, ignore_errors=True)


def run_phpstan(
    repo: Path,
    files: list[str],
    container: str,
    log_path: Path,
    res: dict[str, Any],
    changed: list[str],
    config: str = "phpstan.app.dist",
) -> None:
    # Prefer known workdirs when inspect fails (televisao /srv, locav Sail).
    workdir = container_workdir(container, repo) if container_running(container) else None
    # Locav host-card has no hc-<id>-app. locav-backend mounts the login clone,
    # which is a different tree from the card worktree.
    if not workdir and "LocavApi" in str(repo):
        run_phpstan_locav_sandbox(repo, files, log_path, res, changed, config)
        return
    if not container_running(container):
        res.update(status="error", reason=f"container parado: {container}")
        return
    if not workdir:
        for candidate in ("/srv", "/var/www/html", "/app"):
            probe = subprocess.run(
                ["docker", "exec", container, "test", "-f", f"{candidate}/artisan"],
                capture_output=True,
            )
            if probe.returncode == 0:
                workdir = candidate
                break
    if not workdir:
        res.update(status="error", reason=f"{container} não monta o API repo")
        return
    cfg = config
    if not (repo / cfg).is_file():
        for alt in ("phpstan.neon", "phpstan.neon.dist", "phpstan.app.dist"):
            if (repo / alt).is_file():
                cfg = alt
                break
        else:
            res.update(status="skipped", reason="sem phpstan.neon no repo")
            return
    # Host-card (and sandboxes) bind SB_API_VENDOR → <workdir>/vendor; the
    # git worktree only has a README stub. Probe the container, not repo/vendor.
    phpstan_bin = f"{workdir.rstrip('/')}/vendor/bin/phpstan"
    if not container_has_file(container, phpstan_bin):
        res.update(status="skipped", reason="vendor/bin/phpstan ausente")
        return
    argv = [
        "docker", "exec", "-w", workdir, container,
        "vendor/bin/phpstan", "analyse",
        f"--configuration={cfg}",
        "--error-format=json",
        "--no-progress",
        "--memory-limit=1G",
        *files,
    ]
    code = run_logged(argv, log_path)
    payload = extract_json_object(read_log(log_path))
    findings = phpstan_findings(payload) if payload else []
    parsed = payload is not None and (code == 0 or bool(findings))
    apply_judge(res, code, findings, parsed, (workdir, str(repo)), changed)
    res["tool"] = "phpstan"
    cache = repo / "storage" / "phpstan"
    if cache.is_dir():
        shutil.rmtree(cache, ignore_errors=True)


def run_opbed_type_coverage(container: str, log_path: Path, res: dict[str, Any]) -> None:
    """Type Coverage --min=100 depois do PHPStan no opbed-backend."""
    argv = [
        "docker", "exec", "-w", "/srv", container,
        "./vendor/bin/pest", "--type-coverage", "--min=100", "--compact",
    ]
    extra = log_path.with_name(log_path.stem + "-type-coverage.log")
    code = run_logged(argv, extra)
    text = read_log(extra)
    if code == 0:
        res["tool"] = "phpstan+type-coverage"
        return
    if code in (125, 126, 127) or not container_running(container):
        res.update(status="error", reason="ambiente: Type Coverage falhou (veja o log)", exit_code=code)
        return
    findings = list(res.get("findings") or [])
    findings.append({
        "file": "",
        "line": None,
        "code": "type-coverage",
        "message": (text.strip().splitlines() or ["Type Coverage abaixo de 100%"])[-1],
        "in_changeset": True,
    })
    res["findings"] = findings
    res["status"] = "fail"
    res["exit_code"] = code
    res["tool"] = "phpstan+type-coverage"
    res["reason"] = "Type Coverage abaixo de 100%"


def run_bun_typecheck(
    kind: str,
    repo: Path,
    log_path: Path,
    res: dict[str, Any],
    changed: list[str],
) -> None:
    """tsc / package typecheck via host bun or oven/bun."""
    if kind == "bun_typecheck":
        script = "bun run typecheck"
    else:
        script = "bunx tsc --noEmit"
    # Sem node_modules o binário do checker não existe e o gate sai 127.
    ensure_node_modules_writable(repo)
    script = f"bun install --frozen-lockfile || exit 2; {script}"
    bun = shutil.which("bun")
    if bun:
        argv = ["sh", "-c", f"cd {shlex.quote(str(repo))} && {script}"]
    else:
        argv = _docker_node("oven/bun:1", repo, f"cd /app && {script}", {str(CACHE_ROOT / "bun"): "/cache/bun"})
    # _docker_node returns docker argv; host path is sh -c
    if isinstance(argv, list) and argv and argv[0] == "docker":
        code = run_logged(argv, log_path)
    else:
        code = run_logged(argv, log_path)
    text = read_log(log_path)
    findings = tsc_findings(text)
    if checker_env_failure(code, findings):
        res.update(status="error", reason="ambiente: bun/docker falhou (veja o log)", exit_code=code)
        return
    apply_judge(res, code, findings, code == 0 or bool(findings), (), changed)
    res["tool"] = "tsc"


def run_tsc(kind: str, commands: list[tuple[str, str]], repo: Path, log_path: Path, res: dict[str, Any], changed: list[str]) -> None:
    if kind in ("yarn", "pnpm", "npm"):
        ensure_node_modules_writable(repo)
    argv = node_argv(kind, repo, commands)
    code = run_logged(argv, log_path)
    text = read_log(log_path)
    findings = tsc_findings(text)
    if checker_env_failure(code, findings):
        res.update(status="error", reason="ambiente: install/docker falhou (veja o log)", exit_code=code)
        return
    apply_judge(res, code, findings, code == 0 or bool(findings), (), changed)


def render_md(data: dict[str, Any]) -> str:
    lines = [
        f"# Typecheck — {data['code']}",
        "",
        f"- status: `{data['status']}`",
        f"- measured_at: {data['measured_at']}",
        f"- logs: `{data['log_dir']}`",
        "",
        "| Repo | Status | Tool | Findings no change-set |",
        "| --- | --- | --- | ---: |",
    ]
    for repo in data["repos"]:
        count = sum(1 for item in repo.get("findings") or [] if item.get("in_changeset"))
        note = f" — {repo['reason']}" if repo.get("reason") else ""
        lines.append(f"| {repo['name']} | `{repo['status']}`{note} | {repo.get('tool', '')} | {count} |")
    for repo in data["repos"]:
        shown = [item for item in repo.get("findings") or [] if item.get("in_changeset")]
        if not shown:
            continue
        lines += ["", f"## {repo['name']}", ""]
        for item in shown:
            where = item["file"] or "(geral)"
            if item.get("line"):
                where = f"{where}:{item['line']}"
            code = f" `{item['code']}`" if item.get("code") else ""
            lines.append(f"- {where}{code} — {item['message']}")
    if data.get("agent_action"):
        lines += ["", f"**agent_action:** {data['agent_action']}"]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", required=True)
    parser.add_argument("--code", required=True)
    parser.add_argument("--meta", required=True)
    parser.add_argument(
        "--data-dir",
        default=str(Path(os.environ.get("XDG_DATA_HOME", str(Path.home() / ".local" / "share"))) / "project-card-manager"),
    )
    args = parser.parse_args(argv)

    if args.project not in PROJECT_REPOS:
        log(f"typecheck: projeto sem runners: {args.project} (olie|locav|televisao|opbed)")
        return 1
    try:
        meta = json.loads(Path(args.meta).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        log(f"typecheck: meta.json ilegível: {exc}")
        return 1
    if shutil.which("git") is None:
        log("typecheck: git ausente")
        return 1
    align_shared_branches(args.project, args.code)

    card_id = str(meta.get("id") or "")
    wt = meta.get("api_worktree") or ""
    wt_root = Path(wt) if wt else Path(args.meta).parent / "worktree"
    service = PHP_CONTAINER_SERVICE.get(args.project, "app")
    container = f"hc-{card_id}-{service}-1"
    if args.project == "locav" and not container_running(container) and container_running("locav-backend"):
        container = "locav-backend"

    data_dir = Path(args.data_dir)
    safe = re.sub(r"[^a-z0-9._-]+", "_", args.code.lower())
    out_root = data_dir / "typecheck" / args.project / safe
    run_dir = out_root / datetime.now().strftime("%Y%m%d-%H%M%S")
    run_dir.mkdir(parents=True, exist_ok=True)

    repos: list[dict[str, Any]] = []
    for name, base, kind in PROJECT_REPOS[args.project]:
        # Same live-clone fallback as Tests (Televisão/Locav shared GIT_ROOT).
        repo_dir = resolve_repo_dir(args.project, wt_root, name, kind)
        res: dict[str, Any] = {
            "name": name,
            "tool": kind,
            "status": "skipped",
            "reason": "",
            "findings": [],
        }
        repos.append(res)
        if not _has_git(repo_dir):
            res["reason"] = "clone ausente no card"
            continue
        paths, err = changed_paths(repo_dir, base, base_required=True)
        if err:
            res.update(status="error", reason=err)
            continue
        res["tip"], res["dirty"] = tip_and_dirty(repo_dir)
        targets = repo_targets(name, paths)
        if not targets:
            res["reason"] = "nada para checar tipo neste repo"
            log(f"[{name}] skipped: {res['reason']}")
            continue

        log_path = run_dir / f"{name}.log"
        res["log"] = str(log_path)
        log(f"[{name}] checando tipo ({kind})...")
        started = time.time()
        if kind == "phpstan":
            cfg = PHPSTAN_CONFIG.get(name, "phpstan.neon")
            run_phpstan(repo_dir, targets, container, log_path, res, paths, config=cfg)
            if args.project == "opbed" and res.get("status") == "pass":
                run_opbed_type_coverage(container, log_path, res)
        elif kind == "yarn":
            commands = [(pkg, YARN_CMD[pkg]) for pkg in targets]
            res["tool"] = "vue-tsc"
            run_tsc("yarn", commands, repo_dir, log_path, res, paths)
        elif kind == "pnpm":
            res["tool"] = "vue-tsc"
            run_tsc("pnpm", [("typecheck", "pnpm typecheck")], repo_dir, log_path, res, paths)
        elif kind in ("bun_tsc", "bun_typecheck"):
            run_bun_typecheck(kind, repo_dir, log_path, res, paths)
        else:
            res["tool"] = "tsc"
            run_tsc("npm", [("typecheck", "npx tsc --noEmit")], repo_dir, log_path, res, paths)
        res["duration_s"] = round(time.time() - started, 1)
        if res["status"] in ("fail", "error"):
            res["tail"] = tail(log_path)
        suffix = f" — {res['reason']}" if res.get("reason") else ""
        log(f"[{name}] {res['status']} ({res['duration_s']}s){suffix}")

    status, action = aggregate(repos)
    data = {
        "version": VERSION,
        "project": args.project,
        "code": args.code,
        "measured_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "status": status,
        "repos": repos,
        "agent_action": action,
        "log_dir": str(run_dir),
    }
    md = render_md(data)
    for target in (out_root, run_dir):
        (target / "latest.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        (target / "latest.md").write_text(md, encoding="utf-8")
    log("")
    log(md)
    log(f"JSON: {out_root / 'latest.json'}")
    return 0 if status in ("pass", "empty") else 1


if __name__ == "__main__":
    raise SystemExit(main())
