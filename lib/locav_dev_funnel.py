# Funil Dev - Locav — ids estáveis (espelho do board EsOlie).
# Problema: Card Spec / dump validavam etapas Locav contra o catálogo Olie
# (1732 QA/CR ≠ 1452) e abortavam o dump.

from __future__ import annotations

FUNNEL_ID = 333
FUNNEL_NAME = "Dev - Locav"

# name → funnel_step_id
STEPS: dict[str, int] = {
    "Backlog": 1728,
    "Planejamento": 1729,
    "Não iniciado": 3040,
    "Em andamento": 1730,
    "Corrigir": 1731,
    "QA/CR": 1732,
    "Validação": 1733,
    "Revisão em Produção": 1734,
    "Concluído": 1735,
    "Cancelado/Duplicado": 7780,
}

STEP_IDS: frozenset[int] = frozenset(STEPS.values())
ID_TO_NAME: dict[int, str] = {v: k for k, v in STEPS.items()}

# Locav não usa o form Olie 762 de documentação Postman no Finalize.
DOCS_FORM_ID: int | None = None
DOCS_FUNNEL_STEP_ID = STEPS["QA/CR"]
DOCS_FIELD_RADIO: int | None = None
DOCS_FIELD_DETAIL: int | None = None

# Form "[ES] | Code Review" no funil — Revisor(es) (shared com Televisão; form_id do funil = 117).
CODE_REVIEW_FORM_ID = 117
REVISOR_FIELD_ID = 2068

PROJECT_SLIM_FILENAME = "project.slim.json"
PRE_QA_DOCS_FILENAME = "pre-qa-docs.json"


def normalize_step_name(name: str) -> str | None:
    raw = (name or "").strip().casefold()
    aliases = {
        "corrigir": "Corrigir",
        "corrigir ou melhorar": "Corrigir",
        "revisão em produção": "Revisão em Produção",
        "revisao em producao": "Revisão em Produção",
        "revisão de produção": "Revisão em Produção",
        "revisao de producao": "Revisão em Produção",
        "revisão produção": "Revisão em Produção",
        "revisao producao": "Revisão em Produção",
        "concluído": "Concluído",
        "concluido": "Concluído",
        "done": "Concluído",
        "qa/cr": "QA/CR",
        "não iniciado": "Não iniciado",
        "nao iniciado": "Não iniciado",
        "em andamento": "Em andamento",
        "em progresso": "Em andamento",
        "validação": "Validação",
        "validacao": "Validação",
        "backlog": "Backlog",
        "planejamento": "Planejamento",
        "cancelado/duplicado": "Cancelado/Duplicado",
        "cancelado": "Cancelado/Duplicado",
        "duplicado": "Cancelado/Duplicado",
    }
    if raw in aliases:
        return aliases[raw]
    for canonical in STEPS:
        if canonical.casefold() == raw:
            return canonical
    return None


def step_id_for_name(name: str) -> int | None:
    canon = normalize_step_name(name)
    return STEPS.get(canon) if canon else None
