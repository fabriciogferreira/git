import unittest

from opbed_finalize.plan import (
    blockers,
    commit_message,
    dirty_commit_paths,
    is_secret_path,
    needs_coverage,
    needs_mutation,
    skip_mutation,
    skip_tests,
)


class PlanTest(unittest.TestCase):
    def test_coverage_and_mutation_scope(self) -> None:
        self.assertTrue(needs_coverage(["app/Models/User.php", "README.md"]))
        self.assertFalse(needs_coverage(["tests/Feature/UserTest.php"]))
        self.assertTrue(needs_mutation(["phpunit.xml"]))
        self.assertFalse(needs_mutation([]))

    def test_secrets_stay_out_of_commit(self) -> None:
        self.assertTrue(is_secret_path(".env"))
        self.assertTrue(is_secret_path("nested/.env.testing"))
        self.assertFalse(is_secret_path(".env.example"))
        paths = dirty_commit_paths(" M app/Foo.php\n?? .env\nA  .env.example\n")
        self.assertEqual(paths, ["app/Foo.php", ".env.example"])

    def test_commit_message_shapes(self) -> None:
        self.assertEqual(
            commit_message({"repos": {"opbed-backend": "feat: seed demo user"}}, "opbed-backend"),
            "feat: seed demo user",
        )
        self.assertEqual(
            commit_message(
                {"repos": {"git": {"message": "docs: opbed flow", "paths": ["HISTORICO.md"]}}},
                "git",
            ),
            "docs: opbed flow",
        )
        self.assertIsNone(commit_message({"repos": {}}, "opbed-frontend"))

    def test_blockers(self) -> None:
        found = blockers(
            tests="needs_work",
            typecheck="pass",
            coverage="missing",
            mutation="pass",
            require_coverage=True,
            require_mutation=False,
            dirty_repos=["opbed-backend"],
            messages={"opbed-backend": None},
            branches={"opbed-backend": "main"},
        )
        self.assertTrue(any("Tests" in item for item in found))
        self.assertTrue(any("Coverage" in item for item in found))
        self.assertTrue(any("finalize-commits.json" in item for item in found))

        clean = blockers(
            tests="empty",
            typecheck="pass",
            coverage="missing",
            mutation="skipped",
            require_coverage=False,
            require_mutation=False,
            dirty_repos=[],
            messages={},
            branches={},
        )
        self.assertEqual(clean, [])

    def test_skip_mutation_ledger(self) -> None:
        self.assertTrue(skip_mutation("status: skipped\n"))
        self.assertFalse(skip_mutation("score: 100%\n"))

    def test_skip_tests_ledger_binds_measured_at(self) -> None:
        stamp = "2026-12-26T20:37:58-03:00"
        ledger = f"status: skipped\nuser: skip tests\nmeasured_at: {stamp}\n"
        self.assertTrue(skip_tests(ledger, stamp))
        self.assertFalse(skip_tests(ledger, "2026-12-26T21:00:00-03:00"))
        self.assertFalse(skip_tests("status: skipped\n", stamp))
        self.assertFalse(skip_tests(ledger, None))


if __name__ == "__main__":
    unittest.main()
