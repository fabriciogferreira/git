#!/usr/bin/env python3
"""Vitest privado Televisão: Docker `node:22` + npm.

As suítes `televisao-*-e2e` usam `package-lock.json`. O manager Tests sobe este
container; o agente deve usar `bin/workvm-host-card-front-unit`, nunca
`yarn`/`npm`/`vitest` no host.
"""

from __future__ import annotations

import argparse
import os
import shlex
import subprocess
import sys
from pathlib import Path

CACHE_ROOT = Path(os.environ.get("WORKVM_TESTS_CACHE", str(Path.home() / ".cache" / "workvm-tests")))
IMAGE = "node:22"

SUITES = {
    "front": {
        "folder": "televisao-front-e2e",
        "front_folder": "televisao-front",
        "env": "TELEVISAO_FRONT_ROOT",
        "marker": "package.json",
    },
    "meet": {
        "folder": "televisao-meet-front-e2e",
        "front_folder": "televisao-meet-front",
        "env": "TELEVISAO_MEET_FRONT_ROOT",
        "marker": "src",
    },
}


def git_root() -> Path:
    return Path(os.environ.get("GIT_ROOT") or str(Path.home() / "git")).expanduser()


def resolve_suite_dir(wt_root: Path, suite: str) -> Path:
    folder = SUITES[suite]["folder"]
    for cand in (
        wt_root / "git" / "televisao" / folder,
        wt_root / folder,
        git_root() / "televisao" / folder,
    ):
        if (cand / "package.json").is_file() and (cand / "unit").is_dir():
            return cand
    return wt_root / "git" / "televisao" / folder


def resolve_fronts_dir(wt_root: Path, suite: str) -> Path:
    folder = SUITES[suite]["front_folder"]
    marker = SUITES[suite]["marker"]
    for cand in (
        wt_root / folder,
        git_root() / "televisao" / folder,
    ):
        if (cand / marker).exists():
            return cand
    return git_root() / "televisao" / folder


def npm_unit_command(extra: list[str] | None = None) -> str:
    cmd = "npm run test:unit"
    args = [a for a in (extra or []) if a]
    if args:
        cmd += " -- " + " ".join(shlex.quote(a) for a in args)
    return cmd


def build_tv_front_unit_cmd(
    suite_dir: Path,
    fronts: Path,
    suite: str,
    extra: list[str] | None = None,
    *,
    cache_root: Path | None = None,
) -> list[str]:
    cache = (cache_root or CACHE_ROOT) / "npm"
    install = (
        "if [ -f package-lock.json ]; then "
        "npm ci --cache /cache/npm --no-audit --no-fund; "
        "else npm install --cache /cache/npm --no-audit --no-fund; fi"
    )
    script = "\n".join(
        [
            f"{install} || exit 2",
            "rc=0",
            f"echo '### unit/component (vitest)'; {npm_unit_command(extra)} || rc=1",
            "exit $rc",
        ]
    )
    env_name = SUITES[suite]["env"]
    return [
        "docker",
        "run",
        "--rm",
        "--user",
        f"{os.getuid()}:{os.getgid()}",
        "-e",
        "HOME=/tmp",
        "-e",
        "CI=true",
        "-e",
        f"{env_name}=/fronts",
        "-v",
        f"{suite_dir}:/app",
        "-v",
        f"{fronts}:/fronts:ro",
        "-v",
        f"{cache}:/cache/npm",
        "-w",
        "/app",
        IMAGE,
        "sh",
        "-c",
        script,
    ]


def validate_dirs(suite_dir: Path, fronts: Path, suite: str) -> str | None:
    folder = SUITES[suite]["folder"]
    front_folder = SUITES[suite]["front_folder"]
    marker = SUITES[suite]["marker"]
    if not (suite_dir / "package.json").is_file():
        return f"{folder} package.json ausente em {suite_dir}"
    if not (fronts / marker).exists():
        return f"{front_folder} ausente em {fronts} ({SUITES[suite]['env']}=/fronts no container)"
    return None


def run_tv_front_unit(
    wt_root: Path,
    suite: str,
    extra: list[str] | None = None,
    *,
    cache_root: Path | None = None,
) -> int:
    suite_dir = resolve_suite_dir(wt_root, suite)
    fronts = resolve_fronts_dir(wt_root, suite)
    err = validate_dirs(suite_dir, fronts, suite)
    if err:
        print(err, file=sys.stderr)
        return 2
    cache = (cache_root or CACHE_ROOT) / "npm"
    cache.mkdir(parents=True, exist_ok=True)
    cmd = build_tv_front_unit_cmd(suite_dir, fronts, suite, extra, cache_root=cache_root)
    print("$ " + " ".join(shlex.quote(a) for a in cmd), flush=True)
    try:
        proc = subprocess.run(cmd, check=False)
    except FileNotFoundError:
        print("docker ausente", file=sys.stderr)
        return 127
    return int(proc.returncode)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--wt-root", required=True, help="worktree do host-card")
    parser.add_argument("--suite", choices=sorted(SUITES), default="front")
    parser.add_argument("--print-cmd", action="store_true", help="só imprime o docker run")
    parser.add_argument("extra", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    extra = list(args.extra)
    if extra and extra[0] == "--":
        extra = extra[1:]
    wt_root = Path(args.wt_root)
    if args.print_cmd:
        suite_dir = resolve_suite_dir(wt_root, args.suite)
        fronts = resolve_fronts_dir(wt_root, args.suite)
        err = validate_dirs(suite_dir, fronts, args.suite)
        if err:
            print(err, file=sys.stderr)
            return 2
        cmd = build_tv_front_unit_cmd(suite_dir, fronts, args.suite, extra)
        print(" ".join(shlex.quote(a) for a in cmd))
        return 0
    return run_tv_front_unit(wt_root, args.suite, extra)


if __name__ == "__main__":
    raise SystemExit(main())
