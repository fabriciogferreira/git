# Funil Dev - Olie Principal — ids estáveis (espelho de funnel-dev-olie-principal.md).
# Problema: dump/pre-qa precisam validar etapa e forms sem re-fetch do catálogo inteiro.

from __future__ import annotations

FUNNEL_ID = 286
FUNNEL_NAME = "Dev - Olie Principal"

# name → funnel_step_id
STEPS: dict[str, int] = {
    "Backlog": 1448,
    "Não iniciado": 1449,
    "Em progresso": 1450,
    "Corrigir": 1451,
    "QA/CR": 1452,
    "Validação": 1453,
    "Revisão produção": 1454,
    "Concluído": 1455,
}

STEP_IDS: frozenset[int] = frozenset(STEPS.values())
ID_TO_NAME: dict[int, str] = {v: k for k, v in STEPS.items()}

# Form "[Olie] [Desenvolvimento] Documentação da api" on QA/CR
DOCS_FORM_ID = 762
DOCS_FUNNEL_STEP_ID = STEPS["QA/CR"]
DOCS_FIELD_RADIO = 4163  # Precisa atualizar a documentação do api-main no Postman?
DOCS_FIELD_DETAIL = 4164  # Adicione informações sobre o que precisa ser atualizado

# Form "[Olie] [Desenvolvimento] Card (funil)" — Revisor (QA/CR outgoing 8665 / Corrigir incoming 8664)
FUNNEL_CARD_FORM_ID = 254
REVISOR_FIELD_ID = 1463

PRE_QA_DOCS_FILENAME = "pre-qa-docs.json"
PROJECT_SLIM_FILENAME = "project.slim.json"


def normalize_step_name(name: str) -> str | None:
    raw = (name or "").strip().casefold()
    aliases = {
        "corrigir": "Corrigir",
        "corrigir ou melhorar": "Corrigir",
        "revisão de produção": "Revisão produção",
        "revisao de producao": "Revisão produção",
        "revisão produção": "Revisão produção",
        "revisao producao": "Revisão produção",
        "concluído": "Concluído",
        "concluido": "Concluído",
        "done": "Concluído",
        "qa/cr": "QA/CR",
        "não iniciado": "Não iniciado",
        "nao iniciado": "Não iniciado",
        "em progresso": "Em progresso",
        "validação": "Validação",
        "validacao": "Validação",
        "backlog": "Backlog",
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
