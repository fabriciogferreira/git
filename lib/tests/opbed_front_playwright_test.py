import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from tests.run import run_opbed_front


class OpbedFrontPlaywrightTest(unittest.TestCase):
    def test_full_suite_installs_chromium_before_playwright(self) -> None:
        ctx = SimpleNamespace(
            card_id="opbed-opbed",
            mode="full",
            run_dir=Path("/tmp"),
        )
        res: dict = {}
        captured: dict = {}

        def fake_logged(argv: list[str], log_path: Path) -> int:
            captured["argv"] = argv
            return 0

        with mock.patch("tests.run._container_running", return_value=True), mock.patch(
            "tests.run.run_logged", side_effect=fake_logged
        ):
            run_opbed_front(ctx, Path("/tmp"), [], res)

        argv = captured["argv"]
        joined = " ".join(argv)
        self.assertIn("PLAYWRIGHT_BROWSERS_PATH=/ms-playwright", joined)
        self.assertIn("bunx playwright install chromium", joined)
        self.assertLess(
            joined.index("bunx playwright install chromium"),
            joined.index("bunx playwright test"),
        )
        self.assertEqual(res["status"], "pass")


if __name__ == "__main__":
    unittest.main()
