#!/usr/bin/env python3
"""Ledger upsert accepts every manager project, including Opbed."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]
UPSERT = ROOT / "lib" / "ledger" / "upsert_rows.py"


def _load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("workvm_ledger_upsert_rows_testmod", UPSERT)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {UPSERT}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


class UpsertRowsProjectTest(unittest.TestCase):
    def test_allowed_projects_include_opbed(self) -> None:
        mod = _load()
        self.assertEqual(
            mod.ALLOWED_PROJECTS,
            ("olie", "locav", "televisao", "opbed"),
        )

    def test_cli_accepts_opbed(self) -> None:
        mod = _load()
        parser_projects = mod.ALLOWED_PROJECTS
        self.assertIn("opbed", parser_projects)


if __name__ == "__main__":
    unittest.main()
