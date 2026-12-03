# Pre-QA/CR (Televisão)

After `pest-parallel.md` when API gates applied (else after `implementation-validation.md`). Own-card: gap → coverage → mutation → Pest → **this**.

Tooling fail → stop — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers / whole `workflow-policy/` tree. Re-run budget: `workflow-policy/gates.md`.

## Objective

Prepare `{{ code }}` for 'QA/CR': judgment, commits/PRs, forms, board move. Card Spec dump is source of truth. Private Playwright results stay in chat only.

## Phase 1 — Judgment

UX + code quality (same spirit as Locav). Smoke: PHPStan/tests on touched `televisao-api`; front checks when fronts changed. Do not run Pint — manager **Format** makes that commit. Scribe: regenerate if API contract annotations changed (**Scribe** in `host.md`) — dedicated commit when required.

## Phase 2 — Git / PR

Commitlint-friendly commits; push; `gh pr create`/`edit` (**Tool preference**). Forms/checklist for PRs. Extra repo PRs without form fields → append to description (`card-context.md`), never invent fields.

## Phase 3 — Move

Move to 'QA/CR' (`workflow-policy/board.md`). Verify. Fill incoming restrictions first.

## Phase 4 — Close

Decisões then Evidência (`evidence.md`). Meta commit private e2e + media analyses if dirty. Final report: PRs, Scribe, stage.

## Forbidden

Skipping Phase 1; citing private e2e on card/PR; claiming QA/CR without verified move.
