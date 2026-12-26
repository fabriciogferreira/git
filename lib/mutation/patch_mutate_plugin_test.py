#!/usr/bin/env python3
"""Unit tests for durable pest-plugin-mutate change-set patch."""

from __future__ import annotations

import importlib.util
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]
STOCK_CANDIDATES = (
    Path("/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1140/vendor")
    / "pestphp/pest-plugin-mutate/src/Tester/MutationTestRunner.php",
    Path("/tmp/MutationTestRunner.php.orig"),
)
RUNNER_REL = Path("pestphp/pest-plugin-mutate/src/Tester/MutationTestRunner.php")


def _load() -> ModuleType:
    path = Path(__file__).resolve().parent / "patch_mutate_plugin.py"
    spec = importlib.util.spec_from_file_location("workvm_patch_mutate_plugin_testmod", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _stock_runner() -> Path:
    for path in STOCK_CANDIDATES:
        if path.is_file() and "workvmChangedLines" not in path.read_text(encoding="utf-8"):
            return path
    raise unittest.SkipTest("stock MutationTestRunner.php unavailable")


class PatchMutatePluginTest(unittest.TestCase):
    def test_patches_stock_runner_and_is_idempotent(self) -> None:
        mod = _load()
        stock = _stock_runner()
        with tempfile.TemporaryDirectory() as tmp:
            vendor = Path(tmp) / "vendor"
            dest = vendor / RUNNER_REL
            dest.parent.mkdir(parents=True)
            shutil.copyfile(stock, dest)

            first = mod.patch_vendor(vendor)
            text = dest.read_text(encoding="utf-8")
            self.assertEqual(first, "patched")
            self.assertIn("function workvmChangedLinesError", text)
            self.assertIn("function workvmChangedLinesForFile", text)
            self.assertIn("WORKVM_MUTATION_CHANGED_LINES", text)
            self.assertIn("abortando mutation.", text)
            self.assertIn("array_intersect($linesToMutate, $changedLines)", text)

            second = mod.patch_vendor(vendor)
            self.assertEqual(second, "already")
            self.assertEqual(dest.read_text(encoding="utf-8"), text)

    def test_missing_plugin_fails_closed(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                mod.patch_vendor(Path(tmp) / "vendor")

    def test_unknown_runner_structure_fails_closed(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as tmp:
            vendor = Path(tmp) / "vendor"
            dest = vendor / RUNNER_REL
            dest.parent.mkdir(parents=True)
            dest.write_text("<?php\nclass MutationTestRunner {}\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                mod.patch_vendor(vendor)

    def test_cli_patches_vendor_and_rejects_missing(self) -> None:
        import subprocess

        stock = _stock_runner()
        script = Path(__file__).resolve().parent / "patch_mutate_plugin.py"
        with tempfile.TemporaryDirectory() as tmp:
            vendor = Path(tmp) / "vendor"
            dest = vendor / RUNNER_REL
            dest.parent.mkdir(parents=True)
            shutil.copyfile(stock, dest)
            ok = subprocess.run(
                [sys.executable, str(script), "--vendor", str(vendor)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertIn("workvmChangedLinesError", dest.read_text(encoding="utf-8"))

            missing = subprocess.run(
                [sys.executable, str(script), "--vendor", str(Path(tmp) / "missing")],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(missing.returncode, 0)


class MutationBinPluginPatchWireTest(unittest.TestCase):
    def test_mutation_bin_applies_plugin_patch_before_mutate(self) -> None:
        text = (ROOT / "bin" / "workvm-host-card-mutation").read_text(encoding="utf-8")
        self.assertIn("lib/mutation/patch_mutate_plugin.py", text)
        self.assertIn("mutate plugin patch falhou", text)
        packed = text.split("workvm_mutation_run_packed_on_sandbox()", 1)[1].split(
            "export -f workvm_mutation_run_classes_on_sandbox", 1
        )[0]
        classes = text.split("workvm_mutation_run_classes_on_sandbox()", 1)[1].split(
            "workvm_mutation_run_packed_on_sandbox()", 1
        )[0]
        host = text.split("# --- serial no host-card", 1)[1]
        self.assertIn("workvm_mutation_apply_plugin_patch", packed)
        self.assertIn("workvm_mutation_apply_plugin_patch", classes)
        self.assertIn("workvm_mutation_apply_plugin_patch", host)

    def test_locav_before_job_reapplies_plugin_patch_after_vendor_ensure(self) -> None:
        text = (ROOT / "locav" / "sandbox" / "project.sh").read_text(encoding="utf-8")
        helper = text.split("workvm_sandbox_locav_patch_mutate_plugin()", 1)[1].split(
            "workvm_sandbox_project_before_job()", 1
        )[0]
        before = text.split("workvm_sandbox_project_before_job()", 1)[1].split(
            "workvm_sandbox_project_after_sync()", 1
        )[0]
        self.assertIn("patch_mutate_plugin.py", helper)
        self.assertIn("workvm_sandbox_locav_patch_mutate_plugin", before)
        vendor_at = before.find("ensure_testing_db_cache")
        patch_at = before.find("workvm_sandbox_locav_patch_mutate_plugin")
        self.assertGreaterEqual(vendor_at, 0)
        self.assertGreater(patch_at, vendor_at)


if __name__ == "__main__":
    unittest.main()
