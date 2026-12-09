# Colleague Card Review — coordinator

Review card `{{ code }}` in 'QA/CR'. Product review = `colleague-review-core.md`. You do **not** measure Coverage/Mutation/Tests and do **not** MCP-rebuild Card Spec. Manager owns measure; this paste **orchestrates** (ask the user to run menus / `next coverage` …) and may fix only `tests_only` / `simple_fix`.

Outcome: **Colleague review outcome** in `workflow-policy/gates.md`. Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers or the whole `workflow-policy/` tree.

## 0. Preconditions (user / manager)

| Need | Source |
| --- | --- |
| Host-card | Manager **Open**, then **Prepare** (starts the execution on 'QA/CR') |
| Card Spec | `olie/cards/{{ code }}/` (raiz do meta-repo) — missing → **stop** |
| Gap / Coverage / Mutation (if backend) / Tests | Manager artifacts under `~/.local/share/project-card-manager/…` |

Do **not** sandbox-measure or MCP-rebuild the dump. Missing backend artifacts → scoreboard **pending (user)**; Pass is eligible for Finalize → 'Validação' only when `pass`/`empty`/`skipped` (or user skips). Do not move here.

## 1. Bootstrap

1. Read dump: `project.md`, `media.md`, `notebook/`.
2. Confirm 'QA/CR' (dump; MCP details only if user asked to refresh board).
3. Classify bounce from `media.md` logs (`workflow-policy/gates.md`). Record `bounce=yes/no`.
4. Backend touch from dump/PRs — empty three-dot alone ≠ no backend.
5. Prefer Open checkout; no destroy at end. Record `started_at` UTC.

## 2. Product review → Gap → classify

**Forbidden:** measuring Coverage/Mutation/Tests yourself.

1. **Core** — run `colleague-review-core.md` for `{{ code }}` (pass bounce + dump path). Collect Pass/Fail + `findings[]` with class.
2. **Gap** — when backend: read manager seed; produce **Tests to add** / **No tests to add** (`test-gap-analysis.md` exits). Gap items that prove a product bug are `product_change` companions, not a reason to skip Corrigir.
3. **Classify** — merge core findings + Gap into one list. Rubric (`colleague-review-core.md` §6 / `gates.md`): doubt → `product_change`. Core Fail or any `product_change` → **Corrigir branch**. Else if only `tests_only` / `simple_fix` (or none) → **Reviewer branch**.

**Refuse Pass** triad still applies (`gates.md`); missing triad → treat as Core Fail / Corrigir branch.

## 3a. Corrigir branch (author) — `product_change` or Core Fail

Revisor **does not** fix product code, even if the patch looks small.

1. Post product findings on the card (pt-BR; no class labels, no ledger/prompt jargon). Best-effort MCP only — if Auto-review blocks or the user skips, **do not** re-ask approval; keep findings + **Testes esperados** in the scoreboard/chat. Handoff is still complete when the files below exist.
2. **Mandatory test packet** (same media or follow-up / chat if MCP skipped):
   - Card block **Testes esperados**: each item = scenario + expected pass/fail (e.g. “criar funil com etapa inválida não incrementa a cota”; “`answer_pool` com `arguments: []` → 422 na escrita”).
   - Scoreboard/chat (more technical OK): Gap titles/descriptions; Coverage — files/scenarios to remeasure after the fix (or “remeasure tip after patch on X”); Mutation — which behaviors/asserts the new tests must kill (high level). Do **not** invent coverage/mutation % without a fresh artifact. If current `latest.json` is already `needs_work`, cite those gaps; else say “após o fix, re-rodar Coverage/Mutation no tip novo”.
3. Evidence — write `olie/cards/{{ code }}/finalize-evidence.md` (`workflow-policy/evidence.md`). **Do not** `save-media` for Evidência; the **Finalize script** posts it.
4. Write `olie/cards/{{ code }}/review-outcome.json` with `"result": "fail"`.
5. Scoreboard (§5). End with **`Pode rodar o script Finalize`** and **stop**. The script posts Evidência and moves to 'Corrigir'. Do **not** ask the user to run Finalize, Coverage, Mutation, Tests, or Typecheck on this Fail path. No reviewer coverage/mutation loops.

## 3b. Reviewer branch — only `tests_only` / `simple_fix` (Core Pass)

1. Short plan in chat (what you will add/fix). Then implement:
   - `tests_only` → tests for Gap **Tests to add** (command `add`);
   - `simple_fix` → tiny non-contract patch.
2. Keep changes in the working tree until ready. Prefer leaving them uncommitted for manager **Finalize** (it commits via `finalize-commits.json`, then Format as a separate commit, then push). If you must commit yourself, commit **only** those tests/simple fixes on the card branch. Do not rewrite the author’s tests, do not create a new branch, do not push unless the user asks.
3. **Generate, do not format or typecheck.** No Pint/Prettier/`eslint --fix`; no PHPStan/`vue-tsc`/`tsc`. Style = manager **Format** (Finalize runs it on Pass). Ask before formatting.
4. You may run **only** the new/changed test to validate the commit. Do **not** measure Coverage/Mutation/full Tests.
5. Ask the user to run manager **Coverage** → **Mutation** → **Tests** → **Typecheck** (backend as applicable). Close gaps via `next coverage` / `correct coverages` / `next mutation` / `correct mutations` / `to correct` / `typecheck.md` — same prompts as author handoff; entry is this reviewer branch.
6. When gates are `pass`/`empty`/`skipped` (or user skips): `"result": "pass"` + write `finalize-evidence.md` (still **no** `save-media` for Evidência). End with **`Pode rodar o script Finalize`** and stop — script commits/Format/push + posts Evidência + moves to 'Validação'. If Core still Pass but gates stay open and you stop without closing them: `"result": "reviewer-fix"` (stay QA/CR); list remaining gate work in the scoreboard — do **not** bounce to Corrigir for gate-only debt; do **not** say Finalize is ready.

## 4. Outcome file

Do **not** approve PRs and do **not** move the card. Write `olie/cards/{{ code }}/review-outcome.json`:

```json
{"version": 1, "result": "pass"}
```

`result` is `pass`, `fail`, or `reviewer-fix`. On Pass with dirty product clones, also write `finalize-commits.json` (one conventional message per dirty directory — same as author; **api-main** scope = one `[a-z]+` word). On Pass or Fail, `finalize-evidence.md` is required for Finalize. After the files exist: **`Pode rodar o script Finalize`** (same phrase as `finalize.md` Phase A) — stop. Do **not** phrase it as “rode o menu” / “rode Finalize”. The **script** (`finalize.md`): Pass → commit + Format commit + push → 'Validação'; `fail` → post Evidência + move-only 'Corrigir'; `reviewer-fix` stays.

## 5. Scoreboard

Card · owners · started/ended · duration · backend · dump path · core Pass/Fail · bounce · author reproduce-handoff yes/no (quote) · findings by class · Gap/Coverage/Mutation/Tests status · test packet summary (Corrigir) or reviewer commits (Reviewer branch) · UX/E2E/CAPTCHA · PRs · funnel · incidents.
