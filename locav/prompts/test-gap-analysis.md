# Test gap analysis

Review card {{ code }}. Compare the card’s requirements with the tests already written for this change set (Pest on `LocavApi`, Cypress/unit on `locav-front`).

**You do not collect the seed.** The user runs **Gap** in `~/git/manager.sh` (→ `actions/gap.sh` → `bin/workvm-host-card-gap`). That needs **Open** + **Card Spec** first. You only **read** the artifact and report one of two exits.

Contract: `~/git/lib/gap/ARTIFACT.md`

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

## 1. Load the seed

Default paths:

```
~/.local/share/project-card-manager/gap/locav/<code-lower>/latest.json
locav/cards/{{ code }}/gap-seed.md
```

1. Open `latest.json` (or `gap-seed.md` / the path the user gave). If missing → **stop**; user runs **Card Spec** then **Gap**.
2. If `status` is `error` → **stop**; tell the user to run **Card Spec** (and Open) then re-run **Gap**. Do **not** MCP-rebuild.
3. If `status` is `empty` → report **No tests to add** / skipped. Stop. If `status` is `skip_no_backend` or `tests[]` has no `repo` → seed is stale; ask to re-run **Gap**.
4. If `status` is `ready`: read `requirements` and, if needed, `spec_dir` (`project.md`, `notebook/`, `media.md`). Skim `repos[]` + `tests[]` (`repo`, path, `kind`, titles). Optionally open those files under each test `root`.
5. Do **not** MCP-rebuild. Do **not** re-derive the change-set when the seed is fresh.

Do not judge from the title alone.

## 2. Gap analysis

From the card requirements (and only those), derive concrete use cases. Tag each as **backend**, **frontend**, or **both**. Skim `tests[]` to decide covered vs missing. A Pest file does not cover a Cypress risk, and the reverse is also true. Do not mark a use case covered because UI or PHP “looks right”. Missing front tests on a front-only card are still **Tests to add**.

Out of scope: unrelated product areas, full-tree inventory, mutation score.

For every **missing** test, draft one list item:

- **Title** — short name the author can turn into a test / example / Cypress title.
- **Description** — what to assert, backend vs frontend, and why the card requires it (optional: suggested Pest file or `cypress/e2e/...`).

## 3. Report

- Card {{ code }}.
- Owner(s) ('atribuído a').
- Repositories / branches / PRs reviewed.
- Exactly one of the two exits below.
- Checks that did not run, and why.

## 4. Outcome (two exits only)

1. **No tests to add** — Say so. In the **Cursor chat** only, if `LocavApi` changed, recommend `~/git/locav/prompts/coverage-testing.md`; if only front, recommend `tests-parallel.md`; else `finalize.md`.
2. **Tests to add** — In the chat report, list each missing test as **title** + **description** + repo/layer. `add` writes the test in that repo.
   - **Own-card:** chat only — do **not** write into the card. Recommend mutation next is manager **Tests** (`tests-parallel.md`) → **Typecheck** (`typecheck.md`) → Tests → Typecheck → `finalize.md from this prompt when mutation still applies. Close the gaps (or have the author close them) before pre-QA / PRs.
   - **Colleague stack:** leave 'QA/CR'; continue to mutation when backend applies. Keep the list in Cursor chat for the scoreboard / **reviewer-fix** path. Write into the card only when the combined outcome moves to 'Corrigir' (colleague review fail) and the author still needs those tests.

Never invent a third exit or funnel path. Shared rules: `workflow-policy.md` index + modules.
