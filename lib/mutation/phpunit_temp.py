#!/usr/bin/env python3
"""Ephemeral phpunit.xml for Mutation sandbox packed runs.

Mesma gambiarra do coverage: ParaTest aceita 1 path → suite `workvm-mutation`
com N vias. Opcional: estreitar <source> aos app/*.php do lote.
Usado por `bin/workvm-host-card-mutation` (default pack). Não altera o
phpunit.xml versionado.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SUITE_NAME = "workvm-mutation"


def write_mutation_phpunit(
    src: Path,
    dest: Path,
    vias: list[str],
    app_files: list[str] | None = None,
    *,
    full_source: bool = False,
) -> None:
    """Write dest from src with workvm-mutation suite and optional narrow <source>."""
    text = src.read_text(encoding="utf-8")
    needle = "</testsuites>"
    if needle not in text:
        raise ValueError(f"{src} sem </testsuites>")
    if not vias:
        raise ValueError("vias vazio: suite workvm-mutation precisa de ≥1 <file>")

    suite_lines = [f'        <testsuite name="{SUITE_NAME}">']
    for via in vias:
        suite_lines.append(f"            <file>{via}</file>")
    suite_lines.append("        </testsuite>")
    suite_lines.append("")
    text = text.replace(needle, "\n".join(suite_lines) + needle, 1)

    apps = [p for p in (app_files or []) if p.startswith("app/") and p.endswith(".php")]
    if apps and not full_source:
        includes = "\n".join(f"            <file>{p}</file>" for p in apps)
        new_source = (
            "    <source>\n"
            "        <include>\n"
            f"{includes}\n"
            "        </include>\n"
            "    </source>"
        )
        text2, n = re.subn(r"<source>.*?</source>", new_source, text, count=1, flags=re.S)
        if n != 1:
            raise ValueError(f"{src}: não foi possível substituir <source> (n={n})")
        text = text2

    dest.write_text(text, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--src", type=Path, required=True, help="phpunit.xml do sandbox/repo")
    p.add_argument("--dest", type=Path, required=True, help="caminho do xml temp")
    p.add_argument(
        "--apps-file",
        type=Path,
        default=None,
        help="lista de app/*.php do batch (um por linha); omite = source cheio",
    )
    p.add_argument(
        "--full-source",
        action="store_true",
        help="não estreitar <source>",
    )
    p.add_argument("vias", nargs="+", help="*Test.php do batch")
    args = p.parse_args(argv)

    apps: list[str] = []
    if args.apps_file and args.apps_file.is_file():
        apps = [
            ln.strip()
            for ln in args.apps_file.read_text(encoding="utf-8").splitlines()
            if ln.strip()
        ]

    write_mutation_phpunit(
        args.src,
        args.dest,
        list(args.vias),
        apps,
        full_source=args.full_source,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
