# Production Review

Card `{{ code }}` in logical `production-review`. Verify acceptance on **production** (gui1) — local/staging is not evidence.

Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. reCAPTCHA at login = user handoff below, not tooling stop. **Do not** `@` ledgers / whole `workflow-policy/` tree.

## Before testing

1. Ensure: `~/git/bin/workvm-host-card ensure --project olie --code '{{ code }}'` (`workflow-policy/host.md`). Local stack ≠ production evidence.
2. **Card Spec** at `~/git/olie/cards/{{ code }}/` required. Missing → **stop**. Read `project.md` + `notebook/`; PRs/release from dump (MCP only to refresh live funnel).
3. Media: prefer `media.md` + `olie/cards/{CODE}/{MEDIA_ID}.md`; analyze missing via skills. Stale vs production → MCP `get-project-media-tool` `filter: "default"` only if needed. Never post analysis to card; commit media analyses at close (before destroy).
4. **gui1 only:** https://gui1.olie.ai/auth/login — `fgoncalves@olie.ai` / `@olie123`. Second session when needed: `ofzvnvxbeabwykltiw@vtmpj.com` / `ofzvnvxbeabwykltiw@vtmpj.com2` (reactivate if deactivated). Not esolie / `*.olie.localhost`.
5. reCAPTCHA challenge → unlock browser, ask user to solve, continue after they confirm. Do not solve it yourself.
6. Do not repeat passwords/tokens/PII in the report.

**Re-run budget:** one Pass/Fail/Blocked per deploy unless deploy/data changed or user retries (`workflow-policy/gates.md`).

## Verify

Primary + relevant edge paths on gui1. Payments: **Payment test cards** in `workflow-policy/host.md`. Record URL/area, action, expected vs observed (redact). Compare to the **card**, not only local.

## Result (no move yet)

- **Pass** → propose `done` ('concluído')  
- **Fail** → criterion, steps, expected/actual, impact; propose Corrigir — do not fix here  
- **Blocked** → missing access/data/deploy; no pass claim  

Ask one yes/no before moving (`Move … to 'concluído'|'corrigir'?`). Move only on yes — catalog ids in `workflow-policy/board.md` / funnel map. Verify stage.

**After move to `done`:** `workvm-host-card destroy` + `docker compose -f ~/git/olie/docker-compose.yml down`. No destroy on Fail/Blocked/no.

## Done

Report code, area tested, each criterion, yes/no + whether move/destroy ran. Post `### Evidência — {N}º Revisão produção` via `save-media-tool` (`workflow-policy/evidence.md`). Meta commit/push new `olie/cards/{CODE}/` analyses before destroy.
