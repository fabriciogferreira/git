"""Management HTTP + MCP helpers for pre-QA (tokens never printed)."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ENV_D = Path.home() / ".config" / "environment.d"
MCP_URL = os.environ.get("OLIE_MCP_URL", "https://api.olie.ai/mcp/management")
MGMT_BASE = os.environ.get("OLIE_MANAGEMENT_BASE_URL", "https://api.olie.ai/api/management")
UA = "workvm-host-card-pre-qa/1.0"


def _read_env_var(name: str) -> str:
    value = os.environ.get(name) or ""
    if value:
        return value
    if ENV_D.is_dir():
        for path in sorted(ENV_D.glob("*.conf")):
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.startswith(f"{name}="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    return ""


def load_mgmt_token() -> str:
    tok = _read_env_var("OLIE_MANAGEMENT_TOKEN")
    if not tok:
        raise SystemExit("error: OLIE_MANAGEMENT_TOKEN missing in environment.d")
    return tok


def load_mcp_token() -> str:
    tok = _read_env_var("OLIE_FLOW_AI_MCP_TOKEN") or _read_env_var("OLIE_MANAGEMENT_TOKEN")
    if not tok:
        raise SystemExit("error: OLIE_FLOW_AI_MCP_TOKEN / OLIE_MANAGEMENT_TOKEN missing")
    return tok


def http_json(
    method: str,
    url: str,
    token: str,
    body: dict[str, Any] | None = None,
    timeout: int = 120,
) -> Any:
    data = None if body is None else json.dumps(body).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": UA,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} {method} {url}: {err[:800]}") from e
    if not raw.strip():
        return {}
    return json.loads(raw)


def mcp_call(token: str, name: str, arguments: dict[str, Any], req_id: int = 1) -> Any:
    body = json.dumps(
        {
            "jsonrpc": "2.0",
            "id": req_id,
            "method": "tools/call",
            "params": {"name": name, "arguments": arguments},
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        MCP_URL,
        data=body,
        method="POST",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": UA,
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"MCP HTTP {e.code} on {name}: {err[:500]}") from e

    payload = None
    if raw.lstrip().startswith("{"):
        payload = json.loads(raw)
    else:
        for line in raw.splitlines():
            if line.startswith("data:"):
                chunk = line[5:].strip()
                if chunk and chunk != "[DONE]":
                    try:
                        payload = json.loads(chunk)
                    except json.JSONDecodeError:
                        continue
    if not isinstance(payload, dict):
        raise RuntimeError(f"MCP bad response for {name}: {raw[:300]}")
    if "error" in payload:
        raise RuntimeError(f"MCP error {name}: {payload['error']}")
    result = payload.get("result") or {}
    if result.get("isError"):
        raise RuntimeError(f"MCP tool error {name}: {result}")
    content = result.get("content") or []
    texts = [c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text"]
    joined = "\n".join(texts).strip()
    if not joined:
        return result
    try:
        return json.loads(joined)
    except json.JSONDecodeError:
        return {"text": joined}


def get_project_details(mcp_token: str, code: str) -> dict[str, Any]:
    details = mcp_call(mcp_token, "get-project-details-tool", {"project_identifier": code})
    return details.get("project") or details


def get_project_http(mgmt_token: str, project_id: str) -> dict[str, Any]:
    raw = http_json("GET", f"{MGMT_BASE}/projects/{project_id}", mgmt_token)
    return raw.get("project") or raw.get("data") or raw


def project_for_handoff(
    mgmt_token: str,
    project_id: str,
    mcp_project: dict[str, Any],
) -> dict[str, Any]:
    """Usa o HTTP de management e, se o token estiver recusado, o payload do MCP.

    O token de management pode estar vencido enquanto o MCP segue autenticado.
    get-project-details-tool já traz funnels.steps, etapa atual e forms.
    """
    try:
        return get_project_http(mgmt_token, project_id)
    except RuntimeError as exc:
        if "HTTP 401" not in str(exc):
            raise
        return mcp_project


def toggle_checklist(mgmt_token: str, project_id: str, step_checklist_id: int) -> Any:
    return http_json(
        "POST",
        f"{MGMT_BASE}/toggle-funnel-checklist",
        mgmt_token,
        {"project_id": project_id, "step_checklist_id": step_checklist_id},
    )


def move_project_http(
    mgmt_token: str,
    project_id: str,
    step_id: int,
    *,
    unlink_others: bool = True,
    force_funnel_link: bool = False,
) -> Any:
    return http_json(
        "POST",
        f"{MGMT_BASE}/project-bulk-step-move",
        mgmt_token,
        {
            "project_ids": [project_id],
            "step_id": step_id,
            "unlink_others": unlink_others,
            "force_funnel_link": force_funnel_link,
        },
    )


def move_project_mcp(mcp_token: str, code: str, step_id: int) -> Any:
    return mcp_call(
        mcp_token,
        "move-project-to-funnel-step-tool",
        {
            "project_identifier": code,
            "funnel_step_id": step_id,
            "unlink_others": True,
            "force_funnel_link": False,
        },
    )


def me_user(mcp_token: str) -> dict[str, Any]:
    raw = mcp_call(mcp_token, "me-tool", {})
    if isinstance(raw, dict):
        user = raw.get("user") or raw.get("data") or raw
        if isinstance(user, dict) and user.get("id"):
            return user
    return {}


def add_project_assignee(mcp_token: str, code: str, user_id: str) -> Any:
    return mcp_call(
        mcp_token,
        "edit-project-tool",
        {
            "project_identifier": code,
            "users": [{"user_id": user_id, "role": "assignee", "action": "add"}],
        },
    )


def ensure_board_assignee(
    mcp_token: str,
    project: dict[str, Any],
    code: str,
    *,
    dry_run: bool,
) -> dict[str, Any]:
    """Se 'atribuído a' estiver vazio, atribui o usuário autenticado (me-tool).

    Problema: Prepare/Finalize agiam com só creator; filtro 8663 e o board
    pedem assignee. Shared com Finalize (outgoing Em progresso → QA/CR).
    """
    from pre_qa.plan import project_has_assignee

    if project_has_assignee(project):
        return {"status": "ok", "action": "already"}
    if dry_run:
        return {"status": "would_assign", "action": "missing"}
    me = me_user(mcp_token)
    user_id = str(me.get("id") or "").strip()
    if not user_id:
        return {"status": "error", "error": "me-tool sem user id para atribuir"}
    try:
        add_project_assignee(mcp_token, code, user_id)
    except Exception as e:  # noqa: BLE001
        return {"status": "error", "error": str(e)[:300], "user_id": user_id}
    return {
        "status": "assigned",
        "user_id": user_id,
        "name": me.get("name"),
    }


def _funnel_form_target(
    mcp_token: str, project_id: str, form_id: int
) -> tuple[dict[str, Any] | None, str | None]:
    """Return the ProjectFunnelAssignment target for form_id, or (None, error)."""
    try:
        forms = mcp_call(
            mcp_token,
            "get-model-dynamic-forms-tool",
            {"model": "project", "model_id": project_id},
        )
    except Exception as e:  # noqa: BLE001
        return None, f"get-model-dynamic-forms: {e}"[:300]

    groups = (forms.get("forms") or forms) if isinstance(forms, dict) else {}
    targets = list(groups.get("forms_from_project_funnel") or [])
    for candidate in targets:
        if not isinstance(candidate, dict):
            continue
        try:
            if int(candidate.get("form_id") or 0) == int(form_id):
                return candidate, None
        except (TypeError, ValueError):
            continue
    return None, f"Revisor form target (form {form_id}) not found"


def ensure_board_revisor(
    mcp_token: str,
    project: dict[str, Any],
    project_id: str,
    *,
    dry_run: bool,
) -> dict[str, Any]:
    """Se Revisor (form 254 / edge 1463) estiver vazio, seta o usuário autenticado.

    Problema: Finalize colleague Pass→Validação (e Fail→Corrigir) falhava em
    outgoing/incoming filter 8665/8664 sem preencher o campo Revisor.
    """
    from olie_dev_funnel import FUNNEL_CARD_FORM_ID, REVISOR_FIELD_ID
    from pre_qa.plan import project_has_revisor

    if project_has_revisor(project):
        return {"status": "ok", "action": "already"}
    if dry_run:
        return {"status": "would_set", "action": "missing"}

    me = me_user(mcp_token)
    user_id = str(me.get("id") or "").strip()
    if not user_id:
        return {"status": "error", "error": "me-tool sem user id para Revisor"}

    target, err = _funnel_form_target(mcp_token, project_id, int(FUNNEL_CARD_FORM_ID))
    if target is None:
        return {"status": "error", "error": err or "Revisor form target not found"}

    answer = json.dumps(
        [{"id": user_id, "name": me.get("name") or ""}],
        ensure_ascii=False,
    )
    try:
        res = mcp_call(
            mcp_token,
            "set-form-answers-tool",
            {
                "target": target,
                "form_answers": [{"id": int(REVISOR_FIELD_ID), "answer": answer}],
            },
        )
    except Exception as e:  # noqa: BLE001
        return {"status": "error", "error": str(e)[:300], "user_id": user_id}

    return {
        "status": "set",
        "user_id": user_id,
        "name": me.get("name"),
        "result_message": (res.get("message") if isinstance(res, dict) else str(res))[:300],
    }


def add_authenticated_revisor(
    mcp_token: str,
    project: dict[str, Any],
    project_id: str,
    *,
    form_id: int,
    field_id: int,
    dry_run: bool,
) -> dict[str, Any]:
    """Append the authenticated user to Revisor(es) when they are not assignee.

    Locav/Televisão Prepare on QA/CR: Olie has board automation #5625; L/TV do
    not. Colleague opens someone else's card → must appear in Revisor(es)
    without replacing existing revisors. Skip when already assignee or already
    listed.
    """
    from pre_qa.plan import (
        project_revisor_answer,
        project_user_is_assignee,
        project_user_is_revisor,
        revisor_answer_entries,
    )

    me = me_user(mcp_token)
    user_id = str(me.get("id") or "").strip()
    if not user_id:
        return {"status": "error", "error": "me-tool sem user id para Revisor(es)"}

    if project_user_is_assignee(project, user_id):
        return {"status": "ok", "action": "assignee_skip", "user_id": user_id}

    if project_user_is_revisor(project, user_id, field_id=field_id):
        return {"status": "ok", "action": "already", "user_id": user_id}

    if dry_run:
        return {"status": "would_add", "action": "missing", "user_id": user_id}

    entries = revisor_answer_entries(
        project_revisor_answer(project, field_id=field_id)
    )
    entries.append({"id": user_id, "name": str(me.get("name") or "")})

    target, err = _funnel_form_target(mcp_token, project_id, int(form_id))
    if target is None:
        return {"status": "error", "error": err or "Revisor(es) form target not found"}

    answer = json.dumps(entries, ensure_ascii=False)
    try:
        res = mcp_call(
            mcp_token,
            "set-form-answers-tool",
            {
                "target": target,
                "form_answers": [{"id": int(field_id), "answer": answer}],
            },
        )
    except Exception as e:  # noqa: BLE001
        return {"status": "error", "error": str(e)[:300], "user_id": user_id}

    return {
        "status": "added",
        "user_id": user_id,
        "name": me.get("name"),
        "result_message": (res.get("message") if isinstance(res, dict) else str(res))[:300],
    }
