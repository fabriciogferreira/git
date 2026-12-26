#!/usr/bin/env python3
"""Regression: merged-tip change-set when HEAD is still the feature tip."""

# Also: WORKVM_MEASURE_ALL temporary full-tree escape hatch.

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType


def _load_score() -> ModuleType:
    path = Path(__file__).resolve().parent / "score.py"
    spec = importlib.util.spec_from_file_location("workvm_coverage_score_testmod", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


score = _load_score()


def _git(cwd: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(cwd), *args], text=True
    ).strip()


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class MergeBaseRefTest(unittest.TestCase):
    def test_prefers_origin_develop_over_stale_local(self) -> None:
        """Local develop behind origin/develop must not win the base ref."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _git(repo, "init", "-b", "develop")
            _git(repo, "config", "user.email", "test@example.com")
            _git(repo, "config", "user.name", "Test")

            _write(repo / "README", "base\n")
            _git(repo, "add", "README")
            _git(repo, "commit", "-m", "chore: base")
            stale = _git(repo, "rev-parse", "HEAD")

            _git(repo, "checkout", "-b", "feature/DOP-1306-test")
            _write(repo / "app" / "A.php", "<?php\n")
            _git(repo, "add", "app")
            _git(repo, "commit", "-m", "feat: card")

            # origin/develop = stale tip + an unrelated file (local develop stays stale).
            _git(repo, "checkout", stale)
            _git(repo, "checkout", "-B", "remote-develop")
            _write(repo / "app" / "Other.php", "<?php\n// other PR\n")
            _git(repo, "add", "app/Other.php")
            _git(repo, "commit", "-m", "feat: other on develop")
            remote_tip = _git(repo, "rev-parse", "HEAD")

            _git(repo, "update-ref", "refs/remotes/origin/develop", remote_tip)
            _git(repo, "update-ref", "refs/heads/develop", stale)
            _git(repo, "checkout", "feature/DOP-1306-test")

            self.assertEqual(score.git_merge_base_ref(repo), "origin/develop")

            # Stale local develop...HEAD would include Other.php; origin must not.
            paths_stale, _ = score.change_set_paths(repo, "DOP-1306")
            # Still on unrebased feature: only A.php vs origin/develop merge-base (stale).
            self.assertIn("app/A.php", paths_stale)

            _git(repo, "rebase", "origin/develop")
            paths, _ = score.change_set_paths(repo, "DOP-1306")
            self.assertIn("app/A.php", paths)
            self.assertNotIn("app/Other.php", paths)

            # Contrast: forcing local develop as base would inflate the set.
            _git(repo, "update-ref", "refs/remotes/origin/develop", stale)
            inflated, _ = score.change_set_paths(repo, "DOP-1306")
            self.assertIn("app/Other.php", inflated)


class MergedTipChangeSetTest(unittest.TestCase):
    def test_feature_tip_after_merge_still_sees_backend(self) -> None:
        """PR merged on develop; card checkout stays on feature tip (ancestor)."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _git(repo, "init", "-b", "develop")
            _git(repo, "config", "user.email", "test@example.com")
            _git(repo, "config", "user.name", "Test")

            _write(repo / "README", "base\n")
            _git(repo, "add", "README")
            _git(repo, "commit", "-m", "chore: base")

            _git(repo, "checkout", "-b", "bugfix/DOP-9999-billing")
            _write(
                repo / "app" / "Services" / "Billing" / "Pay.php",
                "<?php\nnamespace App\\Services\\Billing;\nclass Pay {}\n",
            )
            _write(
                repo / "tests" / "Feature" / "Billing" / "PayTest.php",
                "<?php\nit('pays', function () {});\n",
            )
            _git(repo, "add", "app", "tests")
            _git(repo, "commit", "-m", "fix(billing): DOP-9999 answer slug")
            feature = _git(repo, "rev-parse", "HEAD")

            _git(repo, "checkout", "develop")
            _git(
                repo,
                "merge",
                "--no-ff",
                "bugfix/DOP-9999-billing",
                "-m",
                "Merge pull request #1 from olie-ai/bugfix/DOP-9999-billing",
            )

            # Card Open leaves the feature tip checked out (ancestor of the merge).
            _git(repo, "checkout", feature)

            paths, _hunks = score.change_set_paths(repo, "DOP-9999")
            self.assertIn("app/Services/Billing/Pay.php", paths)
            self.assertIn("tests/Feature/Billing/PayTest.php", paths)

    def test_project_code_on_main_does_not_grep_historical_merges(self) -> None:
        """Opbed `--code opbed` must not pull `Merge branch 'opbed-178-…'`."""
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _git(repo, "init", "-b", "main")
            _git(repo, "config", "user.email", "test@example.com")
            _git(repo, "config", "user.name", "Test")

            _write(repo / "README", "base\n")
            _write(repo / "app" / "Models" / "User.php", "<?php\nclass User {}\n")
            _git(repo, "add", ".")
            _git(repo, "commit", "-m", "chore: base")

            _git(repo, "checkout", "-b", "opbed-178-adaptar-controllers")
            _write(
                repo / "app" / "Http" / "Controllers" / "Controller.php",
                "<?php\nclass Controller {}\n",
            )
            _git(repo, "add", "app")
            _git(repo, "commit", "-m", "feat: historical controllers")
            _git(repo, "checkout", "main")
            _git(
                repo,
                "merge",
                "--no-ff",
                "opbed-178-adaptar-controllers",
                "-m",
                "Merge branch 'opbed-178-adaptar-todas-controllers-para-api-resource'",
            )
            origin = _git(repo, "rev-parse", "HEAD")
            _git(repo, "update-ref", "refs/remotes/origin/main", origin)

            _write(
                repo / "app" / "Support" / "DemoUserConfig.php",
                "<?php\nclass DemoUserConfig {}\n",
            )
            _write(
                repo / "app" / "Http" / "Requests" / "UserUpdateRequest.php",
                "<?php\nclass UserUpdateRequest {}\n",
            )

            paths, _hunks = score.change_set_paths(repo, "opbed")
            self.assertIn("app/Support/DemoUserConfig.php", paths)
            self.assertIn("app/Http/Requests/UserUpdateRequest.php", paths)
            self.assertNotIn("app/Http/Controllers/Controller.php", paths)
            self.assertNotIn("app/Models/User.php", paths)


