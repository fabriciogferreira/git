# Resolve o catálogo de funil Dev pelo projeto host-card.
# Problema: olie_card_dump importava só olie_dev_funnel; Locav/Televisão
# falhavam no slim (ids de etapa fora do catálogo Olie).

from __future__ import annotations

from types import ModuleType

_PROJECTS = frozenset({"olie", "locav", "televisao"})


def load(project: str) -> ModuleType:
    key = (project or "olie").strip().lower()
    if key not in _PROJECTS:
        raise SystemExit(
            f"error: funnel catalog project must be olie|locav|televisao, got {project!r}"
        )
    if key == "olie":
        import olie_dev_funnel as mod
    elif key == "televisao":
        import televisao_dev_funnel as mod
    else:
        import locav_dev_funnel as mod
    return mod
