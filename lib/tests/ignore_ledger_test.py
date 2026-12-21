#!/usr/bin/env python3
"""--ignore-ledger: Coverage/Mutation plan and score as a first run."""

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
SHA_BIN = ROOT / "bin" / "workvm-ledger-sha.sh"
COV_SCORE = ROOT / "lib" / "coverage" / "score.py"
MUT_SCORE = ROOT / "lib" / "mutation" / "score.py"
COV_BIN = ROOT / "bin" / "workvm-host-card-coverage"
MUT_BIN = ROOT / "bin" / "workvm-host-card-mutation"


def _load(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


cov = _load("workvm_ignore_ledger_cov", COV_SCORE)
mut = _load("workvm_ignore_ledger_mut", MUT_SCORE)


def _git(cwd: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(cwd), *args], text=True).strip()


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha(repo: Path, *paths: str) -> str:
    return subprocess.check_output([str(SHA_BIN), str(repo), *paths], text=True).strip()


def _init_repo(repo: Path) -> None:
    _git(repo, "init", "-b", "develop")
    _git(repo, "config", "user.email", "test@example.com")
    _git(repo, "config", "user.name", "Test")
    _write(repo / "README", "base\n")
    _git(repo, "add", "README")
    _git(repo, "commit", "-m", "chore: base")


def _big_php(*, extra: str = "") -> str:
    lines = [
        "<?php",
        "namespace App;",
        "class Big {",
    ]
    for i in range(1, 91):
        lines.append(f"    public function n{i}(): int {{ return {i}; }}")
    if extra:
        lines.append(extra)
    lines.append("}")
    lines.append("")
    return "\n".join(lines)


