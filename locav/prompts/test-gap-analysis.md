# Test gap analysis

Review card {{ code }}. Compare the card’s requirements with the tests already written for this change set.

This prompt has **exactly two exits**:

1. **No tests to add** — every card-related use case already has automated coverage in the change set.
2. **Tests to add** — a list of missing tests, each with a **title** and a **description** (Brazilian Portuguese; no prompt paths — **Card content vs chat** in `~/git/locav/prompts/workflow-policy/card-context.md`).

**Where the list goes** depends on the entry point:

- **Own card (develop handoff)** — chat only. Do **not** write the list into the project/card content. The author closes those gaps in the same handoff before Typecheck → `finalize.md` / pull requests.
- **Colleague stack** — Cursor chat / scoreboard only by default. Write into the project/card **only** when **Colleague review outcome** moves to 'Corrigir' for a failure outside gap/mutation/coverage (see **Project content (gap / mutation / coverage)** in `workflow-policy/gates.md`).

Do **not** invent a third exit. Do **not** implement the missing tests in this paste unless the user explicitly asks. Do not run mutation testing here.

Run this **before** `~/git/locav/prompts/coverage-testing.md` when that step applies (own-card: gap → coverage → mutation → Pest parallel → finalize).

Two entry points:

1. **Own card (develop handoff)** — after `~/git/locav/prompts/implementation-validation.md` passes, when the change set touched `LocavApi` and/or `locav-front`. Next: if `LocavApi` changed → `coverage-testing.md` → `mutation-testing.md` → `tests-parallel.md` → Tests → Typecheck → `finalize.md; if only front → `tests-parallel.md` → Tests → Typecheck → `finalize.md. Gaps stay in chat; close them before coverage / PRs.
2. **Colleague card in 'QA/CR'** — after `~/git/locav/prompts/colleague-review.md`, when backend and/or front changed, **before** mutation (mutation still only if `LocavApi` changed). Leave the card in 'QA/CR' until the remaining stack finishes. Gaps reported here feed the colleague scoreboard; **Colleague review outcome** decides Corrigir vs **reviewer-fix** (gap/mutation/coverage alone do not bounce the author).

Chat commands: `~/git/locav/prompts/workflow-policy/gates.md` → **Chat commands**.

If MCP, requests, shell, Docker, or other tooling this prompt assumes will work **fails or stalls too long**: stop, report the objective error, and treat it as a signal that **this prompt needs updating**. Do not silently work around it. Exception: `olie-flow-ai` `needsAuth` while the Cursor desktop already shows that server authenticated is **MCP auth** in the shared workflow policy. Do not call `mcp_auth` and do not ask the user to sign in again. Shared detail: `~/git/locav/prompts/workflow-policy/tools.md`.

## Scope (Locav)

Analyze **both** sides the change set touched:

| Area | Path | What counts as tests |
| --- | --- | --- |
| Backend | `~/git/locav/LocavApi` | `*Test.php` under `tests/` (Pest/PHPUnit) |
| Frontend | `~/git/locav/locav-front` | Cypress under `cypress/e2e` (and unit tests the repo already uses for that change, if any) |

Skip an area that the change set did not touch. Skip the whole prompt when neither `LocavApi` nor `locav-front` changed.

**Re-run budget:** if this pass already reported No tests to add / Tests to add for the current diff in this chat, do not re-derive the matrix until requirements or tests change. Shared rule: **Expensive re-run budget** in `workflow-policy/gates.md`.

## 1. Load the card and requirements

1. **Card Spec** at `~/git/locav/cards/{{ code }}/` required. Missing → **stop**; user runs **Card Spec**. Do not MCP-rebuild Caderno/media.
2. Read `project.md`, `notebook/`, and `media.md` for requirements and behavior.
3. List repositories/branches and open PRs (from `project.md` / `prs.md`; `gh` if needed).

Do not judge from the title alone.

## 2. Collect tests in the change set

Base branch: `preview` (`~/git/locav/prompts/project.md`). Resolve the backend file list with **Backend change-set** in `~/git/locav/prompts/workflow-policy/gates.md` (do not treat empty `<base>...HEAD` alone as no backend).

**Backend** (if touched): added/modified `*Test.php` under `LocavApi/tests/` from that recipe, including local edits. Optionally `docker exec -w /srv locav-backend php artisan test --compact <paths>`.

**Frontend** (if touched): added/modified specs under `locav-front/cypress/e2e` (and other front test files in the diff). Do not require a full Cypress run in this paste; skim the specs against the card. If a quick host Cypress for one file is needed and tooling fails, stop and report (prompt-health).

## 3. Gap analysis

From the card requirements (and only those), derive concrete use cases. Tag each as **backend**, **frontend**, or **both**. Skim existing change-set tests to decide covered vs missing. Do not mark a use case covered because UI or PHP “looks right”.

Out of scope: unrelated product areas, full-tree inventory, mutation score, meta-repo-only suites.

For every **missing** test, draft one list item:

- **Title** — short name the author can turn into a test / example / Cypress title.
- **Description** — what to assert, backend vs frontend, and why the card requires it (optional: suggested Pest file or `cypress/e2e/...`).

## 4. Report

- Card {{ code }}.
- Owner(s) ('atribuído a').
- Repositories / branches / PRs reviewed.
- Exactly one of the two exits below.
- Checks that did not run, and why.

## 5. Outcome (two exits only)

1. **No tests to add** — Say so. In the **Cursor chat** only, if `LocavApi` changed, recommend `~/git/locav/prompts/coverage-testing.md`; if only front, recommend `tests-parallel.md`; else `finalize.md`.
2. **Tests to add** — In the chat report, list each missing test as **title** + **description**.
   - **Own-card:** chat only — do **not** write into the card. Recommend mutation next is manager **Tests** (`tests-parallel.md`) → **Typecheck** (`typecheck.md`) → Tests → Typecheck → `finalize.md from this prompt when mutation still applies. Close the gaps (or have the author close them) before pre-QA / PRs.
   - **Colleague stack:** leave 'QA/CR'; continue to mutation when backend applies. Keep the list in Cursor chat for the scoreboard / **reviewer-fix** path. Write into the card only when the combined outcome moves to 'Corrigir' (colleague review fail) and the author still needs those tests.

Never invent a third exit or funnel path. Shared rules: `workflow-policy.md` index + modules.
