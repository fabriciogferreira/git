import subprocess
import tempfile
import unittest
from pathlib import Path

from opbed_finalize.run import commit_repo


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True)


class CommitRepoTest(unittest.TestCase):
    def test_commit_includes_already_staged_deletion(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            repo = Path(raw)
            git(repo, "init")
            git(repo, "config", "user.email", "test@example.com")
            git(repo, "config", "user.name", "Test")
            gone = repo / "gone.md"
            keep = repo / "keep.md"
            gone.write_text("gone\n", encoding="utf-8")
            keep.write_text("keep\n", encoding="utf-8")
            git(repo, "add", "--", "gone.md", "keep.md")
            git(repo, "commit", "-m", "seed")
            gone.unlink()
            git(repo, "add", "--", "gone.md")
            keep.write_text("changed\n", encoding="utf-8")

            result = commit_repo(repo, "fix: stage deletion", ["gone.md", "keep.md"])

            self.assertEqual(result["status"], "committed")
            names = subprocess.run(
                ["git", "-C", str(repo), "show", "--name-status", "--pretty=format:", "HEAD"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout
            self.assertIn("D\tgone.md", names)
            self.assertIn("M\tkeep.md", names)


if __name__ == "__main__":
    unittest.main()
