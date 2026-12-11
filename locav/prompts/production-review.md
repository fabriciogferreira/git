# Production Review

Card `{{ code }}` in logical `production-review`. Verify acceptance on **production** — local/staging is not evidence.

Tooling fail → stop + chat commands (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers / whole `workflow-policy/` tree.

## Before testing

1. Assume host-card **open** (no re-`ensure`). Manager **Prepare** on 'Revisão em Produção' starts the execution — do not start one from chat.
2. **Card Spec** at `locav/cards/{{ code }}/` required. Missing → **stop**. Read `project.md` + `notebook/`.
3. Media: `media.md` + analyses under `locav/cards/{CODE}/`; analyze missing via skills. Never post analysis to card; commit at close.
4. Identify production URL, permitted account/data, success/error paths. Stop if prerequisite missing. No customer credentials. No passwords/PII in the report.

**Re-run budget:** one Pass/Fail/Blocked per deploy unless deploy/data changed (`workflow-policy/gates.md`).

## Plan (chat, before production)

From Card Spec: prefer the Caderno page titled exactly **`Como validar em produção`**, then `project.md` / other notebook / PR bodies / relevant media. List **3–7 acceptance criteria** in chat. Do **not** hit production until that list is written.

For each criterion note the **surface**:

- **UI** — observable in production screens/flows
- **API/state** — no dedicated UI → prove via the UI that exposes it, or **Blocked** if nothing in production can show the behavior (do not Pass on “page loads”)

## Deploy gate

Confirm the card’s change is **live on production** (merged PR tip + behavior visible, or equivalent). Merged but not live → **Blocked** (not Fail). Local/host-card success is not deploy proof.

## Verify

Execute the plan on production. Record URL/area, action, expected vs observed (redact). Compare to the **card**. Happy-path browsing without the plan is not a Pass.

## Result (no move yet)

Pass → every planned criterion ok + deploy confirmed; propose Concluído. Fail → propose Corrigir (do not fix here). Blocked → missing access/data/deploy/observable surface.

Write `locav/cards/{{ code }}/review-outcome.json` with `{"version":1,"result":"pass"}` or `"fail"`. For Blocked, do not write `pass` or `fail`. Do not move. The user runs manager **Finalize**. After a pass artifact, leave the host-card in place; login `purge-done` destroys it later. Evidence table — **Production review** template in `workflow-policy/evidence.md`. Meta commit media analyses at close.
