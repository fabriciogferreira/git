#!/usr/bin/env python3
"""Change-set added lines for mutation (`file → [line, …]`).

Pest `--covered-only` already builds `linesToMutate` from coverage. This dump
is the other half: lines the card actually changed. The plugin patch intersects
the two lists. No `// @pest-mutate-ignore` in product PHP.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
from pathlib import Path
_COV = Path(__file__).resolve().parent.parent / "coverage" / "score.py"
_spec = importlib.util.spec_from_file_location("workvm_coverage_score_changed_lines", _COV)
assert _spec and _spec.loader
_cov = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = _cov
_spec.loader.exec_module(_cov)


def changed_lines_map(api_main: Path, code: str) -> dict[str, list[int]]:
    """App PHP paths → sorted added/modified line numbers in the working tree."""
    _paths, hunks = _cov.change_set_paths(api_main, code)
    out: dict[str, list[int]] = {}
    for path, lines in hunks.items():
        if not path.startswith("app/") or not path.endswith(".php"):
            continue
        nums = set(lines or [])
        if not nums and _cov.is_new_file(api_main, path):
            fp = api_main / path
            if fp.is_file():
                n = len(fp.read_text(encoding="utf-8", errors="replace").splitlines())
                nums = set(range(1, n + 1)) if n else set()
        executable = _cov.executable_php_lines(api_main, path, nums)
        out[path] = sorted(executable)
    return dict(sorted(out.items()))


def write_changed_lines(api_main: Path, code: str, dest: Path) -> dict[str, list[int]]:
    payload = changed_lines_map(api_main, code)
    dest.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return payload


def validate_changed_lines_file(path: Path) -> dict[str, list[int]]:
    """Abort unless path is a JSON object of `app PHP → [positive ints]`."""
    if not path.is_file():
        raise ValueError(f"changed-lines JSON ausente: {path}")
    try:
        decoded = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"changed-lines JSON inválido: {path}: {exc}") from exc
    if not isinstance(decoded, dict):
        raise ValueError(f"changed-lines JSON inválido: {path}: esperado objeto")
    payload: dict[str, list[int]] = {}
    for key, lines in decoded.items():
        if not isinstance(key, str) or not key:
            raise ValueError(f"changed-lines JSON inválido: {path}: chave inválida")
        if not isinstance(lines, list) or any(
            not isinstance(n, int) or isinstance(n, bool) or n < 1 for n in lines
        ):
            raise ValueError(
                f"changed-lines JSON inválido: {path}: {key} precisa ser lista de linhas ≥1"
            )
        payload[key] = list(lines)
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api-main")
    parser.add_argument("--code")
    parser.add_argument("--out")
    parser.add_argument("--check", metavar="JSON")
    args = parser.parse_args(argv)
    if args.check:
        try:
            payload = validate_changed_lines_file(Path(args.check))
        except ValueError as exc:
            print(str(exc), file=sys.stderr)
            return 1
        print(f"ok files={len(payload)} check={args.check}")
        return 0
    if not args.api_main or not args.code or not args.out:
        parser.error("--api-main, --code e --out são obrigatórios sem --check")
    payload = write_changed_lines(Path(args.api_main), args.code, Path(args.out))
    n_files = len(payload)
    n_lines = sum(len(v) for v in payload.values())
    print(f"files={n_files} lines={n_lines} out={args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
