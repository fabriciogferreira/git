#!/usr/bin/env python3
"""Unit tests for durable pest-plugin-mutate WorkVM patches."""

from __future__ import annotations

import importlib.util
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
PLUGIN_CANDIDATES = (
    Path("/home/fabricio/git/opbed/opbed-backend/vendor"),
    Path("/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1140/vendor"),
)
V4_PLUGIN_CANDIDATES = (
    Path("/home/fabricio/git/olie/api-main/vendor"),
    Path("/home/fabricio/git/locav/LocavApi/vendor"),
)
RUNNER_REL = Path("pestphp/pest-plugin-mutate/src/Tester/MutationTestRunner.php")
MUTATION_TEST_REL = Path("pestphp/pest-plugin-mutate/src/MutationTest.php")
TELEMETRY_REL = Path("pestphp/pest-plugin-mutate/src/Repositories/TelemetryRepository.php")


def _load() -> ModuleType:
    path = Path(__file__).resolve().parent / "patch_mutate_plugin.py"
    spec = importlib.util.spec_from_file_location("workvm_patch_mutate_plugin_testmod", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _stock_runner_text(mod: ModuleType) -> str:
    opbed_runner = _plugin_vendor() / RUNNER_REL
    if opbed_runner.is_file():
        text = opbed_runner.read_text(encoding="utf-8")
        if "workvmChangedLines" in text or "workvmMeasureSerialCoveringFiles" in text:
            text = text.replace(mod.PATCHED_COVERED_LINES_HOOK, mod.STOCK_COVERED_LINES_HOOK, 1)
            text = text.replace(mod.PATCHED_RUNNER_USE_COVERAGE, mod.STOCK_RUNNER_USE_COVERAGE, 1)
            text = text.replace(mod.PATCHED_FINISH_SUITE, mod.STOCK_FINISH_SUITE, 1)
            start = text.find("    /**\n     * WorkVM: measure serial duration of each covering test file.")
            end = text.find(mod.STOCK_SERIAL_HELPER_ANCHOR)
            if start != -1 and end != -1 and start < end:
                text = text[:start] + text[end:]
            text = text.replace(mod.PATCHED_COVERAGE_TAIL, mod.STOCK_COVERAGE_TAIL, 1)
            text = text.replace(mod.PATCHED_COVERED_TAIL, mod.STOCK_COVERED_TAIL, 1)
            text = text.replace(mod.PATCHED_HELPERS, mod.STOCK_HELPER_ANCHOR, 1)
        if "workvmChangedLines" in text or "workvmMeasureSerialCoveringFiles" in text:
            raise unittest.SkipTest("cannot restore stock MutationTestRunner.php")
        if mod.STOCK_COVERED_LINES_HOOK not in text:
            raise unittest.SkipTest("stock MutationTestRunner.php v5 unavailable")
        return text
    for path in STOCK_CANDIDATES:
        if path.is_file() and "workvmChangedLines" not in path.read_text(encoding="utf-8"):
            raise unittest.SkipTest("stock MutationTestRunner.php v5 unavailable")
    raise unittest.SkipTest("stock MutationTestRunner.php unavailable")


def _plugin_vendor() -> Path:
    for path in PLUGIN_CANDIDATES:
        if (path / MUTATION_TEST_REL).is_file() and (path / TELEMETRY_REL).is_file():
            return path
    raise unittest.SkipTest("pest-plugin-mutate vendor unavailable")


def _stock_mutation_test(mod: ModuleType) -> str:
    text = (_plugin_vendor() / MUTATION_TEST_REL).read_text(encoding="utf-8")
    if mod.PATCHED_TIMEOUT_METHOD in text:
        text = text.replace(mod.PATCHED_TIMEOUT_METHOD, mod.STOCK_TIMEOUT_METHOD, 1)
        text = text.replace(mod.PATCHED_PROCESS_PROP, mod.STOCK_PROCESS_PROP, 1)
        text = text.replace(mod.PATCHED_START_AFTER_FILTERS, mod.STOCK_START_AFTER_FILTERS, 1)
        helper_start = text.find("    /**\n     * @param  array<string, array<int, array<int, string>>>  $coveredLines\n     */\n    private function workvmSerialCoveringSeconds")
        helper_end = text.find(mod.STOCK_TIMEOUT_HELPER_ANCHOR)
        if helper_start == -1 or helper_end == -1 or helper_start > helper_end:
            raise unittest.SkipTest("cannot restore stock MutationTest.php")
        text = text[:helper_start] + text[helper_end:]
        text = text.replace(mod.PATCHED_TIMEOUT_CATCH, mod.STOCK_TIMEOUT_CATCH, 1)
    elif mod.MEASUREMENT_TIMEOUT_METHOD in text:
        text = text.replace(mod.MEASUREMENT_TIMEOUT_METHOD, mod.STOCK_TIMEOUT_METHOD, 1)
    if mod.STOCK_TIMEOUT_METHOD not in text:
        raise unittest.SkipTest("stock MutationTest.php unavailable")
    return text


def _stock_telemetry(mod: ModuleType) -> str:
    text = (_plugin_vendor() / TELEMETRY_REL).read_text(encoding="utf-8")
    if "function getSerialCoveringFileSeconds" in text:
        text = text.replace(mod.PATCHED_TELEMETRY_PROP, mod.STOCK_TELEMETRY_PROP, 1)
        text = text.replace(mod.PATCHED_TELEMETRY_TAIL, mod.STOCK_TELEMETRY_TAIL, 1)
    if mod.STOCK_TELEMETRY_TAIL not in text:
        raise unittest.SkipTest("stock TelemetryRepository.php unavailable")
    return text


def _write_stock_plugin(vendor: Path, mod: ModuleType) -> None:
    runner = vendor / RUNNER_REL
    mutation_test = vendor / MUTATION_TEST_REL
    telemetry = vendor / TELEMETRY_REL
    runner.parent.mkdir(parents=True)
    mutation_test.parent.mkdir(parents=True, exist_ok=True)
    telemetry.parent.mkdir(parents=True, exist_ok=True)
    runner.write_text(_stock_runner_text(mod), encoding="utf-8")
    mutation_test.write_text(_stock_mutation_test(mod), encoding="utf-8")
    telemetry.write_text(_stock_telemetry(mod), encoding="utf-8")


def _v4_plugin_vendor() -> Path:
    for path in V4_PLUGIN_CANDIDATES:
        runner = path / RUNNER_REL
        if (
            runner.is_file()
            and (path / MUTATION_TEST_REL).is_file()
            and (path / TELEMETRY_REL).is_file()
        ):
            return path
    raise unittest.SkipTest("pest-plugin-mutate v4 vendor unavailable")


def _stock_v4_runner_text(mod: ModuleType) -> str:
    text = (_v4_plugin_vendor() / RUNNER_REL).read_text(encoding="utf-8")
    if "workvmChangedLines" in text or "workvmMeasureSerialCoveringFiles" in text:
        text = text.replace(mod.PATCHED_COVERED_LINES_HOOK_V4, mod.STOCK_COVERED_LINES_HOOK_V4, 1)
        text = text.replace(mod.PATCHED_RUNNER_USE_COVERAGE_V4, mod.STOCK_RUNNER_USE_COVERAGE_V4, 1)
        text = text.replace(mod.PATCHED_FINISH_SUITE, mod.STOCK_FINISH_SUITE, 1)
        start = text.find("    /**\n     * WorkVM: measure serial duration of each covering test file.")
        end = text.find(mod.STOCK_SERIAL_HELPER_ANCHOR)
        if start != -1 and end != -1 and start < end:
            text = text[:start] + text[end:]
        text = text.replace(mod.PATCHED_COVERAGE_TAIL, mod.STOCK_COVERAGE_TAIL, 1)
        text = text.replace(mod.PATCHED_COVERED_TAIL, mod.STOCK_COVERED_TAIL, 1)
        text = text.replace(mod.PATCHED_HELPERS, mod.STOCK_HELPER_ANCHOR, 1)
    if "workvmChangedLines" in text or "workvmMeasureSerialCoveringFiles" in text:
        raise unittest.SkipTest("cannot restore stock MutationTestRunner.php v4")
    if mod.STOCK_COVERED_LINES_HOOK_V4 not in text:
        raise unittest.SkipTest("stock MutationTestRunner.php v4 unavailable")
    return text


def _stock_v4_mutation_test(mod: ModuleType) -> str:
    text = (_v4_plugin_vendor() / MUTATION_TEST_REL).read_text(encoding="utf-8")
    if mod.PATCHED_TIMEOUT_METHOD in text:
        text = text.replace(mod.PATCHED_TIMEOUT_METHOD, mod.STOCK_TIMEOUT_METHOD_V4, 1)
        text = text.replace(mod.PATCHED_PROCESS_PROP, mod.STOCK_PROCESS_PROP, 1)
        text = text.replace(mod.PATCHED_START_AFTER_FILTERS, mod.STOCK_START_AFTER_FILTERS, 1)
        helper_start = text.find(
            "    /**\n     * @param  array<string, array<int, array<int, string>>>  $coveredLines\n     */\n    private function workvmSerialCoveringSeconds"
        )
        helper_end = text.find(mod.STOCK_TIMEOUT_HELPER_ANCHOR)
        if helper_start == -1 or helper_end == -1 or helper_start > helper_end:
            raise unittest.SkipTest("cannot restore stock MutationTest.php v4")
        text = text[:helper_start] + text[helper_end:]
        text = text.replace(mod.PATCHED_TIMEOUT_CATCH, mod.STOCK_TIMEOUT_CATCH, 1)
    if mod.STOCK_TIMEOUT_METHOD_V4 not in text:
        raise unittest.SkipTest("stock MutationTest.php v4 unavailable")
    return text


def _write_stock_v4_plugin(vendor: Path, mod: ModuleType) -> None:
    runner = vendor / RUNNER_REL
    mutation_test = vendor / MUTATION_TEST_REL
    telemetry = vendor / TELEMETRY_REL
    runner.parent.mkdir(parents=True)
    mutation_test.parent.mkdir(parents=True, exist_ok=True)
    telemetry.parent.mkdir(parents=True, exist_ok=True)
    runner.write_text(_stock_v4_runner_text(mod), encoding="utf-8")
    mutation_test.write_text(_stock_v4_mutation_test(mod), encoding="utf-8")
    telemetry.write_text(_stock_telemetry(mod), encoding="utf-8")


class PatchMutatePluginTest(unittest.TestCase):
    def test_patches_stock_runner_and_is_idempotent(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as tmp:
            vendor = Path(tmp) / "vendor"
            _write_stock_plugin(vendor, mod)

            first = mod.patch_vendor(vendor)
            runner = (vendor / RUNNER_REL).read_text(encoding="utf-8")
            mutation_test = (vendor / MUTATION_TEST_REL).read_text(encoding="utf-8")
            telemetry = (vendor / TELEMETRY_REL).read_text(encoding="utf-8")
            self.assertEqual(first, "patched")
            self.assertIn("function workvmChangedLinesError", runner)
            self.assertIn("function workvmChangedLinesForFile", runner)
            self.assertIn("WORKVM_MUTATION_CHANGED_LINES", runner)
            self.assertIn("abortando mutation.", runner)
            self.assertIn("array_intersect($linesToMutate, $changedLines)", runner)
            self.assertIn("function workvmMeasureSerialCoveringFiles", runner)
            self.assertIn("function workvmSerialPestCommand", runner)
            self.assertIn("ceil($this->serialCoveringSeconds * 1.5)", mutation_test)
            self.assertIn("timeout no mutante", mutation_test)
            self.assertIn("$mutationTestRunner->stopExecution();", mutation_test)
            self.assertIn("mutation com timeout; abortando.", runner)
            self.assertIn("function serialCoveringFileSeconds", telemetry)

            second = mod.patch_vendor(vendor)
            self.assertEqual(second, "already")
            self.assertEqual((vendor / RUNNER_REL).read_text(encoding="utf-8"), runner)
            self.assertEqual((vendor / MUTATION_TEST_REL).read_text(encoding="utf-8"), mutation_test)

    def test_patches_stock_v4_plugin_and_is_idempotent(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as tmp:
            vendor = Path(tmp) / "vendor"
            _write_stock_v4_plugin(vendor, mod)

            first = mod.patch_vendor(vendor)
            runner = (vendor / RUNNER_REL).read_text(encoding="utf-8")
            mutation_test = (vendor / MUTATION_TEST_REL).read_text(encoding="utf-8")
            telemetry = (vendor / TELEMETRY_REL).read_text(encoding="utf-8")
            self.assertEqual(first, "patched")
            self.assertIn("function workvmChangedLinesError", runner)
            self.assertIn("function workvmMeasureSerialCoveringFiles", runner)
            self.assertIn("function workvmSerialPestCommand", runner)
            self.assertIn("use Symfony\\Component\\Process\\Process;", runner)
            self.assertIn(mod.PATCHED_COVERED_LINES_HOOK_V4, runner)
            self.assertIn("ceil($this->serialCoveringSeconds * 1.5)", mutation_test)
            self.assertIn("timeout no mutante", mutation_test)
            self.assertIn("$mutationTestRunner->stopExecution();", mutation_test)
            self.assertIn("mutation com timeout; abortando.", runner)
            self.assertIn("function serialCoveringFileSeconds", telemetry)
            self.assertNotIn(mod.STOCK_TIMEOUT_METHOD_V4, mutation_test)

            second = mod.patch_vendor(vendor)
            self.assertEqual(second, "already")
            self.assertEqual((vendor / RUNNER_REL).read_text(encoding="utf-8"), runner)
            self.assertEqual((vendor / MUTATION_TEST_REL).read_text(encoding="utf-8"), mutation_test)

    def test_upgrades_serial_helpers_without_pest_command(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as tmp:
            vendor = Path(tmp) / "vendor"
            _write_stock_plugin(vendor, mod)
            self.assertEqual(mod.patch_vendor(vendor), "patched")
            runner_path = vendor / RUNNER_REL
            text = runner_path.read_text(encoding="utf-8")
            start = text.find("    /**\n     * @return list<string>\n     */\n    private function workvmSerialPestCommand")
            end = text.find("    private function workvmTestFileFromCoverageId")
            self.assertGreaterEqual(start, 0)
            self.assertGreater(end, start)
            stripped = (
                text[:start]
                + "        $pest = $this->originalArguments[0] ?? 'vendor/bin/pest';\n"
                + text[end:]
            )
            stripped = stripped.replace(
                "command: $this->workvmSerialPestCommand($file),",
                "command: [$pest, '--compact', $file],",
                1,
            )
            runner_path.write_text(stripped, encoding="utf-8")
            self.assertNotIn("function workvmSerialPestCommand", stripped)
            self.assertEqual(mod.patch_vendor(vendor), "patched")
            upgraded = runner_path.read_text(encoding="utf-8")
            self.assertIn("function workvmSerialPestCommand", upgraded)
            self.assertIn("command: $this->workvmSerialPestCommand($file),", upgraded)

    def test_upgrades_measurement_timeout_hack(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as tmp:
            vendor = Path(tmp) / "vendor"
            _write_stock_plugin(vendor, mod)
            mutation_path = vendor / MUTATION_TEST_REL
            mutation_path.write_text(
                mutation_path.read_text(encoding="utf-8").replace(
                    mod.STOCK_TIMEOUT_METHOD, mod.MEASUREMENT_TIMEOUT_METHOD, 1
                ),
                encoding="utf-8",
            )
            self.assertEqual(mod.patch_vendor(vendor), "patched")
            text = mutation_path.read_text(encoding="utf-8")
            self.assertNotIn("116.94", text)
            self.assertIn("ceil($this->serialCoveringSeconds * 1.5)", text)

    def test_missing_plugin_fails_closed(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(FileNotFoundError):
                mod.patch_vendor(Path(tmp) / "vendor")

    def test_unknown_runner_structure_fails_closed(self) -> None:
        mod = _load()
        with tempfile.TemporaryDirectory() as tmp:
            vendor = Path(tmp) / "vendor"
            _write_stock_plugin(vendor, mod)
            (vendor / RUNNER_REL).write_text("<?php\nclass MutationTestRunner {}\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                mod.patch_vendor(vendor)

    def test_cli_patches_vendor_and_rejects_missing(self) -> None:
        import subprocess

        mod = _load()
        script = Path(__file__).resolve().parent / "patch_mutate_plugin.py"
        with tempfile.TemporaryDirectory() as tmp:
            vendor = Path(tmp) / "vendor"
            _write_stock_plugin(vendor, mod)
            ok = subprocess.run(
                [sys.executable, str(script), "--vendor", str(vendor)],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertIn("workvmChangedLinesError", (vendor / RUNNER_REL).read_text(encoding="utf-8"))
            self.assertIn(
                "workvmMeasureSerialCoveringFiles",
                (vendor / RUNNER_REL).read_text(encoding="utf-8"),
            )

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
