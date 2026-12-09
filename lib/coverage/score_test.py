#!/usr/bin/env python3
"""Regression: merged-tip change-set when HEAD is still the feature tip."""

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


if __name__ == "__main__":
    unittest.main()
