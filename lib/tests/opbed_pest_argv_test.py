import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from tests.run import _pest_argv_compose


class OpbedPestArgvTest(unittest.TestCase):
    def test_opbed_does_not_inject_laravel_env(self) -> None:
        ctx = SimpleNamespace(
            project="opbed",
            card_id="opbed-opbed",
            mode="full",
            meta={},
        )
        res: dict = {}
        with mock.patch("tests.run._container_running", return_value=True):
            argv = _pest_argv_compose(ctx, [], SimpleNamespace(), res)
        assert argv is not None
        joined = " ".join(argv)
        self.assertNotIn("APP_ENV=", joined)
        self.assertNotIn("CACHE_STORE=", joined)
        self.assertNotIn("DB_DATABASE=", joined)
        self.assertNotIn("PEST_TIA_LOCALLY=", joined)
        self.assertIn("--ci", argv)
        self.assertLess(argv.index("--ci"), argv.index("--parallel"))
        self.assertIn("hc-opbed-opbed-backend-1", argv)

    def test_opbed_changed_mode_also_omits_tia_env(self) -> None:
        ctx = SimpleNamespace(
            project="opbed",
            card_id="opbed-opbed",
            mode="changed",
            meta={},
        )
        res: dict = {}
        rel = "tests/Feature/User/UserSignInTest.php"
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            target = repo / rel
            target.parent.mkdir(parents=True)
            target.write_text("<?php\n", encoding="utf-8")
            with mock.patch("tests.run._container_running", return_value=True):
                argv = _pest_argv_compose(ctx, [rel], repo, res)
        assert argv is not None
        joined = " ".join(argv)
        self.assertNotIn("PEST_TIA_LOCALLY=", joined)
        self.assertNotIn("--ci", argv)
        self.assertIn(rel, argv)


if __name__ == "__main__":
    unittest.main()
