#!/usr/bin/env python3
"""Prepare: deixa o card pronto para o prompt (Olie / Locav / Televisão).

Não iniciado ou Corrigir → em progresso/andamento + inicia a execução.
Em progresso/andamento, QA/CR ou Revisão de produção → inicia a execução.
Se 'atribuído a' estiver vazio, preenche com o usuário autenticado e segue.
Locav/Televisão em QA/CR: se o card não está atribuído a mim e eu não estou
em Revisor(es), adiciona o usuário autenticado como revisor.
Outra etapa: não move e não executa.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lib"))

import dev_funnel  # noqa: E402
from pre_qa.mgmt import (  # noqa: E402
    add_authenticated_revisor,
    ensure_board_assignee,
    get_project_details,
    load_mcp_token,
    mcp_call,
    move_project_mcp,
)
from prepare.plan import dop_steps, plan  # noqa: E402

_PROJECTS = frozenset({"olie", "locav", "televisao"})
_PREPARE_REVISOR_PROJECTS = frozenset({"locav", "televisao"})


def _execution_summary(result: Any) -> str:
    if not isinstance(result, dict):
        return "execução iniciada"
    execution = result.get("project_execution") or result
    if not isinstance(execution, dict):
        return "execução iniciada"
    ident = execution.get("id") or execution.get("uuid") or ""
    started = execution.get("started_at") or ""
    bits = ["execução iniciada"]
    if ident:
        bits.append(str(ident))
    if started:
        bits.append(str(started))
    return " ".join(bits)


def _print_assignee(meta: dict[str, Any]) -> None:
    status = meta.get("status")
    if status == "ok":
        print("Atribuído a: já preenchido.")
        return
    if status == "assigned":
        who = meta.get("name") or meta.get("user_id") or "?"
        print(f"Atribuído a: {who}.")
        return
    if status == "error":
        print(f"Atribuído a: falhou ({meta.get('error')}).", file=sys.stderr)


def _print_revisor(meta: dict[str, Any]) -> None:
    status = meta.get("status")
    action = meta.get("action")
    if status == "ok" and action == "assignee_skip":
        print("Revisor(es): pulado (card atribuído a mim).")
        return
    if status == "ok" and action == "already":
        print("Revisor(es): já estou na lista.")
        return
    if status == "added":
        who = meta.get("name") or meta.get("user_id") or "?"
        print(f"Revisor(es): adicionado {who}.")
        return
    if status == "error":
        print(f"Revisor(es): falhou ({meta.get('error')}).", file=sys.stderr)


def _ensure_qa_revisor(
    token: str,
    project_key: str,
    catalog: Any,
    project: dict[str, Any],
    step_name: str,
) -> dict[str, Any] | None:
    """Locav/TV QA/CR: add me as Revisor(es) when not assignee and not listed."""
    if project_key not in _PREPARE_REVISOR_PROJECTS:
        return None
    if step_name != "QA/CR":
        return None
    form_id = getattr(catalog, "CODE_REVIEW_FORM_ID", None)
    field_id = getattr(catalog, "REVISOR_FIELD_ID", None)
    if form_id is None or field_id is None:
        return {
            "status": "error",
            "error": f"{project_key} sem CODE_REVIEW_FORM_ID/REVISOR_FIELD_ID",
        }
    project_id = str(project.get("id") or "").strip()
    if not project_id:
        return {"status": "error", "error": "project id ausente para Revisor(es)"}
    return add_authenticated_revisor(
        token,
        project,
        project_id,
        form_id=int(form_id),
        field_id=int(field_id),
        dry_run=False,
    )


def _start_execution(token: str, code: str, step_name: str, step_id: int) -> int:
    result = mcp_call(
        token,
        "start-project-execution-tool",
        {"project_identifier": code, "funnel_step_id": step_id},
        req_id=2,
    )
    print(f"{step_name}: {_execution_summary(result)}")
    return 0


def prepare(project_key: str, code: str) -> int:
    catalog = dev_funnel.load(project_key)
    token = load_mcp_token()
    project = get_project_details(token, code)
    steps = dop_steps(project, catalog)
    if len(steps) != 1:
        shown = ", ".join(f"{name} ({sid})" for name, sid in steps) or "nenhuma"
        print(
            f"Prepare precisa de uma etapa Dev ({catalog.FUNNEL_NAME}); achei: {shown}",
            file=sys.stderr,
        )
        return 1

    name, step_id = steps[0]
    decision = plan(name, catalog)
    action = decision["action"]
    if action == "none":
        print(f"Prepare não age em '{decision['step']}'.")
        return 2

    assignee = ensure_board_assignee(token, project, code, dry_run=False)
    _print_assignee(assignee)
    if assignee.get("status") == "error":
        print(
            "Prepare parou: card sem 'atribuído a' e falha ao atribuir o usuário autenticado.",
            file=sys.stderr,
        )
        return 1

    # After assignee fill: empty cards become mine → revisor skip is correct.
    if assignee.get("status") == "assigned":
        project = get_project_details(token, code)

    revisor = _ensure_qa_revisor(token, project_key, catalog, project, name)
    if revisor is not None:
        _print_revisor(revisor)
        if revisor.get("status") == "error":
            print(
                "Prepare parou: falha ao adicionar o usuário autenticado em Revisor(es).",
                file=sys.stderr,
            )
            return 1

    if action == "move_and_execute":
        move_project_mcp(token, code, int(decision["funnel_step_id"]))
        again = get_project_details(token, code)
        now = dop_steps(again, catalog)
        if not any(step_name == decision["to"] for step_name, _sid in now):
            print(
                f"Move para {decision['to']} não confirmou. Etapas agora: {now}",
                file=sys.stderr,
            )
            return 1
        print(f"Movido de {name} para {decision['to']}.")
        return _start_execution(
            token, code, str(decision["to"]), int(decision["funnel_step_id"])
        )

    return _start_execution(token, code, name, step_id)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Prepare an Olie/Locav/Televisão card for the prompt"
    )
    parser.add_argument("--project", required=True)
    parser.add_argument("--code", required=True)
    args = parser.parse_args(argv)
    project = (args.project or "").strip().lower()
    if project not in _PROJECTS:
        print(
            "Prepare cobre olie|locav|televisao "
            f"(recebi {args.project!r}).",
            file=sys.stderr,
        )
        return 2
    try:
        return prepare(project, args.code.strip())
    except Exception as exc:  # noqa: BLE001 — surface MCP/HTTP without a traceback dump
        print(f"Prepare falhou: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
