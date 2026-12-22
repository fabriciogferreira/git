# Colleague Card Review — coordinator

Review card `dl-102` in 'QA/CR'. Product review = `colleague-review-core.md`. You do **not** measure Coverage/Mutation/Tests and do **not** MCP-rebuild Card Spec. Manager owns measure; this paste **orchestrates** (ask the user to run menus / `next coverage` …) and may fix only `tests_only` / `simple_fix` on the **Reviewer** branch.

**Agent = texto/arquivos only.** Write `finalize-evidence.md`, `review-outcome.json`, Testes esperados / disclaimer / findings into those files (and the chat scoreboard). **Never** call `save-media-tool`, `move-project-to-funnel-step-tool`, notebook create/edit, or any other board-write MCP from this paste — including “postar no card”, disclaimer, or Testes esperados. The user runs manager **Finalize**; the **script** posts media and moves the card (`finalize.md`, `workflow-policy/evidence.md`). Do not request MCP approval for card writes.

Outcome: **Colleague review outcome** in `workflow-policy/gates.md`. Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers or the whole `workflow-policy/` tree.

## 0. Preconditions (user / manager)

| Need | Source |
| --- | --- |
| Host-card | Manager **Open**, then **Prepare** (starts the execution on 'QA/CR') |
| Card Spec | `locav/cards/dl-102/` (raiz do meta-repo) — missing → **stop** |
| Gap (backend and/or front) / Coverage / Mutation (if backend) / Tests | Manager artifacts under `~/.local/share/project-card-manager/…` |

Do **not** sandbox-measure or MCP-rebuild the dump. Do not move here.

## 1. Bootstrap

1. Read dump: `project.md`, `media.md`, `notebook/`.
2. Confirm 'QA/CR' (dump; MCP details only if user asked to refresh board).
3. Classify bounce from `media.md` logs (`workflow-policy/gates.md`). Record `bounce=yes/no`.
4. Backend touch from dump/PRs — empty three-dot alone ≠ no backend.
5. Prefer Open checkout; no destroy at end. Record `started_at` UTC.
6. **Card branch tip (post-rebase):** on each product clone, confirm HEAD is the **current Card Spec PR branch** (`media.md` Pull Request back/front), not another branch that only shares the card code (ex. `feature/DL-102-locav-cards` vs `feature/DL-102-relatorio-contabil-mensal`). If the card branch is ahead/behind `origin/<branch>` (author rebased/force-pushed), **do not** review the stale local tip. Sync to `origin` first — ask the user to re-run manager **Open** / `workvm-host-card ensure` (ensure now resets local → `origin/<branch>`), or run `workvm-host-card-git checkout -B <branch> origin/<branch>` in that clone. Going via `develop` + deleting the local branch is unnecessary. Unrelated dirty product work → stop (`colleague-review-core.md` §4).

## 2. Product review → Gap → classify

**Forbidden:** measuring Coverage/Mutation/Tests yourself.

1. **Core** — run `colleague-review-core.md` for `dl-102` (pass bounce + dump path). Collect Pass/Fail + `findings[]` with class.
2. **Gap** — when `LocavApi` and/or `locav-front` changed: if manager seed missing, ask the user to run manager **Gap**, then read it; produce **Tests to add** / **No tests to add** (`test-gap-analysis.md` exits). Gap items that prove a product bug are `product_change` companions, not a reason to skip Corrigir.
3. **Classify** — merge core findings + Gap into one list. Rubric (`colleague-review-core.md` §6 / `gates.md`): doubt → `product_change`. Core Fail or any `product_change` → **Corrigir branch**. Else if only `tests_only` / `simple_fix` (or none) → **Reviewer branch**.

**Refuse Pass** triad still applies (`gates.md`); missing triad → treat as Core Fail / Corrigir branch.

## 3a. Corrigir branch (author) — `product_change` or Core Fail

**Goal:** one Corrigir handoff with **product + gate** debt — avoid “one error → Corrigir → next error → Corrigir”. Revisor **does not** fix product code and **does not** implement `tests_only` / `simple_fix` here (author owns the round).

