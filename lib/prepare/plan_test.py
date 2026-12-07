# O Prepare escolhe a ação pela etapa. Sem isso o menu moveria ou executaria no passo errado.

from __future__ import annotations

import unittest

from prepare.plan import dop_steps, plan


class PlanTest(unittest.TestCase):
    def test_corrigir_moves_and_executes(self) -> None:
        decision = plan("Corrigir")
        self.assertEqual(decision["action"], "move_and_execute")
        self.assertEqual(decision["to"], "Em progresso")
        self.assertEqual(decision["funnel_step_id"], 1450)

    def test_alias_corrigir_ou_melhorar(self) -> None:
        self.assertEqual(plan("corrigir ou melhorar")["action"], "move_and_execute")

    def test_em_progresso_and_qa_execute(self) -> None:
        progress = plan("Em progresso")
        qa = plan("QA/CR")
        self.assertEqual(progress["action"], "execute")
        self.assertEqual(progress["funnel_step_id"], 1450)
        self.assertEqual(qa["action"], "execute")
        self.assertEqual(qa["funnel_step_id"], 1452)

    def test_nao_iniciado_moves_and_executes(self) -> None:
        decision = plan("Não iniciado")
        self.assertEqual(decision["action"], "move_and_execute")
        self.assertEqual(decision["to"], "Em progresso")
        self.assertEqual(decision["funnel_step_id"], 1450)
        self.assertEqual(plan("nao iniciado")["action"], "move_and_execute")

    def test_other_stages_do_nothing(self) -> None:
        for name in ("Validação", "Concluído", "Backlog"):
            self.assertEqual(plan(name)["action"], "none")

    def test_dop_steps_ignore_other_funnels(self) -> None:
        project = {
            "funnel_steps": [
                {"id": 1451, "name": "Corrigir", "project_funnel_id": 286, "catalog_name": "Corrigir"},
                {"id": 99, "name": "Outro", "project_funnel_id": 1, "catalog_name": "Outro"},
            ]
        }
        self.assertEqual(dop_steps(project), [("Corrigir", 1451)])


if __name__ == "__main__":
    unittest.main()
