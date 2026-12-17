#!/usr/bin/env python3
"""Unit tests for sandbox mutates() inject / fan-out."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType


def _load() -> ModuleType:
    path = Path(__file__).resolve().parent / "mutates_inject.py"
    spec = importlib.util.spec_from_file_location("workvm_mutates_inject_testmod", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


mod = _load()

SAMPLE_TEST = """<?php

use App\\Models\\User;

beforeEach(function () {
  // setup
});

it('works', function () {
  expect(true)->toBeTrue();
});
"""


class MutatesInjectTest(unittest.TestCase):
    def test_inject_adds_use_and_mutates_block(self) -> None:
        out = mod.inject_pack_block(
            SAMPLE_TEST,
            ["App\\Services\\Foo", "App\\Jobs\\Bar"],
        )
        self.assertIn("use App\\Services\\Foo;", out)
        self.assertIn("use App\\Jobs\\Bar;", out)
        self.assertIn(mod.BEGIN, out)
        self.assertIn("mutates(Foo::class);", out)
        self.assertIn("mutates(Bar::class);", out)
        self.assertIn(mod.END, out)
        # idempotent
        out2 = mod.inject_pack_block(out, ["App\\Services\\Foo"])
        self.assertEqual(out2.count(mod.BEGIN), 1)
        self.assertIn("mutates(Foo::class);", out2)
        self.assertNotIn("mutates(Bar::class);", out2)

    def test_strip_removes_block(self) -> None:
        out = mod.inject_pack_block(SAMPLE_TEST, ["App\\Services\\Foo"])
        stripped = mod.strip_pack_block(out)
        self.assertNotIn(mod.BEGIN, stripped)
        self.assertNotIn("mutates(Foo::class);", stripped)

    def test_primary_via_picks_largest(self) -> None:
        jobs = [
            {
                "test": "tests/Feature/SmallTest.php",
                "safe": "small",
                "bytes": 10,
                "classes": ["App\\Services\\Foo"],
            },
            {
                "test": "tests/Feature/BigTest.php",
                "safe": "big",
                "bytes": 100,
                "classes": ["App\\Services\\Foo", "App\\Jobs\\Bar"],
            },
        ]
        m = mod.primary_via_for_classes(jobs)
        self.assertEqual(m["tests/Feature/BigTest.php"], ["App\\Jobs\\Bar", "App\\Services\\Foo"])
        self.assertNotIn("tests/Feature/SmallTest.php", m)

    def test_apply_and_fanout(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "api"
            via = "tests/Feature/FooTest.php"
            path = repo / via
            path.parent.mkdir(parents=True)
            path.write_text(SAMPLE_TEST, encoding="utf-8")
            jobs = [
                {
                    "test": via,
                    "safe": "tests_Feature_FooTest_php",
                    "bytes": 50,
                    "classes": ["App\\Services\\Foo"],
                }
            ]
            written = mod.apply_jobs_to_repo(repo, jobs)
            self.assertEqual(written[via], ["App\\Services\\Foo"])
            self.assertIn("mutates(Foo::class);", path.read_text(encoding="utf-8"))

            run_dir = root / "run"
            packed = root / "packed.log"
            packed.write_text("Score: 100.00%\n1 Mutations for 1 Files created\n", encoding="utf-8")
            mod.fanout_packed_log(packed, run_dir, jobs)
            mlog = run_dir / "mutate" / "tests_Feature_FooTest_php" / "App_Services_Foo.log"
            self.assertTrue(mlog.is_file())
            self.assertIn("Mutations for 1 Files", mlog.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
