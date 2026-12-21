#!/usr/bin/env python3
"""Dump card project + Caderno + media + PRs to markdown under olie/cards/<CODE>/.

Problema: implementation/correction pediam ao agente get-project / notebook / media
via MCP e os PRs via GitHub (reviews, threads, comentários), gastando tokens.
O manager dispara isto; o agente só lê os .md (PRs em prs.md, via gh no host).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import dev_funnel  # noqa: E402
from olie_dev_funnel import PROJECT_SLIM_FILENAME  # noqa: E402 — shared filename

MCP_URL = os.environ.get("OLIE_MCP_URL", "https://api.olie.ai/mcp/management")
ENV_D = Path.home() / ".config" / "environment.d"


def load_token() -> str:
    value = os.environ.get("OLIE_FLOW_AI_MCP_TOKEN") or os.environ.get("OLIE_MANAGEMENT_TOKEN") or ""
    if value:
        return value
    if ENV_D.is_dir():
        for path in sorted(ENV_D.glob("*.conf")):
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                if line.startswith("OLIE_FLOW_AI_MCP_TOKEN="):
                    value = line.split("=", 1)[1].strip().strip('"').strip("'")
                elif line.startswith("OLIE_MANAGEMENT_TOKEN=") and not value:
                    value = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not value:
        raise SystemExit("error: set OLIE_FLOW_AI_MCP_TOKEN in ~/.config/environment.d/*.conf")
    return value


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
            # Cloudflare 1010 bans default Python-urllib signature.
            "User-Agent": "workvm-olie-card-dump/1.0 (curl-compatible)",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        raise SystemExit(f"MCP HTTP {e.code} on {name}: {err[:500]}") from e

    # SSE or plain JSON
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
        raise SystemExit(f"MCP bad response for {name}: {raw[:300]}")
    if "error" in payload:
        raise SystemExit(f"MCP error {name}: {payload['error']}")
    result = payload.get("result") or {}
    if result.get("isError"):
        raise SystemExit(f"MCP tool error {name}: {result}")
    content = result.get("content") or []
    texts = [c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text"]
    joined = "\n".join(texts).strip()
    if not joined:
        return result
    try:
        return json.loads(joined)
    except json.JSONDecodeError:
        return {"text": joined}


def strip_signed_urls(md: str) -> str:
    # Drop query strings on https URLs (signed S3 expire)
    return re.sub(r"(https://[^\s)\]]+)\?[^\s)\]]+", r"\1", md)


def slugify(name: str, page_id: Any) -> str:
    base = re.sub(r"[^a-zA-Z0-9._-]+", "-", (name or "page").strip()).strip("-").lower()
    if not base:
        base = "page"
    return f"{page_id}-{base[:60]}"


def walk_pages(nodes: list[Any], acc: list[dict[str, Any]], depth: int = 0) -> None:
    for node in nodes or []:
        if not isinstance(node, dict):
            continue
        acc.append(
            {
                "id": node.get("id"),
                "name": node.get("name") or "",
                "parent_id": node.get("parent_id"),
                "order": node.get("order"),
                "revision": node.get("revision"),
                "depth": depth,
            }
        )
        walk_pages(node.get("children") or [], acc, depth + 1)


def md_escape_fence(text: str) -> str:
    return text.replace("```", "``\u200b`")


def slim_tags(project: dict[str, Any]) -> list[dict[str, Any]]:
    """Project N:N FunnelTag (each tag belongs to one funnel via project_funnel_id).

    Keep the API list as-is (all funnels); agents filter by FUNNEL_ID for branch grupo.
    Soft-deleted tags are omitted.
    """
    out: list[dict[str, Any]] = []
    for tag in project.get("tags") or []:
        if not isinstance(tag, dict):
            continue
        if tag.get("deleted_at"):
            continue
        pivot = tag.get("pivot") if isinstance(tag.get("pivot"), dict) else {}
        slim_pivot: dict[str, Any] | None = None
        if pivot:
            slim_pivot = {
                "id": pivot.get("id"),
                "funnel_tag_id": pivot.get("funnel_tag_id"),
                "project_id": pivot.get("project_id"),
            }
        out.append(
            {
                "id": tag.get("id"),
                "name": tag.get("name"),
                "color": tag.get("color"),
                "project_funnel_id": tag.get("project_funnel_id"),
                "pivot": slim_pivot,
            }
        )
    return out


def _int_or_none(value: Any) -> int | None:
    try:
        if value is None or value == "":
            return None
        return int(value)
    except (TypeError, ValueError):
        return None


def catalog_funnel_steps(project: dict[str, Any], funnel: Any) -> list[dict[str, Any]]:
    """Keep dump-funnel steps; ignore other funnels on the same card.

    Problema: OS-575 fica em QA/CR no Dev - Olie Principal e em Em andamento
    no funil Olie - Suporte. Validar todas as funnel_steps contra o catálogo
    Dev abortava o Card Spec (`1558` fora de 1448–1455).
    """
    catalog_fid = int(funnel.FUNNEL_ID)
    step_ids = funnel.STEP_IDS
    id_to_name = funnel.ID_TO_NAME
    steps_out: list[dict[str, Any]] = []
    for step in project.get("funnel_steps") or []:
        if not isinstance(step, dict):
            continue
        sid_i = _int_or_none(step.get("id"))
        if sid_i is None:
            continue
        pfid_i = _int_or_none(step.get("project_funnel_id"))
        if pfid_i is not None and pfid_i != catalog_fid:
            continue
        if sid_i not in step_ids:
            raise SystemExit(
                f"error: current funnel_step id {sid_i} ({step.get('name')!r}) "
                f"is not in {funnel.FUNNEL_NAME} catalog {sorted(step_ids)}"
            )
        slim_step = dict(step)
        slim_step["catalog_name"] = id_to_name.get(sid_i)
        steps_out.append(slim_step)
    return steps_out


def slim_project(project: dict[str, Any], funnel: Any) -> dict[str, Any]:
    """Keep only fields the agent/pre-qa contract needs (see teste.json shape)."""
    docs_form_id = funnel.DOCS_FORM_ID
    steps_out = catalog_funnel_steps(project, funnel)

    docs_blocks: list[dict[str, Any]] = []
    if docs_form_id is not None:
        for block in project.get("all_forms_answers") or []:
            if not isinstance(block, dict):
                continue
            form = block.get("form") or {}
            form_id = block.get("form_id") or form.get("id")
            try:
                if int(form_id) != int(docs_form_id):
                    continue
            except (TypeError, ValueError):
                continue
            docs_blocks.append(block)

    return {
        "project": {
            "id": project.get("id"),
            "code": project.get("code"),
            "name": project.get("name"),
            "description": project.get("description"),
            "parent_id": project.get("parent_id"),
            "children": slim_children(project),
            "funnel_steps": steps_out,
            "tags": slim_tags(project),
            "all_forms_answers": docs_blocks,
        }
    }


def slim_children(project: dict[str, Any]) -> list[dict[str, Any]]:
    """Direct kids from get-project `children` (id/code/name only)."""
    out: list[dict[str, Any]] = []
    for child in project.get("children") or []:
        if not isinstance(child, dict):
            continue
        code = str(child.get("code") or "").strip().upper() or None
        cid = child.get("id")
        if not code and not cid:
            continue
        out.append({"id": cid, "code": code, "name": child.get("name")})
    return out


def child_dump_targets(project: dict[str, Any]) -> list[str]:
    """Prefer CODE, else id — targets for recursive Card Spec dumps."""
    targets: list[str] = []
    for child in slim_children(project):
        target = child.get("code") or child.get("id")
        if target:
            targets.append(str(target))
    return targets


CITED_MAX = 40
_CARD_CODE_RE = re.compile(r"\b([A-Z][A-Z0-9]{1,15}-\d+)\b")
_CARD_UUID = (
    r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
)
# Project id only when the text labels it as a card/project id — not a bare UUID.
_CARD_ID_RE = re.compile(
    rf"\b(?:id|project_id|parent_id)\b\s*[:=]?\s*`?({_CARD_UUID})`?",
    re.IGNORECASE,
)
_UUID_ONLY_RE = re.compile(rf"^{_CARD_UUID}$", re.IGNORECASE)


def cited_card_targets(texts: list[str], *, self_code: str = "") -> list[str]:
    """Card codes / labeled project ids cited in this card's description + Caderno."""
    self_u = (self_code or "").strip().upper()
    found: list[str] = []
    seen: set[str] = set()
    for text in texts:
        blob = text or ""
        for match in _CARD_CODE_RE.finditer(blob):
            code = match.group(1).upper()
            if code == self_u or code in seen:
                continue
            seen.add(code)
            found.append(code)
        for match in _CARD_ID_RE.finditer(blob):
            cid = match.group(1).lower()
            if cid in seen:
                continue
            seen.add(cid)
            found.append(cid)
        if len(found) >= CITED_MAX:
            return found[:CITED_MAX]
    return found