class ViaCallerFallbackTest(unittest.TestCase):
    def test_support_class_maps_via_seeder_named_test(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _write(
                repo / "app" / "Support" / "DemoUserConfig.php",
                "<?php\nnamespace App\\Support;\nclass DemoUserConfig {}\n",
            )
            _write(
                repo / "database" / "seeders" / "UserSeeder.php",
                "<?php\nuse App\\Support\\DemoUserConfig;\nclass UserSeeder {}\n",
            )
            _write(
                repo / "tests" / "Feature" / "User" / "UserSeederConfigTest.php",
                "<?php\nit('seeds', function () { getUser(); });\n",
            )
            mapping = score.map_via_tests(
                repo,
                ["app/Support/DemoUserConfig.php"],
                ["tests/Feature/User/UserSeederConfigTest.php"],
            )
            self.assertEqual(
                mapping["app/Support/DemoUserConfig.php"],
                ["tests/Feature/User/UserSeederConfigTest.php"],
            )


class EmptySuiteMeasurementTest(unittest.TestCase):
    def test_pest_suite_empty_detects_no_tests_found(self) -> None:
        self.assertTrue(score.pest_suite_empty("\n   INFO  No tests found.\n"))
        self.assertTrue(score.pest_suite_empty("# suite_empty=1\n# exit=2\n"))
        self.assertFalse(score.pest_suite_empty("Tests: 3 passed\n# exit=0\n"))

    def test_empty_suite_clover_is_not_a_measurement(self) -> None:
        xml = """<?xml version="1.0"?>
<coverage generated="1">
  <project>
    <file name="/var/www/html/app/Services/Foo.php">
      <metrics statements="4" coveredstatements="0"/>
      <line num="10" type="stmt" count="0"/>
    </file>
  </project>
</coverage>
"""
        log = (
            "\n   INFO  No tests found.\n\n"
            "  Duration: 0.24s\n\n"
            "Parallel: 23 processes\n\n"
            "# clover=batch-0.clover.xml\n"
            "# exit=1 job=x sandbox=cov-dop-1142-0\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            clover = root / "batch-0.clover.xml"
            clover.write_text(xml, encoding="utf-8")
            (root / "batch-0.log").write_text(log, encoding="utf-8")
            self.assertTrue(score.clover_report_measured(clover))
            self.assertFalse(score.batch_coverage_measured(log, clover_path=clover))
            err = score.measurement_error(
                {"batches": [{"via_tests": ["tests/Feature/FooTest.php"]}]},
                root,
            )
            self.assertIsNotNone(err)
            assert err is not None
            self.assertIn("suite vazia", err)


class CloverCoverageParseTest(unittest.TestCase):
    def test_parse_clover_maps_paths_pct_and_uncovered_stmts(self) -> None:
        xml = """<?xml version="1.0"?>
<coverage generated="1">
  <project>
    <file name="/var/www/html/app/Services/Foo.php">
      <metrics statements="4" coveredstatements="2" elements="4" coveredelements="2"/>
      <line num="10" type="stmt" count="1"/>
      <line num="11" type="stmt" count="0"/>
      <line num="12" type="method" name="bar" count="0"/>
      <line num="20" type="stmt" count="0"/>
      <line num="21" type="stmt" count="1"/>
    </file>
  </project>
</coverage>
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "batch-0.clover.xml"
            path.write_text(xml, encoding="utf-8")
            cov = score.parse_clover_coverage(path)
            row = score.lookup_coverage(cov, "app/Services/Foo.php", "App\\Services\\Foo")
            self.assertIsNotNone(row)
            assert row is not None
            self.assertEqual(row["file_raw_pct"], 50.0)
            self.assertEqual(row["uncovered_lines"], [11, 20])
            self.assertTrue(score.clover_report_measured(path))
            self.assertTrue(score.batch_coverage_measured("", clover_path=path))

    def test_batch_prefers_clover_over_empty_text(self) -> None:
        xml = """<?xml version="1.0"?>
<coverage generated="1">
  <project>
    <file name="/var/www/html/app/A.php">
      <metrics statements="1" coveredstatements="1"/>
      <line num="1" type="stmt" count="1"/>
    </file>
  </project>
</coverage>
"""
        with tempfile.TemporaryDirectory() as tmp:
            clover = Path(tmp) / "x.clover.xml"
            clover.write_text(xml, encoding="utf-8")
            cov = score.parse_batch_coverage("no Total here\n", clover_path=clover)
            self.assertIn("app/A.php", cov)
            self.assertEqual(cov["app/A.php"]["file_raw_pct"], 100.0)


class MeasureAllTest(unittest.TestCase):
    def test_measure_all_lists_every_app_and_test(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _write(repo / "app/Models/User.php", "<?php\nclass User {}\n")
            _write(repo / "app/Http/X.php", "<?php\necho 1;\necho 2;\n")
            _write(repo / "tests/Feature/UserTest.php", "<?php\n")
            _write(repo / "tests/Unit/SkipMe.php", "<?php\n")  # not *Test.php
            paths, hunks = score.change_set_paths_all(repo)
            self.assertEqual(
                paths,
                [
                    "app/Http/X.php",
                    "app/Models/User.php",
                    "tests/Feature/UserTest.php",
                ],
            )
            self.assertEqual(hunks["app/Http/X.php"], {1, 2, 3})

    def test_env_enables_measure_all(self) -> None:
        import os

        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            _git(repo, "init", "-b", "preview")
            _git(repo, "config", "user.email", "test@example.com")
            _git(repo, "config", "user.name", "Test")
            _write(repo / "app/A.php", "<?php\n")
            _git(repo, "add", ".")
            _git(repo, "commit", "-m", "init")
            os.environ["WORKVM_MEASURE_ALL"] = "1"
            try:
                paths, _ = score.change_set_paths(repo, "LCV-12")
            finally:
                os.environ.pop("WORKVM_MEASURE_ALL", None)
            self.assertIn("app/A.php", paths)


class ViaPackCountTest(unittest.TestCase):
    def test_default_is_one(self) -> None:
        import os

        os.environ.pop("WORKVM_COVERAGE_VIA_PACKS", None)
        self.assertEqual(score.via_pack_count(), 1)

    def test_zero_keeps_legacy_per_via_set(self) -> None:
        import os

        os.environ["WORKVM_COVERAGE_VIA_PACKS"] = "0"
        try:
            self.assertEqual(score.via_pack_count(), 0)
        finally:
            os.environ.pop("WORKVM_COVERAGE_VIA_PACKS", None)

    def test_explicit_two(self) -> None:
        import os

        os.environ["WORKVM_COVERAGE_VIA_PACKS"] = "2"
        try:
            self.assertEqual(score.via_pack_count(), 2)
        finally:
            os.environ.pop("WORKVM_COVERAGE_VIA_PACKS", None)


if __name__ == "__main__":
    unittest.main()
