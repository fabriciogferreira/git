# Colleague Card Review — coordinator

Review card `{{ code }}` in 'QA/CR'. Product review = `colleague-review-core.md`. Do **not** MCP-rebuild Card Spec. Agent still runs personal coverage/mutation when Televisão has no manager measure yet — use slim `mutation-testing.md` / `coverage-testing.md`; never `@` ledger tables.

Outcome: **Colleague review outcome** in `workflow-policy/gates.md`. Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers or the whole `workflow-policy/` tree.

## 0. Preconditions

| Need | Source |
| --- | --- |
| Host-card | Already **open** (no re-`ensure`) |
| Card Spec | `~/git/televisao/cards/{{ code }}/` — missing → **stop** |

## 1. Bootstrap

Read dump (`project.md`, `media.md`, `notebook/`). Confirm 'QA/CR'. Classify bounce from `media.md` if logs allow. Prefer Open checkout; no destroy at end.

## 2. Product review

Run `colleague-review-core.md`. Optional gap when `televisao-api` touched. Then personal coverage/mutation when backend applies (see gates).

## 3–4. Outcome

**Corrigir** / **reviewer-fix** / **Pass** per `workflow-policy/gates.md`. Write `televisao/cards/{{ code }}/review-outcome.json` with `{"version":1,"result":"pass"|"fail"|"reviewer-fix"}`. Do not move. The user runs manager **Finalize**. Evidence on Pass/Corrigir (`workflow-policy/evidence.md`). Scoreboard required (card · bounce · gates · PRs · funnel).
