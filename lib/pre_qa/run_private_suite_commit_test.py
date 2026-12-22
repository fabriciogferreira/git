"""Finalize must commit a dirty private suite that is still on main."""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from pre_qa import run as pre_qa_run


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True)


class PrivateSuiteCommitTest(unittest.TestCase):
    def test_dirty_suite_on_main_moves_to_card_branch_and_commits(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            suite = root / "git" / "olie" / "olie-front-tests"
            suite.mkdir(parents=True)
            _git(suite, "init", "-q", "-b", "main")
            _git(suite, "config", "user.email", "hc@example.test")
            _git(suite, "config", "user.name", "HC")
            (suite / "tests").mkdir()
            spec = suite / "tests" / "form-unsaved-markdown.spec.ts"
            spec.write_text("base\n", encoding="utf-8")
            _git(suite, "add", "tests/form-unsaved-markdown.spec.ts")
            _git(suite, "commit", "-q", "-m", "chore: base")
            spec.write_text("base\nreviewer\n", encoding="utf-8")

            cards = root / "cards" / "OS-575"
            cards.mkdir(parents=True)
            (cards / "finalize-commits.json").write_text(
                json.dumps(
                    {
                        "version": 1,
                        "repos": {
                            "olie-front-tests": {
                                "message": "test(forms): cover remaining unsaved markdown paths",
                                "paths": ["tests/form-unsaved-markdown.spec.ts"],
                            }
                        },
                    }
                ),
                encoding="utf-8",
            )

            results = pre_qa_run.commit_dirty_repos(
                project="olie",
                code="OS-575",
                worktree=root,
                branch="bugfix/OS-575-prevent-form-text-loss",
                cards_root=root / "cards",
                dry_run=False,
            )
            by_repo = {item["repo"]: item for item in results}
            self.assertEqual(by_repo["olie-front-tests"]["status"], "committed")
            current = subprocess.run(
                ["git", "-C", str(suite), "branch", "--show-current"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
            self.assertEqual(current, "bugfix/OS-575-prevent-form-text-loss")
            dirty = subprocess.run(
                ["git", "-C", str(suite), "status", "--porcelain"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
            self.assertEqual(dirty, "")
            log = subprocess.run(
                ["git", "-C", str(suite), "log", "-1", "--format=%s"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
            self.assertEqual(log, "test(forms): cover remaining unsaved markdown paths")

    def test_product_clone_on_wrong_branch_is_still_skipped(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            fronts = root / "olie-fronts"
            fronts.mkdir()
            _git(fronts, "init", "-q", "-b", "develop")
            _git(fronts, "config", "user.email", "hc@example.test")
            _git(fronts, "config", "user.name", "HC")
            (fronts / "README").write_text("x\n", encoding="utf-8")
            _git(fronts, "add", "README")
            _git(fronts, "commit", "-q", "-m", "chore: base")
            (fronts / "README").write_text("dirty\n", encoding="utf-8")

            cards = root / "cards" / "OS-575"
            cards.mkdir(parents=True)
            (cards / "finalize-commits.json").write_text(
                json.dumps(
                    {
                        "version": 1,
                        "repos": {
                            "olie-fronts": "fix(forms): keep unsaved markdown",
                        },
                    }
                ),
                encoding="utf-8",
            )
            results = pre_qa_run.commit_dirty_repos(
                project="olie",
                code="OS-575",
                worktree=root,
                branch="bugfix/OS-575-prevent-form-text-loss",
                cards_root=root / "cards",
                dry_run=False,
            )
            self.assertFalse(any(item.get("repo") == "olie-fronts" for item in results))
            current = subprocess.run(
                ["git", "-C", str(fronts), "branch", "--show-current"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
            self.assertEqual(current, "develop")


if __name__ == "__main__":
    unittest.main()
