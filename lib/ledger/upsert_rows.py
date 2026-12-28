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
from datetime import datetime
from pathlib import Path

ROW_RE = re.compile(
    r"^\| `(?P<file>[^`]+)` \| `(?P<result>[^`]*)` \| (?P<notes>.*) \|\s*$"
)
# Ledger de coverage: | File | Last measured | In-scope | Uncovered | File raw | Via test | Notes |
COVERAGE_ROW_RE = re.compile(
    r"^\| `(?P<file>[^`]+)` \| `(?P<when>[^`]*)` \| (?P<inscope>[^|]*?) \| (?P<uncovered>[^|]*?) \|"
    r" `(?P<raw>[^`]*)` \| (?P<via>[^|]*?) \| (?P<notes>.*) \|\s*$"
)
RAW_PCT_RE = re.compile(r"^\d+(?:\.\d+)?%$")

ALLOWED_PROJECTS = ("olie", "locav", "televisao", "opbed")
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


def set_coverage_raw(
    ledger: Path, raws: dict[str, str], measured_at: str, note: str | None
) -> list[str]:
    """Set `File raw` (and Last measured) on existing coverage rows only.

    Every file must already have a row: a missing one aborts before any write, so
    a typo can't create a fake row or leave the ledger half-updated.
    """
    if not ledger.is_file():
        raise SystemExit(f"ledger missing: {ledger}")
    lines = ledger.read_text(encoding="utf-8").splitlines(keepends=True)
    out: list[str] = []
    seen: set[str] = set()
    for ln in lines:
        m = COVERAGE_ROW_RE.match(ln.rstrip("\n"))
        if m and m.group("file") in raws:
            file = m.group("file")
            notes = m.group("notes").strip()
            if note:
                notes = f"{notes} {note}"
            out.append(
                f"| `{file}` | `{measured_at}` | {m.group('inscope').strip()} | "
                f"{m.group('uncovered').strip()} | `{raws[file]}` | {m.group('via').strip()} | {notes} |\n"
            )
            seen.add(file)
        else:
            out.append(ln if ln.endswith("\n") else ln + "\n")
    missing = sorted(set(raws) - seen)
    if missing:
        raise SystemExit(f"no coverage row for {', '.join(missing)}; nothing written")
    ledger.write_text("".join(out), encoding="utf-8")
    return sorted(seen)


def parse_raw_assignments(items: list[str]) -> dict[str, str]:
    raws: dict[str, str] = {}
    for item in items:
        file, sep, pct = item.partition("=")
        if not sep or not file or not RAW_PCT_RE.match(pct):
            raise SystemExit(f"--set-raw expects FILE=PCT (e.g. app/X.php=50.0%), got: {item!r}")
        raws[file] = pct
    return raws


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", required=True, choices=ALLOWED_PROJECTS)
    p.add_argument("--kind", required=True, choices=ALLOWED_KINDS)
    p.add_argument(
        "--rows-file",
        type=Path,
        help="Markdown file containing | `tests/…` | `result` | notes | rows (mutation/pest)",
    )
    p.add_argument(
        "--set-raw",
        action="append",
        default=[],
        metavar="FILE=PCT",
        help="coverage only: set File raw of an existing row (repeatable)",
    )
    p.add_argument(
        "--measured-at",
        help="coverage only: Last measured value, e.g. '2026-12-04 10:08 -03' (default: now)",
    )
    p.add_argument("--note", help="coverage only: text appended to the row's Notes")
    args = p.parse_args(argv)

    if args.set_raw:
        if args.kind != "coverage":
            p.error("--set-raw only applies to --kind coverage")
        raws = parse_raw_assignments(args.set_raw)
        measured_at = args.measured_at or datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
        path = ledger_path(args.project, args.kind)
        applied = set_coverage_raw(path, raws, measured_at, args.note)
        print(f"set File raw on {len(applied)} coverage row(s) → {path}")
        for f in applied:
            print(f"  {f} = {raws[f]} (measured {measured_at})")
        return 0

    if args.rows_file is None:
        p.error("--rows-file is required (or --set-raw for coverage)")
    if args.kind == "coverage":
        # The 3-column rows format would rewrite the 7-column coverage rows truncated.
        p.error("--rows-file is not supported for --kind coverage; use --set-raw")
    updates = parse_rows_file(args.rows_file)
    path = ledger_path(args.project, args.kind)
    applied = upsert(path, updates)
    print(f"upserted {len(applied)} row(s) → {path}")
    for f in applied:
        print(f"  {f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
