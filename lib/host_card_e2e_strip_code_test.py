#!/usr/bin/env python3
from __future__ import annotations

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from host_card_e2e_strip_code import (
    apply_renames,
    code_file_prefix,
    plan_renames,
    strip_name,
)


class E2eStripCodeTest(unittest.TestCase):
    def test_prefix_and_strip_name(self) -> None:
        self.assertEqual(code_file_prefix("DOP-1168"), "dop-1168-")
        self.assertEqual(
            strip_name("dop-1168-content-scroll-to-bottom.spec.ts"),
            "content-scroll-to-bottom.spec.ts",
        )
        self.assertEqual(
            strip_name("os-558-fast-attribute-editor.clear.spec.ts"),
            "fast-attribute-editor.clear.spec.ts",
        )
        self.assertIsNone(strip_name("step-forms-before-create.spec.ts"))

    def test_rename_and_path_comment(self) -> None:
        with TemporaryDirectory() as tmp:
            features = Path(tmp)
            src = features / "dop-1168-content-scroll-to-bottom.spec.ts"
            src.write_text(
                "// tests/features/dop-1168-content-scroll-to-bottom.spec.ts\nexport {}\n",
                encoding="utf-8",
            )
            pairs = plan_renames(features, code="DOP-1168")
            self.assertEqual(len(pairs), 1)
            results = apply_renames(pairs)
            self.assertEqual(results[0]["status"], "ok")
            dst = features / "content-scroll-to-bottom.spec.ts"
            self.assertTrue(dst.is_file())
            self.assertFalse(src.exists())
            self.assertIn("tests/features/content-scroll-to-bottom.spec.ts", dst.read_text())

    def test_conflict(self) -> None:
        with TemporaryDirectory() as tmp:
            features = Path(tmp)
            (features / "dop-1-foo.spec.ts").write_text("a\n", encoding="utf-8")
            (features / "foo.spec.ts").write_text("b\n", encoding="utf-8")
            results = apply_renames(plan_renames(features))
            self.assertEqual(results[0]["status"], "conflict")


if __name__ == "__main__":
    unittest.main()
