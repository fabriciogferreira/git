# O Prepare escolhe a ação pela etapa. Sem isso o menu moveria ou executaria no passo errado.

from __future__ import annotations

import unittest

import locav_dev_funnel as locav
import olie_dev_funnel as olie
import televisao_dev_funnel as televisao
from prepare.plan import dop_steps, in_progress_name, plan, production_review_name


class PlanTest(unittest.TestCase):
    def test_corrigir_moves_and_executes_olie(self) -> None:
        decision = plan("Corrigir", olie)
        self.assertEqual(decision["action"], "move_and_execute")
        self.assertEqual(decision["to"], "Em progresso")
        self.assertEqual(decision["funnel_step_id"], 1450)

    def test_alias_corrigir_ou_melhorar(self) -> None:
        self.assertEqual(plan("corrigir ou melhorar", olie)["action"], "move_and_execute")

    def test_em_progresso_and_qa_execute(self) -> None:
        progress = plan("Em progresso", olie)
        qa = plan("QA/CR", olie)
        self.assertEqual(progress["action"], "execute")
        self.assertEqual(progress["funnel_step_id"], 1450)
        self.assertEqual(qa["action"], "execute")
        self.assertEqual(qa["funnel_step_id"], 1452)

    def test_revisao_producao_executes(self) -> None:
        self.assertEqual(production_review_name(olie), "Revisão produção")
        decision = plan("Revisão produção", olie)
        self.assertEqual(decision["action"], "execute")
        self.assertEqual(decision["funnel_step_id"], 1454)
        self.assertEqual(plan("revisão de produção", olie)["action"], "execute")
        self.assertEqual(plan("Revisão de produção", televisao)["action"], "execute")
        self.assertEqual(plan("Revisão em Produção", locav)["action"], "execute")

    def test_nao_iniciado_moves_and_executes(self) -> None:
        decision = plan("Não iniciado", olie)
        self.assertEqual(decision["action"], "move_and_execute")
        self.assertEqual(decision["to"], "Em progresso")
        self.assertEqual(decision["funnel_step_id"], 1450)
        self.assertEqual(plan("nao iniciado", olie)["action"], "move_and_execute")

    def test_other_stages_do_nothing(self) -> None:
        for name in ("Validação", "Concluído", "Backlog"):
            self.assertEqual(plan(name, olie)["action"], "none")

    def test_dop_steps_ignore_other_funnels(self) -> None:
        project = {
            "funnel_steps": [
                {
                    "id": 1451,
                    "name": "Corrigir",
                    "project_funnel_id": 286,
                    "catalog_name": "Corrigir",
                },
                {
                    "id": 99,
                    "name": "Outro",
                    "project_funnel_id": 1,
                    "catalog_name": "Outro",
                },
            ]
        }
        self.assertEqual(dop_steps(project, olie), [("Corrigir", 1451)])

    def test_televisao_em_andamento(self) -> None:
        self.assertEqual(in_progress_name(televisao), "Em andamento")
        decision = plan("Corrigir", televisao)
        self.assertEqual(decision["to"], "Em andamento")
        self.assertEqual(decision["funnel_step_id"], 4150)
        self.assertEqual(plan("QA/CR", televisao)["funnel_step_id"], 4151)
        self.assertEqual(plan("Em andamento", televisao)["action"], "execute")
        # alias Olie → TV
        self.assertEqual(plan("Em progresso", televisao)["action"], "execute")

    def test_locav_em_andamento(self) -> None:
        decision = plan("Não iniciado", locav)
        self.assertEqual(decision["to"], "Em andamento")
        self.assertEqual(decision["funnel_step_id"], 1730)

    def test_locav_televisao_revisor_field_ids(self) -> None:
        self.assertEqual(locav.CODE_REVIEW_FORM_ID, 117)
        self.assertEqual(locav.REVISOR_FIELD_ID, 2068)
        self.assertEqual(televisao.CODE_REVIEW_FORM_ID, 117)
        self.assertEqual(televisao.REVISOR_FIELD_ID, 2068)
        self.assertNotEqual(olie.REVISOR_FIELD_ID, locav.REVISOR_FIELD_ID)

    def test_televisao_dop_steps(self) -> None:
        project = {
            "funnel_steps": [
                {
                    "id": 4151,
                    "name": "QA/CR",
                    "project_funnel_id": 728,
                    "catalog_name": "QA/CR",
                }
            ]
        }
        self.assertEqual(dop_steps(project, televisao), [("QA/CR", 4151)])


if __name__ == "__main__":
    unittest.main()
