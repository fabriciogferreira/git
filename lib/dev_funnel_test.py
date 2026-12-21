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

    def test_slim_olie_ignores_support_funnel_step(self) -> None:
        funnel = dev_funnel.load("olie")
        payload = slim_project(
            {
                "id": "os",
                "code": "OS-575",
                "name": "texto",
                "description": "",
                "parent_id": None,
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
                "all_forms_answers": [],
            },
            funnel,
        )
        steps = payload["project"]["funnel_steps"]
        self.assertEqual(len(steps), 1)
        self.assertEqual(steps[0]["id"], 1452)
        self.assertEqual(steps[0]["catalog_name"], "QA/CR")

    def test_slim_olie_only_support_funnel_does_not_abort(self) -> None:
        funnel = dev_funnel.load("olie")
        payload = slim_project(
            {
                "funnel_steps": [
                    {
                        "id": 1558,
                        "name": "Em andamento",
                        "project_funnel_id": 304,
                    }
                ],
                "all_forms_answers": [],
            },
            funnel,
        )
        self.assertEqual(payload["project"]["funnel_steps"], [])

    def test_slim_olie_unknown_dev_step_still_rejects(self) -> None:
        funnel = dev_funnel.load("olie")
        with self.assertRaises(SystemExit) as ctx:
            slim_project(
                {
                    "funnel_steps": [
                        {
                            "id": 9999,
                            "name": "Etapa nova",
                            "project_funnel_id": 286,
                        }
                    ],
                    "all_forms_answers": [],
                },
                funnel,
            )
        self.assertIn("Dev - Olie Principal", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
