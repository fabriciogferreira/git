#!/usr/bin/env python3
"""Vitest privado do host-card: Docker `node:22` + npm.

O host não tem Yarn, e a suíte `olie-front-tests` usa `package-lock.json`.
O manager Tests já sobe este container; o agente deve usar o mesmo caminho
(`bin/workvm-host-card-front-unit`), nunca `yarn`/`npm` no host.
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


def resolve_suite_dir(wt_root: Path) -> Path:
    for cand in (
        wt_root / "olie-front-tests",
        wt_root / "olie-e2e",
        wt_root / "git" / "olie" / "olie-front-tests",
        wt_root / "git" / "olie" / "olie-e2e",
    ):
        if (cand / "package.json").is_file() and (cand / "unit").is_dir():
            return cand
    return wt_root / "git" / "olie" / "olie-front-tests"


def resolve_fronts_dir(wt_root: Path) -> Path:
    return wt_root / "olie-fronts"


def npm_unit_command(extra: list[str] | None = None) -> str:
    cmd = "npm run test:unit"
    args = [a for a in (extra or []) if a]
    if args:
        cmd += " -- " + " ".join(shlex.quote(a) for a in args)
    return cmd


def build_olie_front_unit_cmd(
    suite: Path,
    fronts: Path,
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
        "OLIE_FRONTS_ROOT=/fronts",
        "-v",
        f"{suite}:/app",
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


def validate_dirs(suite: Path, fronts: Path) -> str | None:
    if not (suite / "package.json").is_file():
        return f"olie-front-tests package.json ausente em {suite}"
    if not (fronts / "packages" / "management").is_dir():
        return f"olie-fronts ausente em {fronts} (OLIE_FRONTS_ROOT=/fronts no container)"
    return None


def run_olie_front_unit(
    wt_root: Path,
    extra: list[str] | None = None,
    *,
    cache_root: Path | None = None,
) -> int:
    suite = resolve_suite_dir(wt_root)
    fronts = resolve_fronts_dir(wt_root)
    err = validate_dirs(suite, fronts)
    if err:
        print(err, file=sys.stderr)
        return 2
    cache = (cache_root or CACHE_ROOT) / "npm"
    cache.mkdir(parents=True, exist_ok=True)
    cmd = build_olie_front_unit_cmd(suite, fronts, extra, cache_root=cache_root)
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
    parser.add_argument("--print-cmd", action="store_true", help="só imprime o docker run")
    parser.add_argument("extra", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    extra = list(args.extra)
    if extra and extra[0] == "--":
        extra = extra[1:]
    wt_root = Path(args.wt_root)
    if args.print_cmd:
        suite = resolve_suite_dir(wt_root)
        fronts = resolve_fronts_dir(wt_root)
        err = validate_dirs(suite, fronts)
        if err:
            print(err, file=sys.stderr)
            return 2
        cmd = build_olie_front_unit_cmd(suite, fronts, extra)
        print(" ".join(shlex.quote(a) for a in cmd))
        return 0
    return run_olie_front_unit(wt_root, extra)


if __name__ == "__main__":
    raise SystemExit(main())
