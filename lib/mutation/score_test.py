#!/usr/bin/env python3
"""Mutation score without a pre-mutate baseline.

Pest --mutate already runs the suite and refuses to mutate on exit != 0.
The scorer must treat a red/incomplete packed run as blocked, never pass.
"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]
MUT_SCORE = ROOT / "lib" / "mutation" / "score.py"
MUT_BIN = ROOT / "bin" / "workvm-host-card-mutation"
SHA_BIN = ROOT / "bin" / "workvm-ledger-sha.sh"


def _load(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


mut = _load("workvm_mutation_score_test", MUT_SCORE)


def _git(cwd: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(cwd), *args], text=True).strip()


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _init_repo(repo: Path) -> None:
    _git(repo, "init", "-b", "develop")
    _git(repo, "config", "user.email", "test@example.com")
    _git(repo, "config", "user.name", "Test")
    _write(repo / "README", "base\n")
    _git(repo, "add", "README")
    _git(repo, "commit", "-m", "chore: base")


PACKED_RED = """
  ...............⨯⨯
  Tests:    16 failed, 232 passed (1019 assertions)
  Duration: 7.58s
  Parallel: 18 processes

# exit=2 job=20261220T183135-287746 sandbox=mut-dop-1291-0 pack=1
"""

PACKED_GREEN_CLEAN = """
  Tests:    248 passed (1171 assertions)
  Duration: 7.93s
  Parallel: 18 processes

  2624 Mutations for 35 Files created
  Mutations: 0 untested, 0 timeout, 2624 tested
  Score:     100.00%
  Duration:  317.83s
  Parallel:  18 processes

# exit=0 job=ok sandbox=mut-dop-1291-0 pack=1
"""

PACKED_GREEN_UNTESTED = """
  Tests:    248 passed (1171 assertions)

  10 Mutations for 1 Files created
   UNTESTED  app/Foo.php > Line 12: TrueToFalse - ID: aabbccddeeff0011
  Mutations: 1 untested, 0 timeout, 9 tested
  Score:     90.00%

# exit=0 job=ok sandbox=mut-dop-1291-0 pack=1
"""

PACKED_INFRA = """
sandbox mut-dop-1291-0: job run sem id (compose/up/before_job falhou; ver subnet pool / testing-db-cache)
# exit=1 job= sandbox=mut-dop-1291-0 pack=1
"""

PACKED_INCOMPLETE = """
  Tests:    248 passed (1171 assertions)
  Duration: 7.93s

# exit=0 job=ok sandbox=mut-dop-1291-0 pack=1
"""

PACKED_INJECT_ABORT = """
pack inject incompleto (PHPUnit/órfãs); no --class fallback
# exit=1 pack=1
"""

PACKED_TIMEOUT = """
  Tests:    248 passed (1171 assertions)
  Duration: 7.93s

  10 Mutations for 1 Files created
  timeout no mutante aabbccddeeff0011; abortando mutation.
  Mutations: 1 timeout, 4 tested
  Score:     50.00%

