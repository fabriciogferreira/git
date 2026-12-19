#!/usr/bin/env python3
"""Card Spec Branch comes from media.md timeline, not form 394."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from olie_card_dump import branch_from_media_md, write_project_md
from olie_dev_funnel import FUNNEL_ID


MEDIA_1291 = """# Media — DOP-1291

## newer

Campo <b>Branch</b> alterada de <s>vazio</s> para <b>feature/DOP-1291-funnel-config-rest-routes</b>. Ação de: Sistema

## older

[Gerador de branch] feature/DOP-1291-old-name
"""


class _Funnel:
    FUNNEL_ID = FUNNEL_ID
    FUNNEL_NAME = "Dev - Olie Principal"
    DOCS_FORM_ID = 762


class CardDumpBranchTest(unittest.TestCase):
    def test_reads_latest_campo_branch(self) -> None:
        self.assertEqual(
            branch_from_media_md(MEDIA_1291),
            "feature/DOP-1291-funnel-config-rest-routes",
        )

    def test_generator_fallback_when_campo_missing(self) -> None:
        self.assertEqual(
            branch_from_media_md("[Gerador de branch] bugfix/DOP-1318-pix-boleto\n"),
            "bugfix/DOP-1318-pix-boleto",
        )

    def test_cleared_branch_is_missing(self) -> None:
        text = (
            "Campo <b>Branch</b> alterada de <s>feature/old</s> para <b>vazio</b>.\n"
            "[Gerador de branch] feature/old\n"
        )
        self.assertIsNone(branch_from_media_md(text))

    def test_project_md_records_timeline_branch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_project_md(
                out,
                {
                    "project": {
                        "id": "id",
                        "code": "DOP-1291",
                        "name": "Front",
                        "description": "tela",
                        "parent_id": None,
                        "funnel_steps": [],
                        "tags": [],
                        "all_forms_answers": [],
                        "children": [],
                    }
                },
                "2026-12-19T13:15:00-03:00",
                _Funnel(),
                branch="feature/DOP-1291-funnel-config-rest-routes",
                branch_from_timeline=True,
            )
            text = (out / "project.md").read_text(encoding="utf-8")
            self.assertIn("## Branch", text)
            self.assertIn("`feature/DOP-1291-funnel-config-rest-routes`", text)
            self.assertIn("do not fetch form 394", text)
            self.assertNotIn("all_forms_answers", text)


if __name__ == "__main__":
    unittest.main()
