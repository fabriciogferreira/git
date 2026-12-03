"""CLI das decisões do Format. O bash faz Docker, git e o commit."""

from __future__ import annotations

import argparse
import json
import sys

from format.plan import (
    commit_message,
    fixer_config,
    formatter_for,
    parse_porcelain,
    paths_to_commit,
    php_targets,
    resolve_repo,
    workdir_for,
)


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="format")
    sub = parser.add_subparsers(dest="cmd", required=True)

    repo = sub.add_parser("repo")
    repo.add_argument("--project", required=True)
    repo.add_argument("--api-worktree", required=True)

    workdir = sub.add_parser("workdir")
    workdir.add_argument("--repo", required=True)
    workdir.add_argument("--mounts", required=True)

    targets = sub.add_parser("targets")
    targets.add_argument("--changed", required=True)
    targets.add_argument("--porcelain", required=True)

    stage = sub.add_parser("stage")
    stage.add_argument("--before", required=True)
    stage.add_argument("--after", required=True)

    tool = sub.add_parser("tool")
    tool.add_argument("--repo", required=True)

    message = sub.add_parser("message")
    message.add_argument("--tool", required=True)

    args = parser.parse_args(argv)
    if args.cmd == "repo":
        found = resolve_repo(args.project, args.api_worktree)
        if not found:
            print("repositório PHP do card não encontrado", file=sys.stderr)
            return 1
        print(found)
        return 0
    if args.cmd == "workdir":
        mounts = json.loads(_read(args.mounts))
        found = workdir_for(mounts, args.repo)
        if not found:
            print("o container não monta o repositório PHP", file=sys.stderr)
            return 1
        print(found)
        return 0
    if args.cmd == "targets":
        changed = [line for line in _read(args.changed).splitlines() if line]
        dirty = parse_porcelain(_read(args.porcelain))
        for path in php_targets(changed, dirty):
            print(path)
        return 0
    if args.cmd == "stage":
        before = parse_porcelain(_read(args.before))
        after = parse_porcelain(_read(args.after))
        for path in paths_to_commit(before, after):
            print(path)
        return 0
    if args.cmd == "tool":
        kind = formatter_for(args.repo)
        print(kind)
        if kind == "php-cs-fixer":
            print(fixer_config(args.repo))
        return 0
    if args.cmd == "message":
        print(commit_message(args.tool))
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
