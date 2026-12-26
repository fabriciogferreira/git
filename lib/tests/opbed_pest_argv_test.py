import unittest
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
        self.assertIn("PEST_TIA_LOCALLY=0", joined)
        self.assertIn("--ci", argv)
        self.assertLess(argv.index("--ci"), argv.index("--parallel"))
        self.assertIn("hc-opbed-opbed-backend-1", argv)


if __name__ == "__main__":
    unittest.main()
