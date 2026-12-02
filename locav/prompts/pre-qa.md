# Pre-QA/CR (Locav)

After `pest-parallel.md` when backend/front gates applied (else after `implementation-validation.md`). Own-card: gap → coverage → mutation → Pest → **this**.

Tooling fail → stop — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers / whole `workflow-policy/` tree. Re-run budget: `workflow-policy/gates.md`.

## Objective

Prepare `{{ code }}` for 'QA/CR': quality judgment, commits/PRs, forms, board move. Card Spec dump is source of truth.

## Phase 1 — Judgment

UX (loading/dup-submit/errors), code quality (no stray console/debug, enums, no unrelated layout), Radix/shadcn prefs. Smoke: PHPStan/tests/CS Fixer on touched `LocavApi`; front lint when `locav-front` changed. Cypress: author branch owns specs — verify they exist when UI changed.

## Phase 2 — Git / PR

Per touched repo: commitlint-friendly messages; push card branch; open/update PRs (`gh` create/edit — **Tool preference** in `tools.md`). Assignees/reviewers from card when possible. Fill board forms / checklist for PR created. Docs/Postman-style fields if Locav has them on the destination step.

## Phase 3 — Move

Move to 'QA/CR' via MCP (`workflow-policy/board.md`). Verify stage. Incoming forms first if required.

## Phase 4 — Close

Post Decisões (if any) then Evidência (`workflow-policy/evidence.md` / `card-context.md`). Meta commit media/e2e analyses if dirty (`pre-qa` meta rules). Final report: PRs, checks, stage.

## Forbidden

Skipping Phase 1; claiming QA/CR without verified move; `@` policy dump.