class CoverageIgnoreLedgerTest(unittest.TestCase):
    def _card_repo(self, repo: Path) -> None:
        _init_repo(repo)
        _write(repo / "app" / "Big.php", _big_php())
        _write(
            repo / "tests" / "Feature" / "BigTest.php",
            "<?php\nuse App\\Big;\nclass BigTest {}\n",
        )
        _git(repo, "add", ".")
        _git(repo, "commit", "-m", "chore: seed")
        _git(repo, "checkout", "-b", "feature/DOP-1291-ignore")
        _write(repo / "app" / "Big.php", _big_php(extra="    public function extra(): int { return 1; }"))
        _git(repo, "add", "app/Big.php")
        _git(repo, "commit", "-m", "feat: extra")

    def test_plan_skips_matching_sha_unless_ignore_ledger(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "api"
            repo.mkdir()
            self._card_repo(repo)
            sha = _sha(repo, "app/Big.php")
            ledger = Path(tmp) / "coverage-ledger.md"
            _write(
                ledger,
                "# Coverage ledger (machine)\n\n"
                "| File | Last measured | In-scope | Uncovered (in-scope) | File raw | Via test | Notes |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n"
                f"| `app/Big.php` | `now` | `100.0%` | `—` | `80.0%` | `tests/Feature/BigTest.php` | DOP-1291. {sha}. |\n",
            )
            plan_path = Path(tmp) / "plan.json"
            skipped = cov.write_plan(
                api_main=repo,
                code="DOP-1291",
                ledger_path=ledger,
                sha_bin=SHA_BIN,
                out_path=plan_path,
            )
            self.assertEqual([row["file"] for row in skipped["skipped_sha"]], ["app/Big.php"])
            self.assertEqual(skipped["batches"], [])

            replay = cov.write_plan(
                api_main=repo,
                code="DOP-1291",
                ledger_path=ledger,
                sha_bin=SHA_BIN,
                out_path=plan_path,
                ignore_ledger=True,
            )
            self.assertEqual(replay["skipped_sha"], [])
            remaining = [
                item["file"]
                for batch in replay["batches"]
                for item in batch.get("files") or []
            ]
            self.assertEqual(remaining, ["app/Big.php"])
            prev = replay["batches"][0]["files"][0].get("prev_file_raw_pct")
            self.assertIsNone(prev)

    def test_cli_plan_accepts_ignore_ledger(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "api"
            repo.mkdir()
            self._card_repo(repo)
            sha = _sha(repo, "app/Big.php")
            ledger = Path(tmp) / "coverage-ledger.md"
            _write(
                ledger,
                "| `app/Big.php` | `now` | `100.0%` | `—` | `80.0%` | `t` | DOP-1291. "
                f"{sha}. |\n",
            )
            out = Path(tmp) / "plan.json"
            rc = cov.main(
                [
                    "plan",
                    "--api-main",
                    str(repo),
                    "--code",
                    "DOP-1291",
                    "--ledger",
                    str(ledger),
                    "--sha-bin",
                    str(SHA_BIN),
                    "--out",
                    str(out),
                    "--ignore-ledger",
                ]
            )
            self.assertEqual(rc, 0)
            plan = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(plan["skipped_sha"], [])

    def test_artifact_ratchet_uses_prev_unless_ignore_ledger(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "api"
            repo.mkdir()
            self._card_repo(repo)
            sha = _sha(repo, "app/Big.php")
            ledger = Path(tmp) / "coverage-ledger.md"
            header = (
                "# Coverage ledger (machine)\n\n"
                "| File | Last measured | In-scope | Uncovered (in-scope) | File raw | Via test | Notes |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n"
            )
            _write(
                ledger,
                header
                + f"| `app/Big.php` | `old` | `100.0%` | `—` | `80.0%` | `tests/Feature/BigTest.php` | DOP-1291. {sha}. |\n",
            )
            plan = cov.write_plan(
                api_main=repo,
                code="DOP-1291",
                ledger_path=ledger,
                sha_bin=SHA_BIN,
                out_path=Path(tmp) / "plan-ignore.json",
                ignore_ledger=True,
            )
            hunks = set(plan["batches"][0]["files"][0]["hunks"])
            self.assertTrue(hunks)
            uncovered = [n for n in range(1, 50) if n not in hunks]
            pest_dir = Path(tmp) / "pest"
            pest_dir.mkdir()
            ulist = ", ".join(str(n) for n in uncovered)
            (pest_dir / "batch-0.log").write_text(
                f"  App\\Big .... {ulist} / 50.0%\n  Total: 50.0%\n# exit=0\n",
                encoding="utf-8",
            )
            (pest_dir / "batch-0.vias").write_text(
                "tests/Feature/BigTest.php\n", encoding="utf-8"
            )
            out_keep = Path(tmp) / "keep"
            keep = cov.write_artifact_from_runs(
                project="olie",
                code="DOP-1291",
                api_main=repo,
                ledger_path=ledger,
                sha_bin=SHA_BIN,
                plan=plan,
                pest_outputs={"batch-0": (pest_dir / "batch-0.log").read_text(encoding="utf-8")},
                out_dir=out_keep,
                update_ledger=False,
                pest_dir=pest_dir,
            )
            self.assertEqual(keep.status, "needs_work")
            self.assertEqual(keep.files[0]["status"], "fail")
            self.assertEqual(keep.files[0]["prev_file_raw_pct"], 80.0)

            out_ignore = Path(tmp) / "ignore"
            replay = cov.write_artifact_from_runs(
                project="olie",
                code="DOP-1291",
                api_main=repo,
                ledger_path=ledger,
                sha_bin=SHA_BIN,
                plan=plan,
                pest_outputs={"batch-0": (pest_dir / "batch-0.log").read_text(encoding="utf-8")},
                out_dir=out_ignore,
                update_ledger=True,
                pest_dir=pest_dir,
                ignore_ledger=True,
            )
            self.assertEqual(replay.files[0]["prev_file_raw_pct"], None)
            self.assertEqual(replay.files[0]["status"], "pass")
            self.assertEqual(replay.status, "pass")
            updated = ledger.read_text(encoding="utf-8")
            self.assertIn("`50.0%`", updated)


class MutationIgnoreLedgerTest(unittest.TestCase):
    def _card_repo(self, repo: Path) -> None:
        _init_repo(repo)
        _write(
            repo / "app" / "Big.php",
            "<?php\nnamespace App;\nclass Big { public function n(): int { return 1; } }\n",
        )
        _write(
            repo / "tests" / "Feature" / "BigTest.php",
            "<?php\nuse App\\Big;\nclass BigTest { public function test_n(): void {} }\n",
        )
        _git(repo, "add", ".")
        _git(repo, "commit", "-m", "chore: seed")
        _git(repo, "checkout", "-b", "feature/DOP-1291-ignore")
        _write(
            repo / "app" / "Big.php",
            "<?php\nnamespace App;\nclass Big { public function n(): int { return 2; } }\n",
        )
        _write(
            repo / "tests" / "Feature" / "BigTest.php",
            "<?php\nuse App\\Big;\nclass BigTest { public function test_n(): void { (new Big)->n(); } }\n",
        )
        _git(repo, "add", ".")
        _git(repo, "commit", "-m", "feat: mutate")

    def test_plan_skips_matching_sha_unless_ignore_ledger(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "api"
            repo.mkdir()
            self._card_repo(repo)
            sha = _sha(repo, "tests/Feature/BigTest.php", "app/Big.php")
            ledger = Path(tmp) / "mutation-ledger.md"
            _write(
                ledger,
                "# Mutation ledger (machine)\n\n"
                "| Test file | Result | Notes |\n"
                "| --- | --- | --- |\n"
                f"| `tests/Feature/BigTest.php` | `100%` | DOP-1291. {sha}. |\n",
            )
            plan_path = Path(tmp) / "plan.json"
            skipped = mut.write_plan(
                api_main=repo,
                code="DOP-1291",
                ledger_path=ledger,
                sha_bin=SHA_BIN,
                out_path=plan_path,
            )
            self.assertEqual(
                [row["file"] for row in skipped["skipped_sha"]],
                ["tests/Feature/BigTest.php"],
            )
            self.assertEqual(skipped["remaining"], [])

            replay = mut.write_plan(
                api_main=repo,
                code="DOP-1291",
                ledger_path=ledger,
                sha_bin=SHA_BIN,
                out_path=plan_path,
                ignore_ledger=True,
            )
            self.assertEqual(replay["skipped_sha"], [])
            self.assertEqual(
                [row["file"] for row in replay["remaining"]],
                ["tests/Feature/BigTest.php"],
            )

    def test_cli_plan_accepts_ignore_ledger(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "api"
            repo.mkdir()
            self._card_repo(repo)
            sha = _sha(repo, "tests/Feature/BigTest.php", "app/Big.php")
            ledger = Path(tmp) / "mutation-ledger.md"
            _write(
                ledger,
                f"| `tests/Feature/BigTest.php` | `100%` | DOP-1291. {sha}. |\n",
            )
            out = Path(tmp) / "plan.json"
            rc = mut.main(
                [
                    "plan",
                    "--api-main",
                    str(repo),
                    "--code",
                    "DOP-1291",
                    "--ledger",
                    str(ledger),
                    "--sha-bin",
                    str(SHA_BIN),
                    "--out",
                    str(out),
                    "--ignore-ledger",
                ]
            )
            self.assertEqual(rc, 0)
            plan = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(plan["skipped_sha"], [])
            self.assertEqual(len(plan["remaining"]), 1)


class IgnoreLedgerCliSurfaceTest(unittest.TestCase):
    def test_bins_and_actions_advertise_the_flag(self) -> None:
        for path in (COV_BIN, MUT_BIN):
            text = path.read_text(encoding="utf-8")
            self.assertIn("--ignore-ledger", text)
            self.assertIn("WORKVM_IGNORE_LEDGER", text)
        for rel in (
            "actions/coverage.sh",
            "actions/mutation.sh",
            "manager.sh",
        ):
            text = (ROOT / rel).read_text(encoding="utf-8")
            self.assertIn("--ignore-ledger", text)
            self.assertIn("WORKVM_IGNORE_LEDGER", text)

    def test_help_exits_zero(self) -> None:
        for cmd in (
            [str(COV_BIN), "--help"],
            [str(MUT_BIN), "--help"],
            ["sh", str(ROOT / "actions" / "coverage.sh"), "--help"],
            ["sh", str(ROOT / "actions" / "mutation.sh"), "--help"],
            ["sh", str(ROOT / "manager.sh"), "--help"],
        ):
            cp = subprocess.run(cmd, check=False, capture_output=True, text=True)
            self.assertEqual(cp.returncode, 0, msg=f"{cmd}: {cp.stderr}")
            self.assertIn("ignore-ledger", cp.stdout + cp.stderr)


if __name__ == "__main__":
    unittest.main()
