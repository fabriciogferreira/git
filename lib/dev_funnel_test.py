# Garante catálogo por projeto no Card Spec slim (TV/Locav ≠ Olie).
# Problema: regressão voltaria a validar 4151 contra STEP_IDS Olie.

from __future__ import annotations

import unittest

import dev_funnel
from olie_card_dump import slim_project


class DevFunnelCatalogTest(unittest.TestCase):
    def test_load_projects(self) -> None:
        olie = dev_funnel.load("olie")
        tv = dev_funnel.load("televisao")
        locav = dev_funnel.load("locav")
        self.assertEqual(olie.FUNNEL_ID, 286)
        self.assertEqual(tv.FUNNEL_ID, 728)
        self.assertEqual(locav.FUNNEL_ID, 333)
        self.assertIn(1452, olie.STEP_IDS)
        self.assertIn(4151, tv.STEP_IDS)
        self.assertIn(1732, locav.STEP_IDS)
        self.assertNotIn(4151, olie.STEP_IDS)

    def test_slim_televisao_qa_cr(self) -> None:
        funnel = dev_funnel.load("televisao")
        payload = slim_project(
            {
                "id": "x",
                "code": "TV-16",
                "name": "t",
                "description": "",
                "parent_id": None,
                "funnel_steps": [
                    {
                        "id": 4151,
                        "name": "QA/CR",
                        "project_funnel_id": 728,
                    }
                ],
                "all_forms_answers": [],
            },
            funnel,
        )
        steps = payload["project"]["funnel_steps"]
        self.assertEqual(len(steps), 1)
        self.assertEqual(steps[0]["catalog_name"], "QA/CR")

    def test_slim_rejects_olie_id_on_televisao(self) -> None:
        funnel = dev_funnel.load("televisao")
        with self.assertRaises(SystemExit) as ctx:
            slim_project(
                {
                    "funnel_steps": [{"id": 1452, "name": "QA/CR"}],
                    "all_forms_answers": [],
                },
                funnel,
            )
        self.assertIn("Dev - Tele.Visão", str(ctx.exception))

    def test_slim_keeps_funnel_tags_nn(self) -> None:
        funnel = dev_funnel.load("locav")
        payload = slim_project(
            {
                "id": "p1",
                "code": "LCV-12",
                "name": "t",
                "description": "",
                "parent_id": None,
                "funnel_steps": [
                    {"id": 1730, "name": "Em andamento", "project_funnel_id": 333}
                ],
                "tags": [
                    {
                        "id": 1001,
                        "name": "Manutenção",
                        "color": "#7d53de",
                        "project_funnel_id": 333,
                        "deleted_at": None,
                        "pivot": {
                            "id": 9,
                            "funnel_tag_id": 1001,
                            "project_id": "p1",
                        },
                    },
                    {
                        "id": 2,
                        "name": "Gone",
                        "project_funnel_id": 333,
                        "deleted_at": "2026-01-01T00:00:00.000000Z",
                    },
                ],
                "all_forms_answers": [],
            },
            funnel,
        )
        tags = payload["project"]["tags"]
        self.assertEqual(len(tags), 1)
        self.assertEqual(tags[0]["name"], "Manutenção")
        self.assertEqual(tags[0]["project_funnel_id"], 333)
        self.assertEqual(tags[0]["pivot"]["funnel_tag_id"], 1001)


if __name__ == "__main__":
    unittest.main()
