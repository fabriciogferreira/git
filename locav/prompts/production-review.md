# Production Review

Card `{{ code }}` in logical `production-review`. Verify acceptance on **production** — local/staging is not evidence.

Tooling fail → stop + chat commands (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers / whole `workflow-policy/` tree.

## Before testing

1. Assume host-card **open** (no re-`ensure`).
2. **Card Spec** at `~/git/locav/cards/{{ code }}/` required. Missing → **stop**. Read `project.md` + `notebook/`.
3. Media: `media.md` + analyses under `locav/cards/{CODE}/`; analyze missing via skills. Never post analysis to card; commit at close.
4. Identify production URL, permitted account/data, success/error paths. Stop if prerequisite missing. No customer credentials. No passwords/PII in the report.

**Re-run budget:** one Pass/Fail/Blocked per deploy unless deploy/data changed (`workflow-policy/gates.md`).

## Verify

Primary + relevant edges on production. Record URL/area, action, expected vs observed (redact). Compare to the **card**.

## Result (no move yet)

Pass → propose Concluído. Fail → propose Corrigir (do not fix here). Blocked → missing access/data/deploy.

Write `locav/cards/{{ code }}/review-outcome.json` with `{"version":1,"result":"pass"}` or `"fail"`. For Blocked, do not write `pass` or `fail`. Do not move. The user runs manager **Finalize**. After a pass artifact: destroy + main compose down (`workflow-policy/host.md`). Evidence table (`workflow-policy/evidence.md`). Meta commit media analyses before destroy.
