# Pre-QA/CR (Televisão)

After `pest-parallel.md` when API gates applied (else after `implementation-validation.md`). Own-card: gap → coverage → mutation → Pest → **this**.

Tooling fail → stop — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers / whole `workflow-policy/` tree. Re-run budget: `workflow-policy/gates.md`.

## Objective

Prepare `{{ code }}` for 'QA/CR': judgment, commits/PRs, forms, board move. Card Spec dump is source of truth. Private Playwright results stay in chat only.

## Phase 1 — Judgment

UX + code quality (same spirit as Locav). Smoke: Tests and Typecheck artifacts are `pass` or `empty`. Do not run PHPStan or PHP CS Fixer — **Finalize** runs the fixer. Scribe: regenerate if API contract annotations changed (**Scribe** in `host.md`) — dedicated commit when required.

## Phase 2 — Files for Finalize

Do not commit, push, open pull requests, or move the card. Do not run Pint — **Finalize** runs PHP CS Fixer.

Write `televisao/cards/{{ code }}/finalize-commits.json` with one conventional commit message per dirty clone. Keys are directory names (`televisao-api`, `televisao-front`, `televisao-meet-front`, `televisao-meet-core`).

Write `televisao/cards/{{ code }}/pr-bodies.json` with the filled `.github/pull_request_template.md` of each clone that needs a new pull request. Keep the template headings. Same keys. Missing template → stop and report.

The user runs manager **Finalize**. The script commits, runs PHP CS Fixer as its own commit, opens a pull request only when none is open, fills **Pull Request (front)** / **Pull Request (back)** when that pull request exists, and moves to 'QA/CR'. A meet repo without a matching form field is skipped.

## Phase 3 — After the artifact

Read the Finalize artifact. `blocked` / `needs_work` → fix `agent_actions`; the user re-runs **Finalize**. `pass` → Decisões then Evidência. Do not move again.

## Phase 4 — Close

Decisões then Evidência (`evidence.md`). Meta commit private e2e + media analyses if dirty. Final report: PRs, Scribe, stage.

## Forbidden

Skipping Phase 1; citing private e2e on card/PR; claiming QA/CR without verified move.
