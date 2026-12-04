# Pre-QA/CR (Locav)

After `pest-parallel.md` when backend/front gates applied (else after `implementation-validation.md`). Own-card: gap → coverage → mutation → Pest → **this**.

Tooling fail → stop — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers / whole `workflow-policy/` tree. Re-run budget: `workflow-policy/gates.md`.

## Objective

Prepare `{{ code }}` for 'QA/CR': quality judgment, commits/PRs, forms, board move. Card Spec dump is source of truth.

## Phase 1 — Judgment

UX (loading/dup-submit/errors), code quality (no stray console/debug, enums, no unrelated layout), Radix/shadcn prefs. Smoke: Tests and Typecheck artifacts are `pass` or `empty`. Do not run PHPStan or PHP CS Fixer. Cypress: author branch owns specs — verify they exist when UI changed.

## Phase 2 — Files for Finalize

Do not commit, push, open pull requests, or move the card.

Write `locav/cards/{{ code }}/finalize-commits.json` with one conventional commit message per dirty clone. Keys are directory names (`LocavApi`, `locav-front`).

Write `locav/cards/{{ code }}/pr-bodies.json` with the filled `.github/pull_request_template.md` of each clone that needs a new pull request. Keep the template headings. Same keys.

The user runs manager **Finalize**. The script commits from the first file, runs PHP CS Fixer as its own commit, opens a pull request only when none is open (including after the previous one was merged), fills **Pull Request (front)** / **Pull Request (back)** when that pull request exists, and moves to 'QA/CR'.

## Phase 3 — After the artifact

Read the Finalize artifact. `blocked` / `needs_work` → fix `agent_actions`; the user re-runs **Finalize**. `pass` → Decisões then Evidência. Do not move again.

## Phase 4 — Close

Post Decisões (if any) then Evidência (`workflow-policy/evidence.md` / `card-context.md`). Meta commit media/e2e analyses if dirty (`pre-qa` meta rules). Final report: PRs, checks, stage.

## Forbidden

Skipping Phase 1; claiming QA/CR without verified move; `@` policy dump.
