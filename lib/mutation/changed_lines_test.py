#!/usr/bin/env python3
"""Unit tests for mutation change-set line dump."""

from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path
from types import ModuleType
from unittest.mock import patch


def _load() -> ModuleType:
    path = Path(__file__).resolve().parent / "changed_lines.py"
    spec = importlib.util.spec_from_file_location("workvm_mutation_changed_lines_testmod", path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


mod = _load()


class ChangedLinesMapTest(unittest.TestCase):
    def test_keeps_app_php_executable_lines_only(self) -> None:
        api = Path("/tmp/api-main")
        hunks = {
            "app/Services/Foo.php": {2, 3, 10},
            "tests/Feature/FooTest.php": {1, 2},
        }

        def fake_change_set_paths(_api: Path, _code: str) -> tuple[list[str], dict[str, set[int]]]:
            return list(hunks), hunks

        def fake_is_new(_api: Path, _path: str) -> bool:
            return False

        def fake_executable(_api: Path, _path: str, candidates: set[int]) -> set[int]:
            return {n for n in candidates if n != 2}

        with (
            patch.object(mod._cov, "change_set_paths", fake_change_set_paths),
            patch.object(mod._cov, "is_new_file", fake_is_new),
            patch.object(mod._cov, "executable_php_lines", fake_executable),
        ):
            got = mod.changed_lines_map(api, "DOP-1")

        self.assertEqual(got["app/Services/Foo.php"], [3, 10])
        self.assertNotIn("tests/Feature/FooTest.php", got)
        self.assertEqual(list(got), ["app/Services/Foo.php"])


def _git(cwd: Path, *args: str) -> str:
    import subprocess

    return subprocess.check_output(["git", "-C", str(cwd), *args], text=True).strip()


class ChangedLinesDumpTest(unittest.TestCase):
    def test_cli_writes_executable_hunks_from_the_working_tree(self) -> None:
        import json
        import subprocess
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            api = Path(tmp) / "api-main"
            api.mkdir()
            _git(api, "init", "-b", "develop")
            _git(api, "config", "user.email", "test@example.com")
            _git(api, "config", "user.name", "Test")
            foo = api / "app" / "Services" / "Foo.php"
            foo.parent.mkdir(parents=True)
            foo.write_text(
                "<?php\nnamespace App\\Services;\nclass Foo {\n"
                "    public function n(): int {\n"
                "        return 1;\n"
                "    }\n"
                "}\n",
                encoding="utf-8",
            )
            (api / "README").write_text("base\n", encoding="utf-8")
            _git(api, "add", "README", "app/Services/Foo.php")
            _git(api, "commit", "-m", "chore: base")
            foo.write_text(
                "<?php\nnamespace App\\Services;\nclass Foo {\n"
                "    public function n(): int {\n"
                "        // covered later\n"
                "        return 2;\n"
                "    }\n"
                "}\n",
                encoding="utf-8",
            )
            out = Path(tmp) / "changed-lines.json"
            subprocess.check_call(
                [
                    sys.executable,
                    str(Path(__file__).resolve().parent / "changed_lines.py"),
                    "--api-main",
                    str(api),
                    "--code",
                    "DOP-1",
                    "--out",
                    str(out),
                ]
            )
            payload = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(payload["app/Services/Foo.php"], [6])


class MutationBinChangedLinesWireTest(unittest.TestCase):
    def test_mutation_bin_dumps_json_and_passes_env_on_every_mutate_path(self) -> None:
        text = (Path(__file__).resolve().parents[2] / "bin" / "workvm-host-card-mutation").read_text(
            encoding="utf-8"
        )
        self.assertIn("lib/mutation/changed_lines.py", text)
        self.assertIn("changed-lines.json", text)
        self.assertIn('changed_lines_sb=".workvm-changed-lines.json"', text)
        self.assertGreaterEqual(text.count("WORKVM_MUTATION_CHANGED_LINES"), 3)
        packed = text.split("workvm_mutation_run_packed_on_sandbox()", 1)[1].split(
            "export -f workvm_mutation_run_classes_on_sandbox", 1
        )[0]
        self.assertIn("WORKVM_MUTATION_CHANGED_LINES", packed)
        self.assertIn("workvm_mutation_install_changed_lines", packed)
        self.assertIn("$changed_lines_sb", packed)
        classes = text.split("workvm_mutation_run_classes_on_sandbox()", 1)[1].split(
            "workvm_mutation_run_packed_on_sandbox()", 1
        )[0]
        self.assertIn("WORKVM_MUTATION_CHANGED_LINES", classes)
        self.assertIn("workvm_mutation_install_changed_lines", classes)
        self.assertIn("$changed_lines_sb", classes)
        host = text.split("# --- serial no host-card", 1)[1]
        self.assertIn("WORKVM_MUTATION_CHANGED_LINES", host)
        self.assertIn("$changed_lines_sb", host)

    def test_mutation_bin_aborts_when_changed_lines_json_is_invalid(self) -> None:
        text = (Path(__file__).resolve().parents[2] / "bin" / "workvm-host-card-mutation").read_text(
            encoding="utf-8"
        )
        self.assertIn("changed_lines.py", text)
        self.assertIn("--check", text)
        self.assertIn("changed-lines JSON inválido", text)

    def test_mutation_bin_all_skips_card_line_filter(self) -> None:
        text = (Path(__file__).resolve().parents[2] / "bin" / "workvm-host-card-mutation").read_text(
            encoding="utf-8"
        )
        self.assertIn("changed_lines_filter", text)
        self.assertIn("changed-lines skip", text)

        dump = text.split("# Linhas do change-set", 1)[1].split("# Default = 1 sandbox", 1)[0]
        self.assertIn("changed_lines_filter", dump)
        self.assertIn("CHANGED_LINES_PY", dump)
        self.assertIn("WORKVM_MEASURE_ALL", dump)

        install = text.split("workvm_mutation_install_changed_lines()", 1)[1].split(
            "# Copia stdout/stderr", 1
        )[0]
        self.assertIn("changed_lines_filter", install)

        packed = text.split("workvm_mutation_run_packed_on_sandbox()", 1)[1].split(
            "export -f workvm_mutation_run_classes_on_sandbox", 1
        )[0]
        self.assertIn("changed_lines_filter", packed)
        self.assertIn("WORKVM_MUTATION_CHANGED_LINES", packed)

        classes = text.split("workvm_mutation_run_classes_on_sandbox()", 1)[1].split(
            "workvm_mutation_run_packed_on_sandbox()", 1
        )[0]
        self.assertIn("changed_lines_filter", classes)
        self.assertIn("WORKVM_MUTATION_CHANGED_LINES", classes)

        host = text.split("# --- serial no host-card", 1)[1]
        self.assertIn("changed_lines_filter", host)
        self.assertIn("WORKVM_MUTATION_CHANGED_LINES", host)


class ChangedLinesCheckTest(unittest.TestCase):
    def test_check_accepts_path_to_line_map(self) -> None:
        import json
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "ok.json"
            path.write_text(json.dumps({"app/Services/Foo.php": [6, 10]}) + "\n", encoding="utf-8")
            mod.validate_changed_lines_file(path)

    def test_check_rejects_missing_invalid_and_non_map(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "missing.json"
            with self.assertRaises(ValueError):
                mod.validate_changed_lines_file(missing)

            bad = Path(tmp) / "bad.json"
            bad.write_text("{", encoding="utf-8")
            with self.assertRaises(ValueError):
                mod.validate_changed_lines_file(bad)

            listed = Path(tmp) / "list.json"
            listed.write_text("[1, 2]\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                mod.validate_changed_lines_file(listed)

            wrong = Path(tmp) / "wrong.json"
            wrong.write_text('{"app/Foo.php": "6"}\n', encoding="utf-8")
            with self.assertRaises(ValueError):
                mod.validate_changed_lines_file(wrong)


if __name__ == "__main__":
    unittest.main()
