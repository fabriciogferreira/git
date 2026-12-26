import unittest

from typecheck.plan import (
    aggregate,
    annotate,
    app_php,
    checker_env_failure,
    extract_json_object,
    front_packages,
    in_changeset,
    judge,
    phpstan_findings,
    repo_targets,
    tsc_findings,
)


class PlanTest(unittest.TestCase):
    def test_targets(self) -> None:
        self.assertEqual(app_php(["app/Foo.php", "app/Http/views/x.php", "tests/A.php"]), ["app/Foo.php"])
        self.assertEqual(
            front_packages(["packages/ui/src/A.ts", "packages/cockpit/src/B.vue", "README.md"]),
            ["management", "cockpit"],
        )
        self.assertEqual(repo_targets("landing", ["app/pages/index.vue"]), ["typecheck"])
        self.assertEqual(repo_targets("websocket", ["README.md"]), [])
        self.assertEqual(repo_targets("api-main", ["tests/A.php"]), [])
        self.assertEqual(repo_targets("opbed-backend", ["app/Foo.php"]), ["app/Foo.php"])
        self.assertEqual(repo_targets("opbed-backend", ["README.md"]), [])
        self.assertEqual(repo_targets("opbed-frontend", ["src/app/page.tsx"]), ["typecheck"])
        self.assertEqual(repo_targets("opbed-frontend", ["README.md"]), [])

    def test_phpstan_and_tsc(self) -> None:
        payload = extract_json_object('note\n{"files":{"/var/www/html/app/Foo.php":{"messages":[{"message":"bad","line":4,"identifier":"argument.type"}]}},"errors":["boom"]}\n')
        assert payload is not None
        raw = phpstan_findings(payload)
        marked = annotate(raw, ["app/Foo.php"], ("/var/www/html",))
        self.assertEqual(marked[0]["file"], "app/Foo.php")
        self.assertTrue(marked[0]["in_changeset"])
        self.assertEqual(marked[0]["code"], "argument.type")
        self.assertTrue(marked[1]["in_changeset"])

        tsc = tsc_findings(
            "src/A.ts(2,1): error TS2322: Type 'string' is not assignable.\n"
            "src/B.vue:3:1 - error TS2304: Cannot find name 'x'.\n"
            "note only\n"
        )
        self.assertEqual([item["code"] for item in tsc], ["TS2322", "TS2304"])

    def test_outside_error_does_not_fail(self) -> None:
        findings = annotate(
            [{"file": "src/Old.ts", "line": 1, "code": "TS2322", "message": "old"}],
            ["packages/management/src/New.ts"],
        )
        self.assertFalse(in_changeset("src/Old.ts", ["packages/management/src/New.ts"]))
        status, reason = judge(1, findings, parsed=True, env_error=None)
        self.assertEqual(status, "pass")
        self.assertIn("fora do change-set", reason)

    def test_changeset_error_fails(self) -> None:
        findings = annotate(
            [{"file": "packages/management/src/New.ts", "line": 8, "code": "TS2322", "message": "no"}],
            ["packages/management/src/New.ts"],
        )
        status, _reason = judge(1, findings, parsed=True, env_error=None)
        self.assertEqual(status, "fail")

    def test_tsc_exit_2_with_diagnostics_is_not_environment(self) -> None:
        findings = tsc_findings(
            "src/lib/Spellbinder/request.ts(202,9): error TS2578: Unused '@ts-expect-error' directive.\n"
        )
        self.assertFalse(checker_env_failure(2, findings))
        self.assertTrue(checker_env_failure(2, []))
        self.assertTrue(checker_env_failure(127, findings))

    def test_unparsed_failure(self) -> None:
        status, reason = judge(1, [], parsed=False, env_error=None)
        self.assertEqual(status, "fail")
        self.assertIn("sem diagnóstico", reason)
        status, action = aggregate([
            {"name": "api-main", "status": "fail"},
            {"name": "landing", "status": "pass"},
        ])
        self.assertEqual(status, "needs_work")
        self.assertIn("api-main", action or "")
        status, action = aggregate([{"name": "api-main", "status": "error", "reason": "container parado"}])
        self.assertEqual(status, "error")
        self.assertIn("container parado", action or "")
        status, action = aggregate([{"name": "api-main", "status": "skipped"}])
        self.assertEqual(status, "empty")
        self.assertIsNone(action)


if __name__ == "__main__":
    unittest.main()