def cited_stage_row(
    project: dict[str, Any],
    dumped_at: str,
    funnel: Any | None = None,
) -> dict[str, Any]:
    if funnel is not None:
        steps = catalog_funnel_steps(project, funnel)
    else:
        steps = project.get("funnel_steps") or []
    step = steps[0] if steps and isinstance(steps[0], dict) else {}
    stage = step.get("catalog_name") or step.get("name") or ""
    return {
        "code": str(project.get("code") or "").strip().upper(),
        "id": project.get("id"),
        "name": project.get("name") or "",
        "stage": stage,
        "stage_id": step.get("id"),
        "dumped_at": dumped_at,
    }


def write_cited_index(
    out: Path,
    rows: list[dict[str, Any]],
    dumped_at: str,
    code: str,
) -> None:
    lines = [
        f"# Cited cards — {code}",
        "",
        f"_Dumped at {dumped_at}_",
        "",
        "Stages of cards cited by **this** card (Caderno / description). "
        "One hop. Do not MCP `get-project-details` for these stages. "
        "Leftover sibling folders from older sessions may be stale — trust this file.",
        "",
        "| Code | Name | Stage |",
        "| --- | --- | --- |",
    ]
    if not rows:
        lines.append("| — | _none cited_ | — |")
    for row in rows:
        err = row.get("error")
        stage = f"error: {err}" if err else (row.get("stage") or "—")
        lines.append(
            f"| `{row.get('code') or row.get('id') or '?'}` | "
            f"{row.get('name') or '—'} | {stage} |"
        )
    lines.append("")
    (out / "cited.md").write_text("\n".join(lines), encoding="utf-8")
    (out / "cited.json").write_text(
        json.dumps({"code": code, "dumped_at": dumped_at, "cards": rows}, indent=2)
        + "\n",
        encoding="utf-8",
    )


def _patch_project_md_stage(project_md: Path, row: dict[str, Any]) -> None:
    if not project_md.is_file():
        return
    text = project_md.read_text(encoding="utf-8")
    stage = row.get("stage") or "—"
    stage_id = row.get("stage_id") or "—"
    block = (
        "## Current funnel step\n\n"
        f"- `{stage_id}` {stage} (catalog: **{stage}**)\n"
    )
    patched, n = re.subn(
        r"## Current funnel step\n.*?(?=\n## |\Z)",
        block + "\n",
        text,
        count=1,
        flags=re.DOTALL,
    )
    if n:
        project_md.write_text(patched, encoding="utf-8")


