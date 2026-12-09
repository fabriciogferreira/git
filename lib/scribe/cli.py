"""CLI das decisões do Scribe. O bash faz Docker, git e o commit."""

from __future__ import annotations

import argparse
import sys

from format.plan import is_php, parse_porcelain
from scribe.plan import (
    commit_message,
    paths_to_commit,
    should_generate,
)


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="scribe")
    sub = parser.add_subparsers(dest="cmd", required=True)

    should = sub.add_parser("should")
    should.add_argument("--changed", required=True)
    should.add_argument("--porcelain", required=True)

    stage = sub.add_parser("stage")
    stage.add_argument("--porcelain", required=True)

    message = sub.add_parser("message")

    args = parser.parse_args(argv)
    if args.cmd == "should":
        changed = [line for line in _read(args.changed).splitlines() if line]
        dirty = parse_porcelain(_read(args.porcelain))
        changed_php = [path for path in changed if is_php(path)]
        print("yes" if should_generate(changed_php=changed_php, dirty=dirty) else "no")
        return 0
    if args.cmd == "stage":
        dirty = parse_porcelain(_read(args.porcelain))
        for path in paths_to_commit(dirty):
            print(path)
        return 0
    if args.cmd == "message":
        print(commit_message())
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