1. Draft product findings in chat + inside `finalize-evidence.md` (pt-BR; no class labels, no ledger/prompt jargon). **Do not** post to the board yourself — Finalize posts Evidência.
2. **Gate sweep (manager measure; you orchestrate)** — same menus as the develop handoff, **before** writing `fail` / Finalize:
   - Backend: ask **Gap** (if seed still missing) → **Coverage** → **Mutation** → **Tests** → **Typecheck**.
   - Front-only: **Gap** (if seed still missing) → **Tests** → **Typecheck** (skip Coverage/Mutation when no backend).
   - Read each `latest.json` / seed when the user says `i run` (or equivalent). Do **not** measure yourself. Do **not** close gaps by editing product/tests on this branch — fold every `needs_work` / **Tests to add** / failed check into the packet below.
   - User may **skip** a gate: record `skipped (user)` on the scoreboard and continue; still ship Corrigir with what you have.
3. **Mandatory test packet** (in `finalize-evidence.md` and the chat scoreboard — **not** via MCP) — merge product scenarios **and** gate debt:
   - Block **Testes esperados**: each item = scenario + expected pass/fail (product + Gap titles turned into scenarios).
   - Scoreboard/chat: Gap list; Coverage / Mutation / Tests / Typecheck status + concrete gaps from artifacts (cite `needs_work` items; **do not** invent %). After the author’s fix they re-measure on the new tip.
4. Evidence — write `locav/cards/dl-102/finalize-evidence.md` (`workflow-policy/evidence.md`), including gate rows from artifacts (`ok` / `falhou` / `pending` / `skipped`). **Never** `save-media-tool` here; the **Finalize script** posts it.
5. Write `locav/cards/dl-102/review-outcome.json` with `"result": "fail"`.
6. Scoreboard (§5). End with **`Pode rodar o script Finalize`** and **stop**. The script posts Evidência and moves to 'Corrigir'. Do **not** say “rode Finalize” / “rode o menu”.

## 3b. Reviewer branch — only `tests_only` / `simple_fix` (Core Pass)

1. Short plan in chat (what you will add/fix). Then implement:
   - `tests_only` → tests for Gap **Tests to add** (command `add`);
   - `simple_fix` → tiny non-contract patch.
2. Keep changes in the working tree until ready. Prefer leaving them uncommitted for manager **Finalize** (it commits via `finalize-commits.json`, then Format as a separate commit, then push). If you must commit yourself, commit **only** those tests/simple fixes on the card branch. Do not rewrite the author’s tests, do not create a new branch, do not push unless the user asks.
3. **Generate, do not format or typecheck.** No Pint/Prettier/`eslint --fix`; no PHPStan/`vue-tsc`/`tsc`. Style = manager **Format** (Finalize runs it on Pass). Ask before formatting.
4. You may run **only** the new/changed test to validate the commit. Do **not** measure Coverage/Mutation/full Tests.
5. Ask the user to run manager **Coverage** → **Mutation** → **Tests** → **Typecheck** (backend as applicable). Close gaps via `next coverage` / `correct coverages` / `next mutation` / `correct mutations` / `to correct` / `typecheck.md` — same prompts as author handoff; entry is this reviewer branch.
6. When gates are `pass`/`empty`/`skipped` (or user skips): `"result": "pass"` + write `finalize-evidence.md` (still **no** `save-media` for Evidência). End with **`Pode rodar o script Finalize`** and stop — script commits/Format/push + approves open PRs + posts Evidência + moves to 'Validação'. If Core still Pass but gates stay open and you stop without closing them: `"result": "reviewer-fix"` (stay QA/CR); list remaining gate work in the scoreboard — do **not** bounce to Corrigir for gate-only debt; do **not** say Finalize is ready.

## 4. Outcome file

Do **not** approve PRs and do **not** move the card. Write `locav/cards/dl-102/review-outcome.json`:

```json
{"version": 1, "result": "pass"}
```

`result` is `pass`, `fail`, or `reviewer-fix`. On Pass with dirty product clones, also write `finalize-commits.json` (one conventional message per dirty directory — same as author). On Pass or Fail, `finalize-evidence.md` is required for Finalize. After the files exist: **`Pode rodar o script Finalize`** (same phrase as `finalize.md` Phase A) — stop. Do **not** phrase it as “rode o menu” / “rode Finalize”. The **script** (`finalize.md`): Pass → commit + Format commit + push + `gh pr review --approve` → 'Validação'; `fail` → post Evidência + move-only 'Corrigir'; `reviewer-fix` stays. The agent does not approve.

## 5. Scoreboard

Card · owners · started/ended · duration · backend · dump path · core Pass/Fail · bounce · author reproduce-handoff yes/no (quote) · findings by class · Gap/Coverage/Mutation/Tests/Typecheck status · test packet summary (Corrigir) or reviewer commits (Reviewer branch) · UX/Cypress · PRs · funnel · incidents.