def cited_folder(cards_root: Path, target: str, project_id: str | None = None) -> Path:
    """Resolve cards/<CODE> for a cited code or a labeled project UUID."""
    raw = str(target or "").strip()
    if raw and not _UUID_ONLY_RE.match(raw):
        return Path(cards_root) / raw.upper()
    want = (project_id or raw).strip().lower()
    root = Path(cards_root)
    if want and root.is_dir():
        for slim_path in root.glob(f"*/{PROJECT_SLIM_FILENAME}"):
            try:
                slim = json.loads(slim_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            proj = slim.get("project") if isinstance(slim, dict) else None
            if isinstance(proj, dict) and str(proj.get("id") or "").lower() == want:
                return slim_path.parent
    return root / (raw.upper() if raw else want)


def refresh_cited_card_folder(
    cards_root: Path,
    project: dict[str, Any],
    dumped_at: str,
    funnel: Any | None = None,
) -> dict[str, Any]:
    """Refresh stage on disk. Full dumps keep notebook/media/prs; others stay stage-only."""
    row = cited_stage_row(project, dumped_at, funnel)
    if funnel is not None:
        catalog_steps = catalog_funnel_steps(project, funnel)
    else:
        catalog_steps = [
            step
            for step in (project.get("funnel_steps") or [])
            if isinstance(step, dict)
        ]
    code = row.get("code") or ""
    if not code:
        row["error"] = "cited card has no code"
        return row
    out = Path(cards_root) / code
    out.mkdir(parents=True, exist_ok=True)
    (out / "stage.json").write_text(
        json.dumps(row, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    full_dump = (out / "notebook").is_dir() or (out / "media.md").is_file()
    if full_dump:
        slim_path = out / PROJECT_SLIM_FILENAME
        if slim_path.is_file():
            try:
                slim = json.loads(slim_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                slim = {}
            proj = slim.get("project") if isinstance(slim, dict) else None
            if isinstance(proj, dict):
                steps = catalog_steps
                if steps:
                    proj["funnel_steps"] = steps
                    slim["project"] = proj
                    slim_path.write_text(
                        json.dumps(slim, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8",
                    )
        _patch_project_md_stage(out / "project.md", row)
        return row

    slim = {
        "project": {
            "id": project.get("id"),
            "code": code,
            "name": project.get("name"),
            "description": project.get("description"),
            "parent_id": project.get("parent_id"),
            "children": [],
            "funnel_steps": catalog_steps,
            "tags": [],
            "all_forms_answers": [],
        }
    }
    (out / PROJECT_SLIM_FILENAME).write_text(
        json.dumps(slim, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    stage = row.get("stage") or "—"
    stage_id = row.get("stage_id") or "—"
    (out / "project.md").write_text(
        "\n".join(
            [
                f"# {code} — {project.get('name') or ''}",
                "",
                f"_Dumped at {dumped_at} (cited stage only)_",
                "",
                f"- id: `{project.get('id')}`",
                f"- code: `{code}`",
                "",
                "## Description",
                "",
                str(project.get("description") or "_(empty)_"),
                "",
                "## Current funnel step",
                "",
                f"- `{stage_id}` {stage} (catalog: **{stage}**)",
                "",
            ]
        ),
        encoding="utf-8",
    )
    return row


def write_project_slim(out: Path, project: dict[str, Any], funnel: Any) -> dict[str, Any]:
    payload = slim_project(project, funnel)
    (out / PROJECT_SLIM_FILENAME).write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return payload


# Timeline is newest-first. First Campo Branch / Gerador hit is the current name.
_BRANCH_FIELD_RE = re.compile(
    r"Campo\s+(?:<b>)?Branch(?:</b>)?\s+alterada\s+de\s+.+?\s+para\s+"
    r"(?:<b>)?([^\s<]+)",
    re.IGNORECASE | re.DOTALL,
)
_BRANCH_GENERATOR_RE = re.compile(
    r"\[Gerador de branch\]\s+(\S+)",
    re.IGNORECASE,
)
_EMPTY_BRANCH = frozenset({"", "vazio", "—", "-", "null", "none"})


def branch_from_media_md(text: str) -> str | None:
    """Current card branch from Card Spec media.md. Does not read form 394."""
    blob = text or ""
    field = _BRANCH_FIELD_RE.search(blob)
    if field:
        value = field.group(1).strip().rstrip(".")
        if value.lower() in _EMPTY_BRANCH:
            return None
        return value
    generated = _BRANCH_GENERATOR_RE.search(blob)
    if generated:
        value = generated.group(1).strip().rstrip(".")
        if value.lower() not in _EMPTY_BRANCH:
            return value
    return None


def write_project_md(
    out: Path,
    slim: dict[str, Any],
    dumped_at: str,
    funnel: Any,
    *,
    branch: str | None = None,
    branch_from_timeline: bool = False,
) -> None:
    project = slim.get("project") or slim
    code = project.get("code") or ""
    docs_form_id = funnel.DOCS_FORM_ID
    lines = [
        f"# {code} — {project.get('name') or ''}",
        "",
        f"_Dumped at {dumped_at}_",
        "",
        "Agent source of truth for board identity: "
        f"[`{PROJECT_SLIM_FILENAME}`](./{PROJECT_SLIM_FILENAME}) "
        "(id, code, name, description, parent_id, children, current step, tags, docs form).",
        "",
        "## Meta",
        "",
        f"- id: `{project.get('id')}`",
        f"- code: `{code}`",
        f"- parent_id: `{project.get('parent_id')}`",
        f"- funnel: `{funnel.FUNNEL_ID}` {funnel.FUNNEL_NAME}",
        "",
    ]
    if branch_from_timeline:
        lines += ["## Branch", ""]
        if branch:
            lines.append(
                f"- `{branch}` (from [`media.md`](./media.md) timeline; do not fetch form 394)"
            )
        else:
            lines.append(
                "- _not in media.md timeline_ (do not fetch form 394; refresh Card Spec "
                "after the board writes Branch)"
            )
        lines.append("")
    lines += [
        "## Description",
        "",
        project.get("description") or "_(empty)_",
        "",
        "## Current funnel step",
        "",
    ]
    for step in project.get("funnel_steps") or []:
        catalog = step.get("catalog_name") or step.get("name")
        lines.append(
            f"- `{step.get('id')}` {step.get('name')} "
            f"(catalog: **{catalog}**)"
        )
    if not (project.get("funnel_steps") or []):
        lines.append("_none linked_")

    # Tags: Project N:N FunnelTag; each tag has project_funnel_id (one funnel).
    tags = project.get("tags") or []
    catalog_fid = funnel.FUNNEL_ID
    lines += ["", "## Tags", ""]
    lines.append(
        "_N:N project ↔ funnel tag. Branch `grupo` uses tags whose "
        f"`project_funnel_id` is this dump's funnel (`{catalog_fid}`)._"
    )
    lines.append("")
    if not tags:
        lines.append("_none_")
        lines.append("")
    else:
        catalog_tags: list[dict[str, Any]] = []
        other_tags: list[dict[str, Any]] = []
        for tag in tags:
            if not isinstance(tag, dict):
                continue
            try:
                pfid = int(tag.get("project_funnel_id"))
            except (TypeError, ValueError):
                other_tags.append(tag)
                continue
            if pfid == int(catalog_fid):
                catalog_tags.append(tag)
            else:
                other_tags.append(tag)
        if catalog_tags:
            lines.append(f"### This funnel (`{catalog_fid}` {funnel.FUNNEL_NAME})")
            lines.append("")
            for tag in catalog_tags:
                lines.append(
                    f"- **{tag.get('name')}** (`id` {tag.get('id')}, "
                    f"`project_funnel_id` {tag.get('project_funnel_id')})"
                )
            lines.append("")
        if other_tags:
            lines.append("### Other funnels")
            lines.append("")
            for tag in other_tags:
                lines.append(
                    f"- **{tag.get('name')}** (`id` {tag.get('id')}, "
                    f"`project_funnel_id` {tag.get('project_funnel_id')})"
                )
            lines.append("")
        if not catalog_tags and not other_tags:
            lines.append("_none_")
            lines.append("")

    lines += ["## Docs form (Finalize)", ""]
    blocks = project.get("all_forms_answers") or []
    if not blocks:
        if docs_form_id is None:
            lines.append(
                f"_No docs form on {funnel.FUNNEL_NAME} "
                "(Finalize does not require pre-qa-docs.json)._"
            )
        else:
            lines.append(
                f"_No form `{docs_form_id}` answers on card yet "
                "(agent writes `pre-qa-docs.json` before Finalize)._"
            )
        lines.append("")
    for block in blocks:
        form = block.get("form") or {}
        title = form.get("title") or "Documentação da api"
        lines.append(f"### {title} (`form_id` {block.get('form_id') or form.get('id')})")
        lines.append("")
        for ans in block.get("answers") or []:
            label = ans.get("label") or "?"
            val = ans.get("answer_markdown") or ans.get("answer")
            if val is None:
                val = "—"
            else:
                val = str(val)
            lines.append(f"- **{label}** (`{ans.get('id')}`): {val}")
        lines.append("")
    parent_id = project.get("parent_id")
    if parent_id:
        lines += [
            "## Parent",
            "",
            f"- parent_id: `{parent_id}`",
            "- Card Spec also dumps the parent folder when `--with-parent` (default).",
            "",
        ]
    children = project.get("children") or []
    if children:
        lines += [
            "## Children",
            "",
            "- Card Spec also dumps each direct child when `--with-children` (default).",
            "",
        ]
        for child in children:
            if not isinstance(child, dict):
                continue
            c_code = child.get("code") or "?"
            lines.append(
                f"- `{c_code}` — {child.get('name') or '_(no name)_'} "
                f"(id `{child.get('id')}`)"
            )
        lines.append("")
    (out / "project.md").write_text("\n".join(lines), encoding="utf-8")


def write_notebook(
    out: Path,
    token: str,
    notebook_payload: Any,
    req_id_start: int,
) -> int:
    nb_dir = out / "notebook"
    nb_dir.mkdir(parents=True, exist_ok=True)
    req_id = req_id_start

    if not notebook_payload or notebook_payload.get("notebook") is None:
        (nb_dir / "index.md").write_text(
            "# Caderno\n\n_No notebook on this project (`notebook: null`)._\n",
            encoding="utf-8",
        )
        return req_id

    notebook = notebook_payload.get("notebook") or notebook_payload
    pages_tree = notebook.get("pages") or notebook_payload.get("pages") or []
    flat: list[dict[str, Any]] = []
    walk_pages(pages_tree, flat)

    index = [
        "# Caderno — index",
        "",
        f"- notebook_id: `{notebook.get('id')}`",
        f"- default_page_id: `{notebook.get('default_page_id') or notebook_payload.get('default_page_id')}`",
        f"- pages: **{len(flat)}**",
        "",
    ]
    for p in flat:
        indent = "  " * int(p.get("depth") or 0)
        slug = slugify(str(p.get("name")), p.get("id"))
        index.append(f"{indent}- [{p.get('name')}](./{slug}.md) (`{p.get('id')}`)")
    index.append("")
    (nb_dir / "index.md").write_text("\n".join(index), encoding="utf-8")

    for p in flat:
        page_id = p.get("id")
        if page_id is None:
            continue
        req_id += 1
        data = mcp_call(token, "read-notebook-page-tool", {"page_id": int(page_id)}, req_id)
        blocks = data.get("blocks") or []
        revision = data.get("revision")
        slug = slugify(str(p.get("name")), page_id)
        body = [
            f"# {p.get('name')}",
            "",
            f"- page_id: `{page_id}`",
            f"- revision: `{revision}`",
            f"- parent_id: `{p.get('parent_id')}`",
            "",
            "## Content",
            "",
        ]
        if not blocks:
            body.append("_(empty page)_")
            body.append("")
        for b in blocks:
            md = strip_signed_urls(str(b.get("markdown") or ""))
            btype = b.get("type") or "block"
            body.append(f"<!-- type:{btype} ref:{b.get('ref')} -->")
            body.append(md)
            body.append("")
        (nb_dir / f"{slug}.md").write_text("\n".join(body), encoding="utf-8")
    return req_id


def write_media(out: Path, token: str, code: str, req_id_start: int) -> int:
    req_id = req_id_start
    items: list[Any] = []
    page = 1
    while True:
        req_id += 1
        data = mcp_call(
            token,
            "get-project-media-tool",
            {"project_identifier": code, "filter": "default", "page": page},
            req_id,
        )
        batch = data.get("data") or data.get("media") or data.get("items") or []
        if isinstance(data, dict) and "project" in data and not batch:
            # unexpected shape
            batch = data.get("content") or []
        if not isinstance(batch, list):
            batch = []
        if not batch:
            # some APIs nest under meta pagination
            if page == 1 and isinstance(data, dict):
                # keep raw dump for debugging
                (out / "media.raw.json").write_text(
                    json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
            break
        items.extend(batch)
        # stop if last page
        meta = data.get("meta") or data.get("pagination") or {}
        last = meta.get("last_page") or meta.get("lastPage")
        if last is not None and page >= int(last):
            break
        if len(batch) < 20:
            break
        page += 1
        if page > 50:
            break

    lines = [
        f"# Media — {code}",
        "",
        f"_filter=default · {len(items)} items_",
        "",
    ]
    for i, it in enumerate(items, 1):
        if not isinstance(it, dict):
            lines.append(f"## Item {i}")
            lines.append("")
            lines.append("```")
            lines.append(str(it)[:2000])
            lines.append("```")
            lines.append("")
            continue
        mid = it.get("id") or it.get("uuid") or i
        created = it.get("created_at") or it.get("createdAt") or ""
        author = ""
        user = it.get("user") or it.get("author") or {}
        if isinstance(user, dict):
            author = user.get("name") or ""
        text = it.get("text") or it.get("content") or it.get("message") or ""
        if isinstance(text, dict):
            text = json.dumps(text, ensure_ascii=False)
        text = strip_signed_urls(str(text))
        kind = it.get("type") or it.get("media_type") or ""
        file_url = it.get("file_url") or ""
        if file_url:
            file_url = strip_signed_urls(str(file_url))
        lines.append(f"## {mid}")
        lines.append("")
        lines.append(f"- at: `{created}`")
        lines.append(f"- by: {author or '—'}")
        lines.append(f"- type: `{kind}`")
        if file_url:
            lines.append(f"- file: `{file_url}`")
        lines.append("")
        if text:
            lines.append(text)
            lines.append("")
    (out / "media.md").write_text("\n".join(lines), encoding="utf-8")
    return req_id


PR_URL_PATTERN = re.compile(r"https://github\.com/([\w.-]+)/([\w.-]+)/pull/(\d+)")
GH_TIMEOUT_SECONDS = 120


def find_pr_refs(texts: list[str]) -> list[tuple[str, str, int]]:
    refs: dict[tuple[str, str, int], None] = {}
    for text in texts:
        for owner, repo, number in PR_URL_PATTERN.findall(text or ""):
            refs.setdefault((owner, repo, int(number)), None)
    return list(refs)


def run_gh(args: list[str]) -> str:
    try:
        proc = subprocess.run(
            ["gh", *args],
            capture_output=True,
            text=True,
            timeout=GH_TIMEOUT_SECONDS,
            check=False,
        )
    except FileNotFoundError as e:
        raise RuntimeError("gh não está instalado no host") from e
    except subprocess.TimeoutExpired as e:
        raise RuntimeError(f"gh {args[0]} passou de {GH_TIMEOUT_SECONDS}s") from e
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()[:500]
        raise RuntimeError(detail or f"gh saiu com código {proc.returncode}")
    return proc.stdout


def gh_api_rows(endpoint: str) -> list[dict[str, Any]]:
    stdout = run_gh(["api", endpoint, "--paginate", "--jq", ".[]"])
    return [json.loads(line) for line in stdout.splitlines() if line.startswith("{")]


def thread_root_id(comment: dict[str, Any], by_id: dict[int, dict[str, Any]]) -> int:
    current = comment
    while current.get("in_reply_to_id") in by_id:
        current = by_id[current["in_reply_to_id"]]
    return int(current["id"])


def comment_author(item: dict[str, Any]) -> str:
    return (item.get("user") or {}).get("login") or "?"


PR_STATUS_KINDS = ("reviews", "threads", "comments")

RESOLVED_THREADS_QUERY = """
query($owner: String!, $repo: String!, $number: Int!) {
  repository(owner: $owner, name: $repo) {
    pullRequest(number: $number) {
      reviewThreads(first: 100) {
        nodes {
          isResolved
          comments(first: 1) { nodes { databaseId } }
        }
      }
    }
  }
}
"""


def load_pr_status(out: Path) -> dict[str, Any]:
    path = out / "prs-status.json"
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def save_pr_status(out: Path, status: dict[str, Any]) -> None:
    kept = {
        pr: {kind: bucket[kind] for kind in PR_STATUS_KINDS if bucket.get(kind)}
        for pr, bucket in status.items()
        if isinstance(bucket, dict)
    }
    kept = {pr: bucket for pr, bucket in kept.items() if bucket}
    if not kept:
        return
    (out / "prs-status.json").write_text(
        json.dumps(kept, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def local_status_line(
    pr_status: dict[str, Any],
    kind: str,
    item_id: int,
    *,
    github_resolved: bool = False,
) -> str:
    entry = ((pr_status.get(kind) or {}).get(str(item_id)) or {})
    if not isinstance(entry, dict):
        entry = {}
    if github_resolved or entry.get("status") == "resolvido":
        note = str(entry.get("note") or "").strip()
        if github_resolved and not note:
            note = "resolvido no GitHub"
        return f"- local: `resolvido`" + (f" — {note}" if note else "")
    return "- local: `aberto`"


def mark_github_resolved(pr_status: dict[str, Any], thread_ids: set[int]) -> None:
    bucket = pr_status.setdefault("threads", {})
    for thread_id in thread_ids:
        entry = bucket.setdefault(str(thread_id), {})
        if not isinstance(entry, dict):
            entry = {}
            bucket[str(thread_id)] = entry
        if entry.get("status") != "resolvido":
            entry["status"] = "resolvido"
            entry.setdefault("note", "resolvido no GitHub")


def github_resolved_thread_roots(owner: str, repo: str, number: int) -> set[int]:
    try:
        raw = run_gh(
            [
                "api",
                "graphql",
                "-f",
                f"query={RESOLVED_THREADS_QUERY}",
                "-F",
                f"owner={owner}",
                "-F",
                f"repo={repo}",
                "-F",
                f"number={number}",
            ]
        )
        data = json.loads(raw)
    except (RuntimeError, json.JSONDecodeError):
        return set()
    pull = ((data.get("data") or {}).get("repository") or {}).get("pullRequest") or {}
    nodes = ((pull.get("reviewThreads") or {}).get("nodes") or [])
    roots: set[int] = set()
    for node in nodes:
        if not isinstance(node, dict) or not node.get("isResolved"):
            continue
        comments = ((node.get("comments") or {}).get("nodes") or [])
        if comments and comments[0].get("databaseId"):
            roots.add(int(comments[0]["databaseId"]))
    return roots


FAILED_CHECK_CONCLUSIONS = {
    "FAILURE",
    "TIMED_OUT",
    "CANCELLED",
    "ACTION_REQUIRED",
    "STARTUP_FAILURE",
}
FAILED_CHECK_STATES = {"FAILURE", "ERROR"}
ANSI_RE = re.compile(r"(?:\x1b|\^\[)\[[0-9;]*[A-Za-z]")
ACTIONS_JOB_RE = re.compile(r"/actions/runs/(\d+)(?:/job/(\d+))?")
SUMMARY_LINE_RE = re.compile(r"Tests:\s+\d+")
ERROR_LINE_RE = re.compile(
    r"(SQLSTATE|PDOException|##\[error\]|password authentication|\bError:)",
    re.IGNORECASE,
)
FAILURE_EXCERPT_LIMIT = 40


def check_is_failed(item: dict[str, Any]) -> bool:
    conclusion = str(item.get("conclusion") or "").upper()
    state = str(item.get("state") or "").upper()
    return conclusion in FAILED_CHECK_CONCLUSIONS or state in FAILED_CHECK_STATES


def log_message(line: str) -> str:
    parts = line.split("\t")
    text = parts[-1] if parts else line
    text = ANSI_RE.sub("", text).strip()
    return re.sub(r"^\d{4}-\d{2}-\d{2}T[\d:.]+Z\s*", "", text).strip()


def failure_excerpt(log: str, job_name: str | None = None, limit: int = FAILURE_EXCERPT_LIMIT) -> list[str]:
    """Short unique failure lines. Repeated Pest failures would otherwise fill prs.md."""
    summary: list[str] = []
    errors: list[str] = []
    failed: list[str] = []
    fallback: list[str] = []
    seen: set[str] = set()
    for raw in log.splitlines():
        if job_name:
            head = raw.split("\t", 1)[0].strip()
            if head and head != job_name and "\t" in raw:
                continue
        text = log_message(raw)
        if not text or text in seen:
            continue
        seen.add(text)
        if SUMMARY_LINE_RE.search(text):
            summary.append(text)
        elif "FAILED" in text:
            failed.append(text)
        elif ERROR_LINE_RE.search(text):
            errors.append(text)
        elif len(fallback) < 15:
            fallback.append(text)
    picked: list[str] = []
    if failed:
        picked.append(failed[0])
        if len(failed) > 1:
            picked.append(f"{len(failed)} linhas FAILED no log")
    picked.extend(errors)
    picked.extend(summary)
    if not picked:
        picked = fallback
    return picked[:limit]


def failed_step_names(jobs: list[Any], job_id: str | None) -> list[str]:
    names: list[str] = []
    for job in jobs:
        if not isinstance(job, dict):
            continue
        if job_id and str(job.get("databaseId") or "") != str(job_id):
            continue
        for step in job.get("steps") or []:
            if not isinstance(step, dict):
                continue
            if str(step.get("conclusion") or "").lower() == "failure":
                names.append(str(step.get("name") or "?"))
    return names


def check_failure_reason(owner: str, repo: str, item: dict[str, Any]) -> list[str]:
    if item.get("state") and not item.get("conclusion"):
        desc = str(item.get("description") or "").strip()
        return [desc] if desc else ["_motivo indisponível: status sem descrição_"]
    details = str(item.get("detailsUrl") or item.get("targetUrl") or "")
    match = ACTIONS_JOB_RE.search(details)
    if not match:
        desc = str(item.get("description") or "").strip()
        return [desc] if desc else ["_motivo indisponível: check sem log de Actions_"]
    run_id, job_id = match.group(1), match.group(2)
    lines: list[str] = []
    try:
        jobs_payload = json.loads(
            run_gh(["run", "view", run_id, "--repo", f"{owner}/{repo}", "--json", "jobs"])
        )
        steps = failed_step_names(jobs_payload.get("jobs") or [], job_id)
        if steps:
            lines.append("step: " + ", ".join(steps))
    except (RuntimeError, json.JSONDecodeError) as e:
        lines.append(f"_motivo indisponível: {e}_")
    try:
        log = run_gh(["run", "view", run_id, "--repo", f"{owner}/{repo}", "--log-failed"])
        job_name = str(item.get("name") or "") or None
        lines.extend(failure_excerpt(log, job_name))
    except RuntimeError as e:
        lines.append(f"_motivo indisponível: {e}_")
    return lines or ["_motivo indisponível: log vazio_"]


def pr_check_lines(
    checks: list[dict[str, Any]],
    reason_for: Any = None,
) -> list[str]:
    """GitHub Actions results for Card Spec.

    Problema: prs.md gravava só mergeStateStatus. UNSTABLE não dizia qual
    check falhou nem por quê, e a correção não via o CI de tests.
    """
    lines = ["### Checks", ""]
    if not checks:
        return lines + ["_nenhum check_", ""]
    for item in checks:
        if not isinstance(item, dict):
            continue
        name = item.get("name") or item.get("context") or "?"
        workflow = item.get("workflowName") or "—"
        status = item.get("status") or item.get("state") or "—"
        conclusion = item.get("conclusion") or item.get("state") or "—"
        url = item.get("detailsUrl") or item.get("targetUrl") or ""
        lines.append(
            f"- **{name}** · workflow `{workflow}` · status `{status}` · conclusion `{conclusion}`"
        )
        if url:
            lines.append(f"  - url: {url}")
        if check_is_failed(item) and reason_for is not None:
            reasons = reason_for(item) or []
            if reasons:
                lines.append("  - motivo:")
                for reason in reasons:
                    lines.append(f"    - {reason}")
        lines.append("")
    return lines


def fetch_pr_checks(url: str) -> list[dict[str, Any]]:
    meta = json.loads(run_gh(["pr", "view", url, "--json", "statusCheckRollup"]))
    checks = meta.get("statusCheckRollup") or []
    return [item for item in checks if isinstance(item, dict)]


def pr_checks_section(owner: str, repo: str, url: str) -> list[str]:
    try:
        checks = fetch_pr_checks(url)
    except (RuntimeError, json.JSONDecodeError) as e:
        return ["### Checks", "", f"_erro ao buscar os checks: {e}_", ""]

    def reason_for(item: dict[str, Any]) -> list[str]:
        try:
            return check_failure_reason(owner, repo, item)
        except Exception as e:  # dump must keep the rest of the PR section
            return [f"_motivo indisponível: {e}_"]

    return pr_check_lines(checks, reason_for)


def pr_merge_status_lines(meta: dict[str, Any]) -> list[str]:
    """GitHub mergeability for Card Spec — conflicts without relying on chat comments.

    Problema: correction plans ignored CONFLICTING PRs when only media chat
    mentioned 'arrumar conflito'; dump had no mergeable field.
    """
    mergeable = meta.get("mergeable")
    merge_state = meta.get("mergeStateStatus")
    mergeable_s = str(mergeable) if mergeable is not None else "UNKNOWN"
    merge_state_s = str(merge_state) if merge_state is not None else "—"
    lines = [
        f"- mergeable: `{mergeable_s}`",
        f"- mergeStateStatus: `{merge_state_s}`",
    ]
    if mergeable_s.upper() == "CONFLICTING" or merge_state_s.upper() == "DIRTY":
        lines.append(
            "- **merge conflict: yes** — OPEN PR cannot merge into base until "
            "conflicts are resolved (mandatory correction finding; correction.md §2)."
        )
    return lines


def pr_section_lines(owner: str, repo: str, number: int, pr_status: dict[str, Any]) -> list[str]:
    url = f"https://github.com/{owner}/{repo}/pull/{number}"
    lines = [f"## {owner}/{repo}#{number}", ""]
    try:
        meta = json.loads(
            run_gh(
                [
                    "pr",
                    "view",
                    url,
                    "--json",
                    "number,title,state,reviewDecision,headRefName,url,mergeable,mergeStateStatus",
                ]
            )
        )
        reviews = gh_api_rows(f"repos/{owner}/{repo}/pulls/{number}/reviews")
        comments = gh_api_rows(f"repos/{owner}/{repo}/pulls/{number}/comments")
        issue_comments = gh_api_rows(f"repos/{owner}/{repo}/issues/{number}/comments")
    except (RuntimeError, json.JSONDecodeError) as e:
        return lines + [f"_erro ao buscar o PR: {e}_", ""]

    resolved_threads = github_resolved_thread_roots(owner, repo, number)
    mark_github_resolved(pr_status, resolved_threads)

    lines += [
        f"- title: {meta.get('title') or '—'}",
        f"- state: `{meta.get('state')}`",
        f"- reviewDecision: `{meta.get('reviewDecision') or '—'}`",
        f"- branch: `{meta.get('headRefName')}`",
        f"- url: {meta.get('url') or url}",
        *pr_merge_status_lines(meta),
        "",
        *pr_checks_section(owner, repo, meta.get("url") or url),
        "### Reviews",
        "",
    ]
    if not reviews:
        lines += ["_nenhuma review_", ""]
    for review in sorted(reviews, key=lambda r: r.get("submitted_at") or ""):
        review_id = int(review.get("id") or 0)
        lines += [
            f"- **{comment_author(review)}** · `{review.get('state')}` · {review.get('submitted_at') or '—'} · review `{review_id}`",
            local_status_line(pr_status, "reviews", review_id),
            "",
        ]
        body = (review.get("body") or "").strip()
        if body:
            lines += [body, ""]

    by_id = {int(c["id"]): c for c in comments}
    threads: dict[int, list[dict[str, Any]]] = {}
    for comment in comments:
        threads.setdefault(thread_root_id(comment, by_id), []).append(comment)
    lines += ["### Threads inline", ""]
    if not threads:
        lines += ["_nenhuma_", ""]
    for root_id, items in sorted(threads.items()):
        root = by_id[root_id]
        location = f"{root.get('path')}:{root.get('line') or root.get('original_line') or '?'}"
        outdated = " · outdated" if root.get("line") is None else ""
        lines += [
            f"#### thread `{root_id}` · `{location}`{outdated}",
            "",
            local_status_line(pr_status, "threads", root_id, github_resolved=root_id in resolved_threads),
            "",
        ]
        for item in sorted(items, key=lambda c: c.get("created_at") or ""):
            lines += [
                f"**{comment_author(item)}** · {item.get('created_at') or '—'}",
                "",
                (item.get("body") or "").strip(),
                "",
            ]

    lines += ["### Comentários gerais", ""]
    if not issue_comments:
        lines += ["_nenhum_", ""]
    for item in sorted(issue_comments, key=lambda c: c.get("created_at") or ""):
        comment_id = int(item.get("id") or 0)
        lines += [
            f"**{comment_author(item)}** · {item.get('created_at') or '—'} · comment `{comment_id}`",
            "",
            local_status_line(pr_status, "comments", comment_id),
            "",
            (item.get("body") or "").strip(),
            "",
        ]
    return lines


def write_prs(out: Path, card_texts: list[str], dumped_at: str) -> list[str]:
    refs = find_pr_refs(card_texts)
    status = load_pr_status(out)
    lines = [
        "# PRs do card",
        "",
        f"_Dumped at {dumped_at} · {len(refs)} PR(s) linkado(s) no card (mídia, Caderno, forms)._",
        "",
        "Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.",
        "O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.",
        "Thread já resolvida no GitHub entra como resolvido também.",
        "Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); "
        "`CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).",
        "Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.",
        "",
        'Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.',
        "",
    ]
    if not refs:
        lines += ["_Nenhum link de PR do GitHub encontrado no card._", ""]
    for owner, repo, number in refs:
        key = f"{owner}/{repo}#{number}"
        pr_status = status.setdefault(key, {})
        if not isinstance(pr_status, dict):
            pr_status = {}
            status[key] = pr_status
        lines += pr_section_lines(owner, repo, number, pr_status)
    (out / "prs.md").write_text("\n".join(lines), encoding="utf-8")
    save_pr_status(out, status)
    return [f"{owner}/{repo}#{number}" for owner, repo, number in refs]


def write_index(
    out: Path,
    code: str,
    dumped_at: str,
    *,
    parent_code: str | None,
    child_codes: list[str] | None = None,
    cited_codes: list[str] | None = None,
) -> None:
    lines = [
        f"# Card dump — {code}",
        "",
        f"_Generated {dumped_at} by `workvm-olie-card-dump` / manager **Card Spec**._",
        "",
        "Agent: read these files instead of calling get-project / notebook / media MCP.",
        "",
        f"- [{PROJECT_SLIM_FILENAME}](./{PROJECT_SLIM_FILENAME}) — **slim** board identity "
        "(id, code, name, description, parent_id, children, current step, tags N:N funnel, docs form)",
        "- [project.md](./project.md) — human view of the slim payload",
        "- [notebook/index.md](./notebook/index.md) — Caderno tree + pages",
        "- [media.md](./media.md) — timeline (`filter=default`); Olie **Branch** is the latest `Campo Branch` / `[Gerador de branch]` event",
        "- [cited.md](./cited.md) — stage summary of cards cited in this Caderno/description (one hop)",
        "- [prs.md](./prs.md) — PRs linkados: reviews, threads, comentários, "
        "`mergeable`/`mergeStateStatus` e checks das Actions (via `gh`), com `- local:`",
        "- `prs-status.json` — `resolvido` gravado pela correção; o dump reaplica e não apaga",
        "- `pre-qa-docs.json` — written by **implementation** before manager Finalize "
        "(answers for form 762)",
        "",
    ]
    if parent_code:
        lines.append(f"- Parent dump: [`../{parent_code}/`](../{parent_code}/)")
    for child_code in child_codes or []:
        lines.append(f"- Child dump: [`../{child_code}/`](../{child_code}/)")
    for cited_code in cited_codes or []:
        lines.append(f"- Cited stage: [`../{cited_code}/`](../{cited_code}/)")
    if parent_code or child_codes or cited_codes:
        lines.append("")
    (out / "README.md").write_text("\n".join(lines), encoding="utf-8")


def dump_card(
    code_or_id: str,
    cards_root: Path,
    *,
    host_project: str = "olie",
    with_parent: bool = True,
    with_children: bool = True,
    with_cited: bool = True,
    _seen: set[str] | None = None,
) -> Path:
    funnel = dev_funnel.load(host_project)
    token = load_token()
    dumped_at = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    seen = _seen if _seen is not None else set()

    print(f"dump {code_or_id} ({host_project}) → {cards_root}/…", file=sys.stderr)
    details = mcp_call(
        token, "get-project-details-tool", {"project_identifier": code_or_id}, 1
    )
    project = details.get("project") or details
    code = str(project.get("code") or code_or_id).strip().upper()
    project_id = str(project.get("id") or "")
    if code in seen or (project_id and project_id in seen):
        print(f"skip already dumped {code}", file=sys.stderr)
        return cards_root / code
    seen.add(code)
    if project_id:
        seen.add(project_id)

    out = cards_root / code
    out.mkdir(parents=True, exist_ok=True)

    slim = write_project_slim(out, project, funnel)
    olie_branch = host_project == "olie"
    write_project_md(
        out,
        slim,
        dumped_at,
        funnel,
        branch_from_timeline=olie_branch,
    )

    model_id = project.get("id") or code
    notebook = mcp_call(
        token,
        "get-notebook-tool",
        {"model_type": "project", "model_id": str(model_id)},
        2,
    )
    req_id = write_notebook(out, token, notebook, 2)
    req_id = write_media(out, token, code, req_id)
    if olie_branch:
        media_text = (out / "media.md").read_text(encoding="utf-8")
        write_project_md(
            out,
            slim,
            dumped_at,
            funnel,
            branch=branch_from_media_md(media_text),
            branch_from_timeline=True,
        )

    card_texts = [json.dumps(slim, ensure_ascii=False), (out / "media.md").read_text(encoding="utf-8")]
    card_texts += [p.read_text(encoding="utf-8") for p in sorted((out / "notebook").glob("*.md"))]
    pr_refs = write_prs(out, card_texts, dumped_at)
    print(f"prs: {len(pr_refs)} linkado(s) {pr_refs}", file=sys.stderr)

    # Related dumps are one hop only (no grandparent / grandchildren fan-out).
    related_kwargs = {
        "host_project": host_project,
        "with_parent": False,
        "with_children": False,
        "with_cited": False,
        "_seen": seen,
    }

    parent_code: str | None = None
    parent_id = project.get("parent_id")
    if with_parent and parent_id:
        parent_details = mcp_call(
            token,
            "get-project-details-tool",
            {"project_identifier": str(parent_id)},
            req_id + 1,
        )
        parent_proj = parent_details.get("project") or parent_details
        parent_code = str(parent_proj.get("code") or "").strip().upper() or None
        if parent_code:
            dump_card(parent_code, cards_root, **related_kwargs)

    child_codes: list[str] = []
    if with_children:
        for child in slim_children(project):
            target = child.get("code") or child.get("id")
            if not target:
                continue
            dump_card(str(target), cards_root, **related_kwargs)
            listed = str(child.get("code") or "").strip().upper()
            if listed and listed not in child_codes:
                child_codes.append(listed)

    cited_rows: list[dict[str, Any]] = []
    cited_codes: list[str] = []
    if with_cited:
        cite_texts = [str((slim.get("project") or {}).get("description") or "")]
        nb_dir = out / "notebook"
        if nb_dir.is_dir():
            for path in sorted(nb_dir.glob("*.md")):
                try:
                    cite_texts.append(path.read_text(encoding="utf-8"))
                except OSError:
                    continue
        cite_req = req_id
        for target in cited_card_targets(cite_texts, self_code=code):
            if target.upper() in seen or target.lower() in seen:
                # Already fully dumped this run (self / parent / child): still list stage.
                cited_dir = cited_folder(cards_root, str(target))
                slim_path = cited_dir / PROJECT_SLIM_FILENAME
                if slim_path.is_file():
                    try:
                        cited_slim = json.loads(slim_path.read_text(encoding="utf-8"))
                    except (OSError, json.JSONDecodeError):
                        cited_slim = {}
                    cited_proj = (
                        cited_slim.get("project")
                        if isinstance(cited_slim, dict)
                        else None
                    )
                    if isinstance(cited_proj, dict):
                        row = cited_stage_row(cited_proj, dumped_at, funnel)
                        cited_rows.append(row)
                        if row.get("code"):
                            cited_codes.append(str(row["code"]))
                continue
            try:
                cite_req += 1
                cited_details = mcp_call(
                    token,
                    "get-project-details-tool",
                    {"project_identifier": target},
                    cite_req,
                )
                cited_proj = cited_details.get("project") or cited_details
                if not isinstance(cited_proj, dict):
                    raise RuntimeError("cited card payload missing")
                row = refresh_cited_card_folder(
                    cards_root, cited_proj, dumped_at, funnel
                )
                cited_rows.append(row)
                listed = str(row.get("code") or "").strip().upper()
                if listed:
                    cited_codes.append(listed)
                    seen.add(listed)
                cid = str(row.get("id") or "").strip().lower()
                if cid:
                    seen.add(cid)
            except (Exception, SystemExit) as exc:
                cited_rows.append(
                    {
                        "code": str(target).upper(),
                        "id": target if "-" in str(target) and len(str(target)) > 20 else None,
                        "name": "",
                        "stage": "",
                        "error": str(exc),
                        "dumped_at": dumped_at,
                    }
                )
        write_cited_index(out, cited_rows, dumped_at, code)

    write_index(
        out,
        code,
        dumped_at,
        parent_code=parent_code,
        child_codes=child_codes,
        cited_codes=cited_codes,
    )

    (out / "manifest.json").write_text(
        json.dumps(
            {
                "code": code,
                "project_id": project.get("id"),
                "parent_id": parent_id,
                "parent_code": parent_code,
                "child_codes": child_codes,
                "cited_codes": cited_codes,
                "dumped_at": dumped_at,
                "paths": [
                    "README.md",
                    PROJECT_SLIM_FILENAME,
                    "project.md",
                    "notebook/",
                    "media.md",
                    "prs.md",
                    "cited.md",
                    "cited.json",
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"ok {out}/README.md", file=sys.stderr)
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--code", required=True, help="Card code or UUID, e.g. DOP-1136")
    p.add_argument(
        "--project",
        default="olie",
        choices=("olie", "locav", "televisao"),
        help="Host-card project → funnel catalog (default: olie)",
    )
    p.add_argument(
        "--cards-root",
        default=str(Path.home() / "git" / "olie" / "cards"),
        help="Directory that holds per-card folders",
    )
    p.add_argument(
        "--with-parent",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Also dump parent_id with the same script (default: true)",
    )
    p.add_argument(
        "--with-children",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Also dump get-project children[] (direct kids only; default: true)",
    )
    p.add_argument(
        "--with-cited",
        action=argparse.BooleanOptionalAction,
        default=True,
        help="Refresh stage of cards cited in this Caderno/description (default: true)",
    )
    args = p.parse_args(argv)
    dump_card(
        args.code,
        Path(args.cards_root),
        host_project=str(args.project),
        with_parent=bool(args.with_parent),
        with_children=bool(args.with_children),
        with_cited=bool(args.with_cited),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
