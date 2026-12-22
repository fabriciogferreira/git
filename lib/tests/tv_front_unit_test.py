#!/usr/bin/env python3
"""O Vitest privado Televisão sobe node:22 + npm, nunca no host."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tv_front_unit import (
    IMAGE,
    build_tv_front_unit_cmd,
    npm_unit_command,
    resolve_suite_dir,
    validate_dirs,
)


def _suite(root: Path, folder: str) -> Path:
    suite = root / "git" / "televisao" / folder
    (suite / "unit").mkdir(parents=True)
    (suite / "package.json").write_text("{}\n", encoding="utf-8")
    return suite


class TvFrontUnitTest(unittest.TestCase):
    def test_resolves_host_card_suite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wt = Path(tmp)
            suite = _suite(wt, "televisao-front-e2e")
            self.assertEqual(resolve_suite_dir(wt, "front"), suite)

    def test_npm_command_forwards_vitest_paths(self) -> None:
        self.assertEqual(npm_unit_command(), "npm run test:unit")
        self.assertEqual(
            npm_unit_command(["unit/utils/formatLocalDateTime.test.ts"]),
            "npm run test:unit -- unit/utils/formatLocalDateTime.test.ts",
        )

    def test_docker_cmd_is_node_npm_not_yarn(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wt = Path(tmp)
            suite = _suite(wt, "televisao-front-e2e")
            fronts = wt / "televisao-front"
            fronts.mkdir()
            (fronts / "package.json").write_text("{}\n", encoding="utf-8")
            cmd = build_tv_front_unit_cmd(
                suite,
                fronts,
                "front",
                ["unit/utils/formatLocalDateTime.test.ts"],
                cache_root=wt / "cache",
            )
            joined = " ".join(cmd)
            self.assertEqual(cmd[0], "docker")
            self.assertIn(IMAGE, cmd)
            self.assertIn("TELEVISAO_FRONT_ROOT=/fronts", cmd)
            self.assertIn(f"{suite}:/app", cmd)
            self.assertIn(f"{fronts}:/fronts:ro", cmd)
            self.assertIn(
                "npm run test:unit -- unit/utils/formatLocalDateTime.test.ts",
                joined,
            )
            self.assertNotIn("yarn", joined)

    def test_missing_fronts_is_env_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wt = Path(tmp)
            suite = wt / "git" / "televisao" / "televisao-front-e2e"
            suite.mkdir(parents=True)
            (suite / "package.json").write_text("{}\n", encoding="utf-8")
            err = validate_dirs(suite, wt / "televisao-front", "front")
            self.assertIsNotNone(err)
            self.assertIn("televisao-front ausente", err or "")


if __name__ == "__main__":
    unittest.main()
