# Colleague Card Review — coordinator

Review card `{{ code }}` in 'QA/CR'. Product review = `colleague-review-core.md`. You do **not** measure Coverage/Mutation/Tests and do **not** MCP-rebuild Card Spec. Manager owns measure; this paste **orchestrates** (ask the user to run menus / `next coverage` …) and may fix only `tests_only` / `simple_fix`.

Outcome: **Colleague review outcome** in `workflow-policy/gates.md`. Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers or the whole `workflow-policy/` tree.

## 0. Preconditions (user / manager)

| Need | Source |
| --- | --- |
| Host-card | Manager **Open**, then **Prepare** (starts the execution on 'QA/CR') |
| Card Spec | `televisao/cards/{{ code }}/` (raiz do meta-repo) — missing → **stop** |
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
2. **Gap** — when `televisao-api` touched: read manager seed; produce **Tests to add** / **No tests to add**.
3. **Classify** — merge core findings + Gap. Doubt → `product_change`. Core Fail or any `product_change` → **Corrigir branch**. Else if only `tests_only` / `simple_fix` (or none) → **Reviewer branch**.

**Refuse Pass** triad still applies (`gates.md`); missing triad → treat as Core Fail / Corrigir branch.

## 3a. Corrigir branch (author) — `product_change` or Core Fail

Revisor **does not** fix product code.

1. Post product findings on the card (pt-BR; no class labels).
2. **Mandatory test packet**: card block **Testes esperados** + scoreboard Gap/Coverage/Mutation hints.
3. Evidence (`workflow-policy/evidence.md`).
4. Write `televisao/cards/{{ code }}/review-outcome.json` with `"result": "fail"`.
5. Scoreboard (§5). Stop — user runs **Finalize** → 'Corrigir'.

## 3b. Reviewer branch — only `tests_only` / `simple_fix` (Core Pass)

1. Short plan; implement tests/simple fixes only.
2. Prefer uncommitted trees for manager **Finalize**. Private e2e specs OK in meta clone.
3. **Generate, do not format or typecheck.**
4. Ask user to run manager **Coverage** → **Mutation** → **Tests** → **Typecheck**.
5. Gates green → `"result": "pass"`; gates open → `"result": "reviewer-fix"`.

## 4. Outcome file

Do **not** approve PRs and do **not** move. Write `televisao/cards/{{ code }}/review-outcome.json` (`pass` / `fail` / `reviewer-fix`). On Pass with dirty clones, also `finalize-commits.json`. User runs manager **Finalize**.

## 5. Scoreboard

Card · owners · started/ended · duration · backend · dump path · core Pass/Fail · bounce · findings by class · Gap/Coverage/Mutation/Tests · test packet or reviewer commits · UX/E2E · PRs · funnel · incidents.
