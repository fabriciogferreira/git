#!/usr/bin/env python3
"""Unit tests for ephemeral Coverage phpunit.xml (suite + narrow source)."""

from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType


def _load() -> ModuleType:
    path = Path(__file__).resolve().parent / "phpunit_temp.py"
    spec = importlib.util.spec_from_file_location("workvm_coverage_phpunit_temp_testmod", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


mod = _load()

SAMPLE = """<?xml version="1.0" encoding="UTF-8"?>
<phpunit bootstrap="vendor/autoload.php" colors="true">
    <testsuites>
        <testsuite name="Feature">
            <directory>tests/Feature</directory>
        </testsuite>
    </testsuites>
    <source>
        <include>
            <directory>app</directory>
        </include>
    </source>
</phpunit>
"""


class WriteCoveragePhpunitTest(unittest.TestCase):
    def test_injects_suite_and_narrows_source_to_app_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "phpunit.xml"
            dest = root / ".workvm-coverage-phpunit.xml"
            src.write_text(SAMPLE, encoding="utf-8")
            mod.write_coverage_phpunit(
                src,
                dest,
                ["tests/Feature/FooTest.php", "tests/Feature/BarTest.php"],
                ["app/Services/Foo.php", "app/Mcp/Tools/Bar.php", "README.md"],
            )
            text = dest.read_text(encoding="utf-8")
            self.assertIn('name="workvm-coverage"', text)
            self.assertIn("<file>tests/Feature/FooTest.php</file>", text)
            self.assertIn("<file>tests/Feature/BarTest.php</file>", text)
            self.assertIn("<file>app/Services/Foo.php</file>", text)
            self.assertIn("<file>app/Mcp/Tools/Bar.php</file>", text)
            self.assertNotIn("<directory>app</directory>", text)
            self.assertNotIn("README.md", text)

    def test_full_source_keeps_app_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "phpunit.xml"
            dest = root / "out.xml"
            src.write_text(SAMPLE, encoding="utf-8")
            mod.write_coverage_phpunit(
                src,
                dest,
                ["tests/Feature/FooTest.php"],
                ["app/Services/Foo.php"],
                full_source=True,
            )
            text = dest.read_text(encoding="utf-8")
            self.assertIn("<directory>app</directory>", text)
            self.assertNotIn("<file>app/Services/Foo.php</file>", text)

    def test_empty_apps_keeps_full_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "phpunit.xml"
            dest = root / "out.xml"
            src.write_text(SAMPLE, encoding="utf-8")
            mod.write_coverage_phpunit(src, dest, ["tests/Feature/FooTest.php"], [])
            self.assertIn("<directory>app</directory>", dest.read_text(encoding="utf-8"))

    def test_narrow_source_includes_covers_targets_from_via(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "phpunit.xml"
            dest = root / "out.xml"
            src.write_text(SAMPLE, encoding="utf-8")
            via = root / "tests/Feature/FooTest.php"
            via.parent.mkdir(parents=True)
            via.write_text(
                "<?php\n"
                "use App\\Http\\Controllers\\FooController;\n"
                "use App\\Services\\FooService;\n"
                "covers(FooController::class, FooService::class);\n",
                encoding="utf-8",
            )
            controller = root / "app/Http/Controllers/FooController.php"
            service = root / "app/Services/FooService.php"
            controller.parent.mkdir(parents=True)
            service.parent.mkdir(parents=True)
            controller.write_text("<?php\n", encoding="utf-8")
            service.write_text("<?php\n", encoding="utf-8")
            request = root / "app/Http/Requests/FooRequest.php"
            request.parent.mkdir(parents=True)
            request.write_text("<?php\n", encoding="utf-8")
            mod.write_coverage_phpunit(
                src,
                dest,
                ["tests/Feature/FooTest.php"],
                ["app/Http/Requests/FooRequest.php"],
            )
            text = dest.read_text(encoding="utf-8")
            self.assertIn("<file>app/Http/Requests/FooRequest.php</file>", text)
            self.assertIn("<file>app/Http/Controllers/FooController.php</file>", text)
            self.assertIn("<file>app/Services/FooService.php</file>", text)


if __name__ == "__main__":
    unittest.main()
