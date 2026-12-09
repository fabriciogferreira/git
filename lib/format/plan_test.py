import os
import tempfile
import unittest

from format.plan import (
    base_branch,
    commit_message,
    formatter_for,
    is_php,
    parse_porcelain,
    paths_to_commit,
    php_targets,
    resolve_repo,
    workdir_for,
)


class PlanTest(unittest.TestCase):
    def test_base_branch(self) -> None:
        self.assertEqual(base_branch("olie"), "develop")
        self.assertEqual(base_branch("locav"), "preview")
        self.assertEqual(base_branch("televisao"), "preview")

    def test_is_php_skips_vendor(self) -> None:
        self.assertTrue(is_php("app/Foo.php"))
        self.assertFalse(is_php("vendor/pkg/Foo.php"))
        self.assertFalse(is_php("app/Foo.js"))
        self.assertFalse(is_php("resources/views/scribe/index.blade.php"))

    def test_targets_include_dirty_php_once(self) -> None:
        dirty = parse_porcelain(" M app/Bar.php\n?? vendor/x.php\n")
        targets = php_targets(["app/Foo.php", "app/Foo.php"], dirty)
        self.assertEqual(targets, ["app/Foo.php", "app/Bar.php"])

    def test_commit_only_files_that_were_clean(self) -> None:
        before = parse_porcelain(' M app/Dirty.php\n?? "app/New File.php"\n')
        after = parse_porcelain(
            " M app/Dirty.php\n M app/Clean.php\n?? \"app/New File.php\"\n"
        )
        self.assertEqual(paths_to_commit(before, after), ["app/Clean.php"])

    def test_rename_uses_destination(self) -> None:
        dirty = parse_porcelain("R  app/Old.php -> app/New.php\n")
        self.assertEqual(dirty, {"app/New.php"})

    def test_workdir_prefers_longest_mount(self) -> None:
        mounts = [
            {"Source": "/cards/wt", "Destination": "/work"},
            {"Source": "/cards/wt/api-main", "Destination": "/var/www/html"},
        ]
        self.assertEqual(
            workdir_for(mounts, "/cards/wt/api-main"),
            "/var/www/html",
        )
        self.assertEqual(
            workdir_for(mounts, "/cards/wt/LocavApi"),
            "/work/LocavApi",
        )

    def test_resolve_and_formatter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            api = os.path.join(tmp, "api-main")
            os.makedirs(api)
            with open(os.path.join(api, ".git"), "w", encoding="utf-8") as handle:
                handle.write("gitdir: /x\n")
            self.assertEqual(resolve_repo("olie", tmp), os.path.abspath(api))
            self.assertEqual(formatter_for(api), "pint")
            with open(os.path.join(api, ".php-cs-fixer.php"), "w", encoding="utf-8") as handle:
                handle.write("<?php\n")
            self.assertEqual(formatter_for(api), "php-cs-fixer")

    def test_commit_message(self) -> None:
        self.assertEqual(commit_message("pint"), "style: format PHP with Pint")
        self.assertEqual(
            commit_message("php-cs-fixer"),
            "style: format PHP with PHP CS Fixer",
        )


if __name__ == "__main__":
    unittest.main()
