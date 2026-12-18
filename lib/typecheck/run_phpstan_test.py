"""Presence of PHPStan must be probed inside the container (host vendor is a stub)."""

from __future__ import annotations

import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from typecheck import run as typecheck_run


class RunPhpstanPresenceTest(unittest.TestCase):
    def test_container_has_file_uses_docker_exec(self) -> None:
        with patch("typecheck.run.subprocess.run") as mocked:
            mocked.return_value = MagicMock(returncode=0)
            self.assertTrue(typecheck_run.container_has_file("hc-x-app-1", "/var/www/html/vendor/bin/phpstan"))
            mocked.assert_called_once_with(
                ["docker", "exec", "hc-x-app-1", "test", "-f", "/var/www/html/vendor/bin/phpstan"],
                capture_output=True,
            )

    def test_run_phpstan_skips_when_container_bin_missing_even_if_host_stub(self) -> None:
        repo = Path("/tmp/fake-api-main-does-not-need-to-exist")
        res: dict = {}
        with (
            patch.object(typecheck_run, "container_running", return_value=True),
            patch.object(typecheck_run, "container_workdir", return_value="/var/www/html"),
            patch.object(typecheck_run, "container_has_file", return_value=False) as has_file,
            patch.object(Path, "is_file", return_value=True),
        ):
            typecheck_run.run_phpstan(
                repo,
                ["app/Foo.php"],
                "hc-olie-dop-1140-app-1",
                Path("/tmp/typecheck-phpstan-test.log"),
                res,
                ["app/Foo.php"],
                config="phpstan.app.dist",
            )
        has_file.assert_called_once_with("hc-olie-dop-1140-app-1", "/var/www/html/vendor/bin/phpstan")
        self.assertEqual(res.get("status"), "skipped")
        self.assertEqual(res.get("reason"), "vendor/bin/phpstan ausente")


if __name__ == "__main__":
    unittest.main()