# exit=1 job=ok sandbox=mut-dop-1291-0 pack=1
"""


class MutationScoreWithoutBaselineTest(unittest.TestCase):
    def _repo(self, tmp: Path) -> Path:
        repo = tmp / "api"
        repo.mkdir()
        _init_repo(repo)
        _write(
            repo / "app" / "Foo.php",
            "<?php\nnamespace App;\nclass Foo { public function n(): int { return 1; } }\n",
        )
        _write(
            repo / "tests" / "Feature" / "FooTest.php",
            "<?php\nuse App\\Foo;\nit('foo', fn () => expect(true)->toBeTrue());\n",
        )
        _git(repo, "add", "app/Foo.php", "tests/Feature/FooTest.php")
        _git(repo, "commit", "-m", "feat: foo")
        return repo

    def _plan(self, repo: Path) -> dict:
        sha = subprocess.check_output(
            [str(SHA_BIN), str(repo), "tests/Feature/FooTest.php", "app/Foo.php"],
            text=True,
        ).strip()
        return {
            "api_main": str(repo),
            "code": "DOP-1291",
            "tests": ["tests/Feature/FooTest.php"],
            "app_files": ["app/Foo.php"],
            "skipped_sha": [],
            "remaining": [
                {
                    "file": "tests/Feature/FooTest.php",
                    "sha": f"sha:{sha}",
                    "classes": [
                        {
                            "fqcn": "App\\Foo",
                            "path": "app/Foo.php",
                            "hunks": [3],
                            "new_file": True,
                        }
                    ],
                }
            ],
        }

    def _artifact(
        self,
        tmp: Path,
        packed: str,
        *,
        update_ledger: bool = False,
        fanout: bool = True,
    ):
        repo = self._repo(tmp)
        plan = self._plan(repo)
        run_dir = tmp / "run"
        mutate = run_dir / "mutate"
        mutate.mkdir(parents=True)
        _write(mutate / "packed.log", packed)
        if fanout:
            safe = "tests_Feature_FooTest.php"
            _write(
                mutate / safe / "App_Foo.log",
                "# packed_mutation reused_for via=tests/Feature/FooTest.php class=App\\Foo\n"
                + packed,
            )
        ledger = tmp / "mutation-ledger.md"
        _write(
            ledger,
            "# Mutation ledger (machine)\n\n| Test file | Result | Notes |\n| --- | --- | --- |\n",
        )
        out_dir = tmp / "out"
        art = mut.write_artifact(
            project="olie",
            code="DOP-1291",
            api_main=repo,
            ledger_path=ledger,
            plan=plan,
            run_dir=run_dir,
            out_dir=out_dir,
            update_ledger=update_ledger,
        )
        return art, ledger

    def test_red_packed_suite_is_blocked_not_pass(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            art, ledger = self._artifact(Path(raw), PACKED_RED, update_ledger=True)
            self.assertEqual(art.status, "needs_work")
            self.assertEqual(art.summary["blocked"], 1)
            self.assertEqual(art.summary["passed"], 0)
            self.assertEqual(art.files[0]["status"], "blocked")
            self.assertIn("red", art.files[0]["notes"])
            self.assertNotIn("`100%`", ledger.read_text(encoding="utf-8"))

    def test_green_packed_without_untested_passes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            art, _ledger = self._artifact(Path(raw), PACKED_GREEN_CLEAN)
            self.assertEqual(art.status, "pass")
            self.assertEqual(art.files[0]["status"], "pass")
            self.assertEqual(art.files[0]["result"], "100%")

    def test_in_scope_untested_fails(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            art, _ledger = self._artifact(Path(raw), PACKED_GREEN_UNTESTED)
            self.assertEqual(art.status, "needs_work")
            self.assertEqual(art.files[0]["status"], "fail")
            self.assertEqual(art.files[0]["in_scope_untested"][0]["id"], "aabbccddeeff0011")

    def test_infra_packed_log_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            art, _ledger = self._artifact(Path(raw), PACKED_INFRA)
            self.assertEqual(art.files[0]["status"], "blocked")
            self.assertIn("infra", art.files[0]["notes"])

    def test_passed_suite_without_mutations_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            art, _ledger = self._artifact(Path(raw), PACKED_INCOMPLETE)
            self.assertEqual(art.files[0]["status"], "blocked")

    def test_timeout_packed_log_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            art, ledger = self._artifact(Path(raw), PACKED_TIMEOUT, update_ledger=True)
            self.assertEqual(art.status, "needs_work")
            self.assertEqual(art.summary["blocked"], 1)
            self.assertEqual(art.files[0]["status"], "blocked")
            self.assertIn("timeout", art.files[0]["notes"])
            self.assertNotIn("`100%`", ledger.read_text(encoding="utf-8"))

    def test_inject_abort_packed_log_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            art, _ledger = self._artifact(Path(raw), PACKED_INJECT_ABORT)
            self.assertEqual(art.status, "needs_work")
            self.assertEqual(art.files[0]["status"], "blocked")
            self.assertIn("aborted", art.files[0]["notes"])
            self.assertNotEqual(art.status, "pass")

    def test_missing_packed_and_mutate_logs_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            repo = self._repo(tmp)
            plan = self._plan(repo)
            run_dir = tmp / "run"
            (run_dir / "mutate").mkdir(parents=True)
            art = mut.write_artifact(
                project="olie",
                code="DOP-1291",
                api_main=repo,
                ledger_path=tmp / "ledger.md",
                plan=plan,
                run_dir=run_dir,
                out_dir=tmp / "out",
                update_ledger=False,
            )
            self.assertEqual(art.files[0]["status"], "blocked")
            self.assertEqual(art.status, "needs_work")

    def test_class_mutate_log_without_packed_passes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            repo = self._repo(tmp)
            plan = self._plan(repo)
            run_dir = tmp / "run"
            _write(
                run_dir / "mutate" / "tests_Feature_FooTest.php" / "App_Foo.log",
                PACKED_GREEN_CLEAN,
            )
            art = mut.write_artifact(
                project="olie",
                code="DOP-1291",
                api_main=repo,
                ledger_path=tmp / "ledger.md",
                plan=plan,
                run_dir=run_dir,
                out_dir=tmp / "out",
                update_ledger=False,
            )
            self.assertEqual(art.status, "pass")
            self.assertEqual(art.files[0]["result"], "100%")

    def test_incomplete_packed_stays_blocked_even_with_class_logs(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            repo = self._repo(tmp)
            plan = self._plan(repo)
            run_dir = tmp / "run"
            mutate = run_dir / "mutate"
            _write(mutate / "packed.log", PACKED_INCOMPLETE)
            _write(
                mutate / "tests_Feature_FooTest.php" / "App_Foo.log",
                PACKED_GREEN_CLEAN,
            )
            art = mut.write_artifact(
                project="olie",
                code="DOP-1291",
                api_main=repo,
                ledger_path=tmp / "ledger.md",
                plan=plan,
                run_dir=run_dir,
                out_dir=tmp / "out",
                update_ledger=False,
            )
            self.assertEqual(art.status, "needs_work")
            self.assertEqual(art.files[0]["status"], "blocked")
            self.assertIn("incomplete", art.files[0]["notes"])

    def test_class_mutate_log_red_without_packed_is_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            tmp = Path(raw)
            repo = self._repo(tmp)
            plan = self._plan(repo)
            run_dir = tmp / "run"
            _write(
                run_dir / "mutate" / "tests_Feature_FooTest.php" / "App_Foo.log",
                PACKED_RED,
            )
            art = mut.write_artifact(
                project="olie",
                code="DOP-1291",
                api_main=repo,
                ledger_path=tmp / "ledger.md",
                plan=plan,
                run_dir=run_dir,
                out_dir=tmp / "out",
                update_ledger=False,
            )
            self.assertEqual(art.files[0]["status"], "blocked")
            self.assertEqual(art.status, "needs_work")

    def test_mutation_bin_has_no_baseline_step(self) -> None:
        text = MUT_BIN.read_text(encoding="utf-8")
        self.assertNotIn("workvm_mutation_run_baseline_on_sandbox", text)
        self.assertNotIn("baseline [$sid]", text)
        self.assertNotIn("ok.safes", text)
        self.assertIn("pack mutate", text)
        self.assertIn("inject incompleto (PHPUnit/órfãs)", text)
        self.assertIn('return "$mrc"', text)
        self.assertIn("pack falhou — sem fallback --class", text)
        self.assertNotIn("fallback 1 --class/run", text)
        self.assertNotIn('rm -f "$run_dir/mutate/packed.log"', text)


if __name__ == "__main__":
    unittest.main()
