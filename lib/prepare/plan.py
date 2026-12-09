# Decide o que o Prepare faz a partir da etapa Dev atual.
# Problema: o prompt movia Corrigir/Não iniciado e o chat não sabia quando iniciar
# o timer. Catálogo por projeto (Olie Em progresso vs Locav/TV Em andamento).

from __future__ import annotations

from types import ModuleType
from typing import Any

MOVE_AND_EXECUTE_FROM = frozenset({"Não iniciado", "Corrigir"})


def in_progress_name(catalog: ModuleType) -> str:
    for name in ("Em progresso", "Em andamento"):
        if name in catalog.STEPS:
            return name
    raise KeyError(f"funil sem etapa em progresso: {getattr(catalog, 'FUNNEL_NAME', catalog)}")


def production_review_name(catalog: ModuleType) -> str | None:
    # Olie / Locav / Televisão usam rótulos diferentes para a mesma etapa lógica.
    for name in ("Revisão produção", "Revisão de produção", "Revisão em Produção"):
        if name in catalog.STEPS:
            return name
    return None


def execute_steps(catalog: ModuleType) -> frozenset[str]:
    steps = {in_progress_name(catalog), "QA/CR"}
    prod = production_review_name(catalog)
    if prod is not None:
        steps.add(prod)
    return frozenset(steps)


def dop_steps(project: dict[str, Any], catalog: ModuleType) -> list[tuple[str, int]]:
    found: list[tuple[str, int]] = []
    funnel_id = int(catalog.FUNNEL_ID)
    step_ids = catalog.STEP_IDS
    for step in project.get("funnel_steps") or []:
        if not isinstance(step, dict):
            continue
        fid = int(step.get("project_funnel_id") or 0)
        step_id = int(step.get("id") or 0)
        if fid != funnel_id and step_id not in step_ids:
            continue
        canon = catalog.normalize_step_name(
            str(step.get("catalog_name") or step.get("name") or "")
        )
        if canon is None or step_id not in step_ids:
            continue
        found.append((canon, step_id))
    return found


def plan(step_name: str, catalog: ModuleType) -> dict[str, Any]:
    canon = catalog.normalize_step_name(step_name)
    move_to = in_progress_name(catalog)
    if canon in MOVE_AND_EXECUTE_FROM:
        return {
            "action": "move_and_execute",
            "from": canon,
            "to": move_to,
            "funnel_step_id": catalog.STEPS[move_to],
        }
    if canon in execute_steps(catalog):
        return {
            "action": "execute",
            "step": canon,
            "funnel_step_id": catalog.STEPS[canon],
        }
    return {"action": "none", "step": canon or (step_name or "").strip()}
