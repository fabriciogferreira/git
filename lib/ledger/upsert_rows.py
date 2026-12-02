#!/usr/bin/env python3
"""Upsert result rows into an XDG project-card-manager ledger.

Problema: o Shell do agente Cursor fica sandboxed (footer SANDBOXING mesmo com
`all`) e não consegue escrever em ~/.local/share/project-card-manager/ledgers/.
O bridge no host chama este módulo para gravar `equivalent` / notas sem o agente
tocar o path XDG diretamente.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROW_RE = re.compile(
    r"^\| `(?P<file>[^`]+)` \| `(?P<result>[^`]*)` \| (?P<notes>.*) \|\s*$"
)

ALLOWED_PROJECTS = ("olie", "locav", "televisao")
ALLOWED_KINDS = ("mutation", "coverage", "pest")


def ledger_path(project: str, kind: str) -> Path:
    xdg = Path(
        __import__("os").environ.get(
            "XDG_DATA_HOME", str(Path.home() / ".local" / "share")
        )
    )
    return xdg / "project-card-manager" / "ledgers" / project / f"{kind}-ledger.md"


def parse_rows_file(path: Path) -> dict[str, tuple[str, str]]:
    """Return file → (result, notes) from markdown table rows."""
    updates: dict[str, tuple[str, str]] = {}
    for ln in path.read_text(encoding="utf-8").splitlines():
        m = ROW_RE.match(ln.strip())
        if not m:
            continue
        updates[m.group("file")] = (m.group("result").strip(), m.group("notes").strip())
    if not updates:
        raise SystemExit(f"no ledger rows found in {path}")
    return updates


def upsert(ledger: Path, updates: dict[str, tuple[str, str]]) -> list[str]:
    if not ledger.is_file():
        raise SystemExit(f"ledger missing: {ledger}")
    lines = ledger.read_text(encoding="utf-8").splitlines(keepends=True)
    out: list[str] = []
    seen: set[str] = set()
    for ln in lines:
        m = ROW_RE.match(ln.rstrip("\n"))
        if m and m.group("file") in updates:
            file = m.group("file")
            result, notes = updates[file]
            out.append(f"| `{file}` | `{result}` | {notes} |\n")
            seen.add(file)
        else:
            out.append(ln if ln.endswith("\n") else ln + "\n")
    for file, (result, notes) in updates.items():
        if file not in seen:
            out.append(f"| `{file}` | `{result}` | {notes} |\n")
            seen.add(file)
    ledger.write_text("".join(out), encoding="utf-8")
    return sorted(seen)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True, choices=ALLOWED_PROJECTS)
    p.add_argument("--kind", required=True, choices=ALLOWED_KINDS)
    p.add_argument(
        "--rows-file",
        required=True,
        type=Path,
        help="Markdown file containing | `tests/…` | `result` | notes | rows",
    )
    args = p.parse_args(argv)
    updates = parse_rows_file(args.rows_file)
    path = ledger_path(args.project, args.kind)
    applied = upsert(path, updates)
    print(f"upserted {len(applied)} row(s) → {path}")
    for f in applied:
        print(f"  {f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
