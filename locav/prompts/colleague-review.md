# Colleague Card Review — coordinator

Review card `{{ code }}` in 'QA/CR'. Product review = `colleague-review-core.md`. You do **not** measure Coverage/Mutation/Tests and do **not** MCP-rebuild Card Spec. Manager owns measure; this paste **orchestrates** (ask the user to run menus / `next coverage` …) and may fix only `tests_only` / `simple_fix`.

Outcome: **Colleague review outcome** in `workflow-policy/gates.md`. Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers or the whole `workflow-policy/` tree.

## 0. Preconditions (user / manager)

| Need | Source |
| --- | --- |
| Host-card | Manager **Open**, then **Prepare** (starts the execution on 'QA/CR') |
| Card Spec | `locav/cards/{{ code }}/` (raiz do meta-repo) — missing → **stop** |
| Gap / Coverage / Mutation (if backend) / Tests | Manager artifacts under `~/.local/share/project-card-manager/…` |

Do **not** sandbox-measure or MCP-rebuild the dump. Missing backend artifacts → scoreboard **pending (user)**; Pass is eligible for `finalize` → 'Validação' only when `pass`/`empty`/`skipped` (or user skips). Do not move here.

## 1. Bootstrap

1. Read dump: `project.md`, `media.md`, `notebook/`.
2. Confirm 'QA/CR' (dump; MCP details only if user asked to refresh board).
3. Classify bounce from `media.md` logs (`workflow-policy/gates.md`). Record `bounce=yes/no`.
4. Backend touch from dump/PRs — empty three-dot alone ≠ no backend.
5. Prefer Open checkout; no destroy at end. Record `started_at` UTC.

## 2. Product review → Gap → classify

**Forbidden:** measuring Coverage/Mutation/Tests yourself.

1. **Core** — run `colleague-review-core.md` for `{{ code }}` (pass bounce + dump path). Collect Pass/Fail + `findings[]` with class.
2. **Gap** — when backend: read manager seed; produce **Tests to add** / **No tests to add** (`test-gap-analysis.md` exits). Gap items that prove a product bug are `product_change` companions.
3. **Classify** — merge core findings + Gap into one list. Doubt → `product_change`. Core Fail or any `product_change` → **Corrigir branch**. Else if only `tests_only` / `simple_fix` (or none) → **Reviewer branch**.

**Refuse Pass** triad still applies (`gates.md`); missing triad → treat as Core Fail / Corrigir branch.

## 3a. Corrigir branch (author) — `product_change` or Core Fail

Revisor **does not** fix product code, even if the patch looks small.

1. Post product findings on the card (pt-BR; no class labels, no ledger/prompt jargon).
2. **Mandatory test packet** (same media or follow-up):
   - Card block **Testes esperados**: each item = scenario + expected pass/fail.
   - Scoreboard/chat: Gap titles; Coverage/Mutation remeasure hints after the fix. Do **not** invent % without a fresh artifact.
3. Evidence (`workflow-policy/evidence.md`).
4. Write `locav/cards/{{ code }}/review-outcome.json` with `"result": "fail"`.
5. Scoreboard (§5). Stop — user runs **Finalize** → 'Corrigir'. No reviewer coverage/mutation loops.

## 3b. Reviewer branch — only `tests_only` / `simple_fix` (Core Pass)

1. Short plan in chat. Then implement:
   - `tests_only` → tests for Gap **Tests to add** (command `add`);
   - `simple_fix` → tiny non-contract patch.
2. Prefer leaving changes uncommitted for manager **Finalize**. Do not rewrite the author’s tests, do not create a new branch, do not push unless asked.
3. **Generate, do not format or typecheck.** Ask before formatting.
4. You may run **only** the new/changed test to validate. Do **not** measure Coverage/Mutation/full Tests.
5. Ask the user to run manager **Coverage** → **Mutation** → **Tests** → **Typecheck** (backend as applicable).
6. When gates are `pass`/`empty`/`skipped` (or user skips): `"result": "pass"` + evidence. If Core still Pass but gates stay open: `"result": "reviewer-fix"` (stay QA/CR).

## 4. Outcome file

Do **not** approve PRs and do **not** move the card. Write `locav/cards/{{ code }}/review-outcome.json`:

```json
{"version": 1, "result": "pass"}
```

`result` is `pass`, `fail`, or `reviewer-fix`. On Pass with dirty product clones, also write `finalize-commits.json`. User runs manager **Finalize** (`finalize.md`): Pass → 'Validação'; `fail` → 'Corrigir'; `reviewer-fix` stays.

## 5. Scoreboard

Card · owners · started/ended · duration · backend · dump path · core Pass/Fail · bounce · findings by class · Gap/Coverage/Mutation/Tests status · test packet summary (Corrigir) or reviewer commits · UX/Cypress · PRs · funnel · incidents.
