import unittest

from scribe.plan import (
    commit_message,
    is_scribe_path,
    non_scribe_paths,
    paths_to_commit,
    should_generate,
)


class PlanTest(unittest.TestCase):
    def test_is_scribe_path(self) -> None:
        self.assertTrue(is_scribe_path(".scribe/endpoints/00.yaml"))
        self.assertTrue(is_scribe_path("resources/views/scribe/index.blade.php"))
        self.assertTrue(is_scribe_path("public/vendor/scribe/css/x.css"))
        self.assertFalse(is_scribe_path("app/Http/Controllers/Foo.php"))
        self.assertFalse(is_scribe_path("resources/views/mail/x.blade.php"))

    def test_should_generate(self) -> None:
        self.assertTrue(
            should_generate(changed_php=["app/Foo.php"], dirty=set())
        )
        self.assertTrue(
            should_generate(
                changed_php=[],
                dirty={".scribe/endpoints/00.yaml"},
            )
        )
        self.assertFalse(should_generate(changed_php=[], dirty={"README.md"}))

    def test_paths_and_message(self) -> None:
        dirty = {
            "app/Foo.php",
            ".scribe/endpoints/00.yaml",
            "resources/views/scribe/index.blade.php",
        }
        self.assertEqual(
            paths_to_commit(dirty),
            [
                ".scribe/endpoints/00.yaml",
                "resources/views/scribe/index.blade.php",
            ],
        )
        self.assertEqual(non_scribe_paths(dirty), ["app/Foo.php"])
        self.assertEqual(commit_message(), "docs: regenerate Scribe")


if __name__ == "__main__":
    unittest.main()
