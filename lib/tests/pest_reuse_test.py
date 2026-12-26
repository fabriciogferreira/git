"""Tests full mode reuses a previous green Pest when the API tree is unchanged."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.run import (
    PEST_REUSE_REASON,
    PROJECT_REPOS,
    pest_api_name,
    pest_pass_reusable,
    pest_reuse_block_reason,
    previous_full_pest_pass,
    reuse_previous_pest_pass,
    tip_and_dirty,
    worktree_fingerprint,
)


def _git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def _init_repo(repo: Path) -> None:
    repo.mkdir(parents=True)
    _git(repo, "init")
    _git(repo, "config", "user.email", "tests@example.com")
    _git(repo, "config", "user.name", "Tests")
    (repo / "README").write_text("ok\n", encoding="utf-8")
    _git(repo, "add", "README")
    _git(repo, "commit", "-m", "init")


class PestReuseTest(unittest.TestCase):
    def test_fingerprint_changes_when_worktree_changes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "api"
            _init_repo(repo)
            first = worktree_fingerprint(repo)
            (repo / "README").write_text("changed\n", encoding="utf-8")
            second = worktree_fingerprint(repo)
            self.assertNotEqual(first, second)
            (repo / "extra.php").write_text("<?php\n", encoding="utf-8")
            third = worktree_fingerprint(repo)
            self.assertNotEqual(second, third)

    def test_reuse_requires_matching_fingerprint_when_present(self) -> None:
        prev = {"tip": "abc", "dirty": True, "fingerprint": "aaa111", "status": "pass"}
        self.assertTrue(
            pest_pass_reusable(prev, tip="abc", dirty=True, fingerprint="aaa111")
        )
        self.assertFalse(
            pest_pass_reusable(prev, tip="abc", dirty=True, fingerprint="bbb222")
        )
        self.assertFalse(
            pest_pass_reusable(prev, tip="def", dirty=True, fingerprint="aaa111")
        )

    def test_legacy_artifact_without_fingerprint_uses_tip_and_dirty(self) -> None:
        prev = {"tip": "74db51df79fa", "dirty": True, "status": "pass"}
        self.assertTrue(
            pest_pass_reusable(
                prev, tip="74db51df79fa", dirty=True, fingerprint="anything"
            )
        )
        self.assertFalse(
            pest_pass_reusable(
                prev, tip="74db51df79fa", dirty=False, fingerprint="anything"
            )
        )

    def test_previous_full_pass_reads_latest_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "latest.json").write_text(
                json.dumps(
                    {
                        "mode": "full",
                        "repos": [
                            {
                                "name": "api-main",
                                "runner": "pest",
                                "status": "pass",
                                "tip": "abc",
                            },
                            {"name": "olie-fronts", "runner": "yarn", "status": "fail"},
                        ],
                    }
                ),
                encoding="utf-8",
            )
            row = previous_full_pest_pass(root, "api-main")
            self.assertIsNotNone(row)
            self.assertEqual(row["tip"], "abc")
            self.assertIsNone(previous_full_pest_pass(root, "LocavApi"))

    def test_pest_api_name_covers_every_project(self) -> None:
        expected = {
            "olie": "api-main",
            "locav": "LocavApi",
            "televisao": "televisao-api",
            "opbed": "opbed-backend",
        }
        self.assertEqual(set(PROJECT_REPOS), set(expected))
        for project, api_name in expected.items():
            self.assertEqual(pest_api_name(project), api_name)
            pest_rows = [name for name, _base, kind in PROJECT_REPOS[project] if kind == "pest"]
            self.assertEqual(pest_rows, [api_name])

    def test_previous_opbed_pass_reads_latest_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "latest.json").write_text(
                json.dumps(
                    {
                        "mode": "full",
                        "repos": [
                            {
                                "name": "opbed-backend",
                                "runner": "pest",
                                "status": "pass",
                                "tip": "abc",
                                "fingerprint": "fp1",
                            },
                            {
                                "name": "opbed-frontend",
                                "runner": "opbed_front",
                                "status": "fail",
                            },
                        ],
                    }
                ),
                encoding="utf-8",
            )
            row = previous_full_pest_pass(root, pest_api_name("opbed"))
            self.assertIsNotNone(row)
            self.assertEqual(row["fingerprint"], "fp1")
            self.assertIsNone(previous_full_pest_pass(root, "api-main"))

    def test_block_reason_reports_fingerprint_change(self) -> None:
        prev = {"tip": "abc", "dirty": True, "fingerprint": "aaa111", "status": "pass"}
        self.assertEqual(
            pest_reuse_block_reason(
                prev,
                tip="abc",
                dirty=True,
                fingerprint="bbb222",
                force=False,
                mode="full",
            ),
            "árvore da API mudou (aaa111 → bbb222)",
        )

    def test_previous_fail_is_not_reused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "latest.json").write_text(
                json.dumps(
                    {
                        "mode": "full",
                        "repos": [
                            {
                                "name": "televisao-api",
                                "runner": "pest",
                                "status": "fail",
                            }
                        ],
                    }
                ),
                encoding="utf-8",
            )
            self.assertIsNone(previous_full_pest_pass(root, "televisao-api"))

    def test_reuse_marks_pass_without_rerunning(self) -> None:
        prev = {
            "summary": {"passed": 10, "failed": 0, "skipped": 0},
            "failures": [],
            "log": "/tmp/api-main.log",
        }
        res: dict = {"name": "api-main"}
        reuse_previous_pest_pass(prev, res, "fp123")
        self.assertEqual(res["status"], "pass")
        self.assertEqual(res["reason"], PEST_REUSE_REASON)
        self.assertTrue(res["reused"])
        self.assertEqual(res["fingerprint"], "fp123")
        self.assertEqual(res["log"], "/tmp/api-main.log")

    def test_tip_and_dirty_detects_uncommitted_edit(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "api"
            _init_repo(repo)
            tip, dirty = tip_and_dirty(repo)
            self.assertEqual(len(tip), 12)
            self.assertFalse(dirty)
            (repo / "README").write_text("dirty\n", encoding="utf-8")
            _, dirty_now = tip_and_dirty(repo)
            self.assertTrue(dirty_now)


if __name__ == "__main__":
    unittest.main()
