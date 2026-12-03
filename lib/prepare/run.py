#!/usr/bin/env python3
"""Prepare: deixa o card pronto para o prompt.

Corrigir → Em progresso. Em progresso ou QA/CR → inicia a execução.
Outra etapa: não move e não executa.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lib"))

from pre_qa.mgmt import get_project_details, load_mcp_token, mcp_call, move_project_mcp  # noqa: E402
from prepare.plan import dop_steps, plan  # noqa: E402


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


def prepare(code: str) -> int:
    token = load_mcp_token()
    project = get_project_details(token, code)
    steps = dop_steps(project)
    if len(steps) != 1:
        shown = ", ".join(f"{name} ({sid})" for name, sid in steps) or "nenhuma"
        print(f"Prepare precisa de uma etapa DOP; achei: {shown}", file=sys.stderr)
        return 1

    name, step_id = steps[0]
    decision = plan(name)
    action = decision["action"]
    if action == "none":
        print(f"Prepare não age em '{decision['step']}'.")
        return 2

    if action == "move":
        move_project_mcp(token, code, int(decision["funnel_step_id"]))
        again = get_project_details(token, code)
        now = dop_steps(again)
        if not any(step_name == decision["to"] for step_name, _sid in now):
            print(
                f"Move para {decision['to']} não confirmou. Etapas agora: {now}",
                file=sys.stderr,
            )
            return 1
        print(f"Movido de {name} para {decision['to']}.")
        print("Rode Prepare de novo para iniciar a execução.")
        return 0

    result = mcp_call(
        token,
        "start-project-execution-tool",
        {"project_identifier": code, "funnel_step_id": step_id},
        req_id=2,
    )
    print(f"{name}: {_execution_summary(result)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Prepare a DOP card for the prompt")
    parser.add_argument("--project", required=True)
    parser.add_argument("--code", required=True)
    args = parser.parse_args(argv)
    if args.project != "olie":
        print("Prepare só cobre o funil DOP (project olie).", file=sys.stderr)
        return 2
    try:
        return prepare(args.code.strip())
    except Exception as exc:  # noqa: BLE001 — surface MCP/HTTP without a traceback dump
        print(f"Prepare falhou: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
