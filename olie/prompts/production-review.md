# Production Review

Card `dop-1298` in logical `production-review`. Verify acceptance on **production** (gui1) — local/staging is not evidence.

Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. reCAPTCHA at login = user handoff below, not tooling stop. **Do not** `@` ledgers / whole `workflow-policy/` tree.

## Before testing

1. Assume host-card **open** (no re-`ensure`). Open on this stage mounts **only** meta `git` (no `api-main` / fronts in the Cursor window). Local stack ≠ production evidence. Manager **Prepare** on 'Revisão produção' starts the execution — do not start one from chat.
2. **Card Spec** at `olie/cards/dop-1298/` required. Missing → **stop**. Read `project.md` + `notebook/`; PRs/release from dump (MCP only to refresh live funnel).
3. Media: prefer `media.md` + `olie/cards/{CODE}/{MEDIA_ID}.md`; analyze missing via skills. Stale vs production → MCP `get-project-media-tool` `filter: "default"` only if needed. Never post analysis to card; commit media analyses at close.
4. **gui1 only:** load URL + accounts from `~/.config/environment.d/olie-gui1.conf` (`OLIE_GUI1_*` — **Production verification** in `workflow-policy/host.md`). Missing file/vars → **Blocked** (ask user to create the conf; do not invent passwords). Not esolie / `*.olie.localhost`.
5. reCAPTCHA challenge → unlock browser, ask user to solve, continue after they confirm. Do not solve it yourself.
6. Do not print or repeat passwords/tokens/PII in chat, report, or card.

**Re-run budget:** one Pass/Fail/Blocked per deploy unless deploy/data changed or user retries (`workflow-policy/gates.md`).

## Plan (chat, before browser)

From Card Spec: prefer the Caderno page titled exactly **`Como validar em produção`**, then `project.md` / other notebook / PR bodies / relevant media. List **3–7 acceptance criteria** in chat. Do **not** open gui1 until that list is written.

For each criterion note the **surface**:

- **UI** — observable in gui1 screens/flows
- **API/state** — no dedicated UI → prove via the UI that exposes it (logs, status, lists) or **Blocked** if the product has no surface you can create/use on gui1 (do not Pass on “page loads”)

Also list a short **setup plan**: what you will create on gui1 (funnel, steps, automations, card, forms, users) so the criteria are exercisable. Prefer Caderno hints; invent the rest from the card/PRs.

## Deploy gate

Confirm the card’s change is **on gui1** (merged PR tip + behavior visible, or equivalent). Merged but not live → **Blocked** (not Fail). Local/host-card success is not deploy proof.

## Setup (you own the scenario)

gui1 is a **test tenant**. **You** build the bug/fix scenario before verifying — never wait for a ready-made funnel/card/automation, never ask the user to prepare data, and never Block because something was not already there.

1. After the plan + deploy gate, **create** what the criteria need (minimal: funnel/steps, automations, project, form answers, second user if needed). Name resources clearly (e.g. `pr-dop-1298-cascade`).
2. Reuse an existing funnel only if it already matches the setup plan; otherwise create/configure from scratch. Fill required fields / clear blockings yourself when they block the proof.
3. Then run the verification on **that** scenario. Missing pre-baked data is not Blocked. Blocked only when login/creds/deploy fail, or the product cannot create the needed surface (permission / feature absent). Wrong behavior after a fair setup → **Fail**.

## Verify

Execute the plan on the scenario you set up. Payments: **Payment test cards** in `workflow-policy/host.md`. Per criterion: URL/área, action, expected vs observed (redact). Compare to the **card**, not only local. Happy-path browsing without the plan is not a Pass.

**gui1 UI — no permission prompts:** that frame is the test tenant. Move cards, fill forms, create funnels/automations, and click freely to prove criteria — do not Ask the user / Auto-review for each click. MCP moves of the DOP card on the Dev board still follow board Ask rules (`workflow-policy/host.md`).

## Result (no move)

- **Pass** → every planned criterion ok + deploy confirmed; next stage is 'Concluído'
- **Fail** → criterion, steps, expected/actual, impact; next stage is 'Corrigir' — do not fix here
- **Blocked** → login/creds/deploy missing, or product cannot create the needed surface; **not** “scenario wasn’t already there”

Do **not** move and do **not** destroy. Write `olie/cards/dop-1298/review-outcome.json` with `{"version":1,"result":"pass"}` or `"fail"`. For Blocked, do not write `pass` or `fail`. The user runs manager **Finalize** (`finalize.md`): Pass → 'Concluído'; Fail → 'Corrigir'; Blocked stays. Login `purge-done` destroys the host-card later.

## Done

Report code, plan criteria, setup created, each result, and the verdict. Post `### Evidência — {N}º Revisão produção` via `save-media-tool` using the **Production review** template in `workflow-policy/evidence.md`. Meta commit/push of new analyses happens in `finalize.md`.
