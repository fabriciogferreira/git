# Decide o que o Prepare faz a partir da etapa DOP atual.
# Problema: o prompt movia Corrigir e o chat não sabia quando iniciar o timer.

from __future__ import annotations

from typing import Any

from olie_dev_funnel import FUNNEL_ID, STEP_IDS, STEPS, normalize_step_name

EXECUTE_STEPS = frozenset({"Em progresso", "QA/CR"})
MOVE_FROM = "Corrigir"
# Não iniciado: atribui + move + inicia execução num único Prepare.
MOVE_AND_EXECUTE_FROM = "Não iniciado"
MOVE_TO = "Em progresso"


def dop_steps(project: dict[str, Any]) -> list[tuple[str, int]]:
    found: list[tuple[str, int]] = []
    for step in project.get("funnel_steps") or []:
        if not isinstance(step, dict):
            continue
        funnel_id = int(step.get("project_funnel_id") or 0)
        step_id = int(step.get("id") or 0)
        if funnel_id != FUNNEL_ID and step_id not in STEP_IDS:
            continue
        canon = normalize_step_name(str(step.get("catalog_name") or step.get("name") or ""))
        if canon is None or step_id not in STEP_IDS:
            continue
        found.append((canon, step_id))
    return found


def plan(step_name: str) -> dict[str, Any]:
    canon = normalize_step_name(step_name)
    if canon == MOVE_FROM:
        return {
            "action": "move",
            "from": canon,
            "to": MOVE_TO,
            "funnel_step_id": STEPS[MOVE_TO],
        }
    if canon == MOVE_AND_EXECUTE_FROM:
        return {
            "action": "move_and_execute",
            "from": canon,
            "to": MOVE_TO,
            "funnel_step_id": STEPS[MOVE_TO],
        }
    if canon in EXECUTE_STEPS:
        return {
            "action": "execute",
            "step": canon,
            "funnel_step_id": STEPS[canon],
        }
    return {"action": "none", "step": canon or (step_name or "").strip()}
