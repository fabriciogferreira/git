#!/usr/bin/env python3
"""O Vitest privado do host-card sobe node:22 + npm, nunca Yarn no host."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from olie_front_unit import (
    IMAGE,
    build_olie_front_unit_cmd,
    npm_unit_command,
    resolve_suite_dir,
    validate_dirs,
)


def _suite(root: Path) -> Path:
    suite = root / "git" / "olie" / "olie-front-tests"
    (suite / "unit").mkdir(parents=True)
    (suite / "package.json").write_text("{}\n", encoding="utf-8")
    fronts = root / "olie-fronts" / "packages" / "management"
    fronts.mkdir(parents=True)
    return suite


class OlieFrontUnitTest(unittest.TestCase):
    def test_resolves_host_card_suite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wt = Path(tmp)
            suite = _suite(wt)
            self.assertEqual(resolve_suite_dir(wt), suite)

    def test_npm_command_forwards_vitest_paths(self) -> None:
        self.assertEqual(npm_unit_command(), "npm run test:unit")
        self.assertEqual(
            npm_unit_command(["unit/modules/funnel/stepAssistantRest.test.ts"]),
            "npm run test:unit -- unit/modules/funnel/stepAssistantRest.test.ts",
        )

    def test_docker_cmd_is_node_npm_not_yarn(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wt = Path(tmp)
            suite = _suite(wt)
            fronts = wt / "olie-fronts"
            cmd = build_olie_front_unit_cmd(
                suite,
                fronts,
                ["unit/modules/funnel/stepAssistantRest.test.ts"],
                cache_root=wt / "cache",
            )
            joined = " ".join(cmd)
            self.assertEqual(cmd[0], "docker")
            self.assertIn(IMAGE, cmd)
            self.assertIn("OLIE_FRONTS_ROOT=/fronts", cmd)
            self.assertIn(f"{suite}:/app", cmd)
            self.assertIn(f"{fronts}:/fronts:ro", cmd)
            self.assertIn("npm run test:unit -- unit/modules/funnel/stepAssistantRest.test.ts", joined)
            self.assertNotIn("yarn", joined)

    def test_missing_fronts_is_env_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            wt = Path(tmp)
            suite = wt / "git" / "olie" / "olie-front-tests"
            suite.mkdir(parents=True)
            (suite / "package.json").write_text("{}\n", encoding="utf-8")
            err = validate_dirs(suite, wt / "olie-fronts")
            self.assertIsNotNone(err)
            self.assertIn("olie-fronts ausente", err or "")


if __name__ == "__main__":
    unittest.main()
