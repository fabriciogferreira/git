#!/usr/bin/env python3
"""Remove PREFIXO de card (dop-1168-, os-570-, …) dos specs e2e privados.

Problema: specs em tests/features/ ficavam amarrados ao CODE da branch; no
Concluído o teste é do projeto. Finalize/purge renomeiam; este módulo é a
regra única de match + rename.

After rename, Playwright `AUTH_DRIVEN_SPECS` in
olie/olie-front-tests/playwright.config.ts must still match (use
`**/*suffix.spec.ts`, never only the CODE-prefixed name).
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Iterable

LIB = Path(__file__).resolve().parent
META = LIB.parent

# dop-1168-foo.spec.ts / os-570-bar.baseline.spec.ts / tv-16-… / lcv-31-…
_CODE_FILE = re.compile(
    r"^(?P<prefix>dop|os|lcv|tv)-(?P<num>\d+)-(?P<rest>.+\.spec\.ts)$",
    re.IGNORECASE,
)


def _olie_features_dir() -> Path:
    modern = META / "olie" / "olie-front-tests" / "tests" / "features"
    if modern.is_dir():
        return modern
    return META / "olie" / "olie-e2e" / "tests" / "features"


E2E_FEATURES: dict[str, Path] = {
    "olie": _olie_features_dir(),
    "locav": META / "locav" / "locav-e2e" / "tests" / "features",
    "televisao": META / "televisao" / "televisao-front-e2e" / "tests" / "features",
}


def code_file_prefix(code: str) -> str:
    """DOP-1168 → dop-1168- ; OS-570 → os-570-"""
    raw = (code or "").strip().lower().replace("_", "-")
    raw = re.sub(r"[^a-z0-9-]", "", raw)
    if not raw:
        return ""
    return f"{raw}-"


def strip_name(filename: str) -> str | None:
    """Se o nome começa com code-, devolve o resto; senão None."""
    m = _CODE_FILE.match(filename)
    if not m:
        return None
    return m.group("rest")


def matches_code(filename: str, code: str) -> bool:
    prefix = code_file_prefix(code)
    if not prefix:
        return False
    return filename.lower().startswith(prefix.lower())


def plan_renames(
    features_dir: Path,
    *,
    code: str | None = None,
) -> list[tuple[Path, Path]]:
    """Lista (src, dst). code=None → todos os arquivos com prefixo de card."""
    if not features_dir.is_dir():
        return []
    out: list[tuple[Path, Path]] = []
    for src in sorted(features_dir.iterdir()):
        if not src.is_file() or not src.name.endswith(".spec.ts"):
            continue
        if code is not None:
            if not matches_code(src.name, code):
                continue
            prefix = code_file_prefix(code)
            rest = src.name[len(prefix) :]
        else:
            rest = strip_name(src.name)
            if rest is None:
                continue
        if not rest or not rest.endswith(".spec.ts"):
            continue
        dst = features_dir / rest
        out.append((src, dst))
    return out


def apply_renames(
    pairs: Iterable[tuple[Path, Path]],
    *,
    dry_run: bool = False,
) -> list[dict[str, str]]:
    results: list[dict[str, str]] = []
    for src, dst in pairs:
        item = {"from": src.name, "to": dst.name, "status": "ok"}
        if src.resolve() == dst.resolve():
            item["status"] = "noop"
            results.append(item)
            continue
        if dst.exists():
            item["status"] = "conflict"
            results.append(item)
            continue
        if dry_run:
            item["status"] = "dry_run"
            results.append(item)
            continue
        text = src.read_text(encoding="utf-8")
        # Comentários / docs que citam o path antigo do próprio arquivo.
        old_path = f"tests/features/{src.name}"
        new_path = f"tests/features/{dst.name}"
        if old_path in text:
            text = text.replace(old_path, new_path)
            src.write_text(text, encoding="utf-8")
        src.rename(dst)
        results.append(item)
    return results


def strip_project_features(
    project: str,
    *,
    code: str | None = None,
    features_dir: Path | None = None,
    dry_run: bool = False,
) -> list[dict[str, str]]:
    key = (project or "").strip().lower()
    directory = features_dir or E2E_FEATURES.get(key)
    if directory is None:
        return []
    pairs = plan_renames(directory, code=code)
    return apply_renames(pairs, dry_run=dry_run)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Strip card CODE prefix from private e2e feature specs."
    )
    parser.add_argument(
        "--project",
        default="olie",
        choices=sorted(E2E_FEATURES),
        help="which private suite features/ to touch",
    )
    parser.add_argument(
        "--code",
        default="",
        help="only files for this CODE (default: all code-prefixed files)",
    )
    parser.add_argument(
        "--features-dir",
        type=Path,
        default=None,
        help="override features directory",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    code = args.code.strip() or None
    results = strip_project_features(
        args.project,
        code=code,
        features_dir=args.features_dir,
        dry_run=args.dry_run,
    )
    if not results:
        print("host_card_e2e_strip_code: nothing to rename", file=sys.stderr)
        return 0
    for row in results:
        print(
            f"host_card_e2e_strip_code: {row['status']} {row['from']} → {row['to']}",
            file=sys.stderr,
        )
    conflicts = sum(1 for r in results if r["status"] == "conflict")
    return 1 if conflicts else 0


if __name__ == "__main__":
    raise SystemExit(main())
