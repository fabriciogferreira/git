"""Finalize commit PATH must forward husky `yarn commitlint` without a real yarn."""

from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pre_qa import run as pre_qa_run


class CommitEnvTest(unittest.TestCase):
    def test_yarn_shim_forwards_to_path_command(self) -> None:
        shim_dir = pre_qa_run.yarn_forward_shim_dir()
        yarn = shim_dir / "yarn"
        self.assertTrue(yarn.is_file())
        self.assertTrue(os.access(yarn, os.X_OK))
        with tempfile.TemporaryDirectory() as tmp:
            bin_dir = Path(tmp) / "bin"
            bin_dir.mkdir()
            target = bin_dir / "commitlint"
            target.write_text("#!/bin/sh\necho ok-commitlint\n", encoding="utf-8")
            target.chmod(0o755)
            env = os.environ.copy()
            env["PATH"] = f"{bin_dir}:{shim_dir}"
            import subprocess

            cp = subprocess.run(
                ["yarn", "commitlint", "--edit", "x"],
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(cp.returncode, 0, cp.stderr)
            self.assertIn("ok-commitlint", cp.stdout)

    def test_commit_env_prepends_node_modules_bin_and_shim(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            nm = repo / "node_modules" / ".bin"
            nm.mkdir(parents=True)
            env = pre_qa_run.commit_env_for(repo)
            parts = env["PATH"].split(":")
            self.assertEqual(parts[0], str(nm))
            self.assertEqual(parts[1], str(pre_qa_run.yarn_forward_shim_dir()))


if __name__ == "__main__":
    unittest.main()
