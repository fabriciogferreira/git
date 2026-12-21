#!/usr/bin/env python3
"""Cited-card stage dump: codes from Caderno, labeled ids only, no media UUIDs."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

import dev_funnel
from olie_card_dump import (
    cited_card_targets,
    cited_stage_row,
    refresh_cited_card_folder,
    write_cited_index,
)
from olie_dev_funnel import PROJECT_SLIM_FILENAME


CADENO_1291 = """
**Depende de:** DOP-1136, DOP-1137, DOP-1138, DOP-1139, DOP-1140, DOP-1298, DOP-1299, DOP-1300, DOP-1301, DOP-1302 e DOP-1306.
Filho do épico DOP-1134.
"""

MEDIA_NOISE = """
## 01a28898-3c98-70b5-b5b3-fd8ae4b607cd
- id: `01a20f24-f83d-71ff-8766-c76e2a7e3238`
"""


class CardDumpCitedTest(unittest.TestCase):
    def test_collects_codes_from_depende_de_not_self(self) -> None:
        targets = cited_card_targets(
            [CADENO_1291, "Troca as chamadas da tela."],
            self_code="DOP-1291",
        )
        self.assertEqual(
            targets,
            [
                "DOP-1136",
                "DOP-1137",
                "DOP-1138",
                "DOP-1139",
                "DOP-1140",
                "DOP-1298",
                "DOP-1299",
                "DOP-1300",
                "DOP-1301",
                "DOP-1302",
                "DOP-1306",
                "DOP-1134",
            ],
        )
        self.assertNotIn("DOP-1291", targets)

    def test_bare_media_uuid_is_ignored_labeled_id_is_kept(self) -> None:
        self.assertEqual(cited_card_targets([MEDIA_NOISE]), [
            "01a20f24-f83d-71ff-8766-c76e2a7e3238"
        ])
        bare = "item 01a28898-3c98-70b5-b5b3-fd8ae4b607cd moved"
        self.assertEqual(cited_card_targets([bare]), [])

    def test_refresh_writes_stage_only_without_notebook(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            row = refresh_cited_card_folder(
                root,
                {
                    "id": "uuid-1140",
                    "code": "DOP-1140",
                    "name": "Tela",
                    "description": "backend",
                    "funnel_steps": [{"id": 1453, "name": "Validação"}],
                },
                "2026-12-19T13:22:00-03:00",
            )
            self.assertEqual(row["stage"], "Validação")
            folder = root / "DOP-1140"
            self.assertTrue((folder / "stage.json").is_file())
            self.assertTrue((folder / "project.md").is_file())
            self.assertFalse((folder / "notebook").exists())
            self.assertFalse((folder / "media.md").exists())
            text = (folder / "project.md").read_text(encoding="utf-8")
            self.assertIn("Validação", text)

    def test_refresh_keeps_existing_full_dump(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "DOP-1140"
            notebook = folder / "notebook"
            notebook.mkdir(parents=True)
            (notebook / "index.md").write_text("# keep\n", encoding="utf-8")
            (folder / "media.md").write_text("# media keep\n", encoding="utf-8")
            (folder / "project.md").write_text(
                "# DOP-1140\n\n## Current funnel step\n\n"
                "- `1450` Em progresso (catalog: **Em progresso**)\n\n"
                "## Tags\n\n_none_\n",
                encoding="utf-8",
            )
            (folder / PROJECT_SLIM_FILENAME).write_text(
                json.dumps(
                    {
                        "project": {
                            "code": "DOP-1140",
                            "funnel_steps": [{"id": 1450, "name": "Em progresso"}],
                        }
                    }
                ),
                encoding="utf-8",
            )
            refresh_cited_card_folder(
                root,
                {
                    "id": "uuid-1140",
                    "code": "DOP-1140",
                    "name": "Tela",
                    "funnel_steps": [{"id": 1453, "name": "Validação"}],
                },
                "2026-12-19T13:22:00-03:00",
            )
            self.assertEqual(
                (notebook / "index.md").read_text(encoding="utf-8"),
                "# keep\n",
            )
            self.assertIn(
                "Validação",
                (folder / "project.md").read_text(encoding="utf-8"),
            )
            slim = json.loads((folder / PROJECT_SLIM_FILENAME).read_text(encoding="utf-8"))
            self.assertEqual(slim["project"]["funnel_steps"][0]["name"], "Validação")

    def test_cited_index_lists_stages(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            write_cited_index(
                out,
                [
                    cited_stage_row(
                        {
                            "code": "DOP-1140",
                            "name": "Tela",
                            "funnel_steps": [{"id": 1453, "name": "Validação"}],
                        },
                        "now",
                    )
                ],
                "now",
                "DOP-1291",
            )
            text = (out / "cited.md").read_text(encoding="utf-8")
            self.assertIn("DOP-1140", text)
            self.assertIn("Validação", text)
            self.assertIn("Do not MCP", text)

    def test_cited_stage_prefers_dev_funnel_over_support(self) -> None:
        funnel = dev_funnel.load("olie")
        row = cited_stage_row(
            {
                "code": "OS-575",
                "name": "texto",
                "funnel_steps": [
                    {
                        "id": 1558,
                        "name": "Em andamento",
                        "project_funnel_id": 304,
                    },
                    {
                        "id": 1452,
                        "name": "QA/CR",
                        "project_funnel_id": 286,
                    },
                ],
            },
            "now",
            funnel,
        )
        self.assertEqual(row["stage"], "QA/CR")
        self.assertEqual(row["stage_id"], 1452)


if __name__ == "__main__":
    unittest.main()
