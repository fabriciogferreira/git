# Test gap analysis

Review card {{ code }}. Compare the card’s requirements with the tests already written for this change set — Pest on `televisao-api`, plus front unit (`bun test` and private Vitest) and private Playwright when those repos changed.

**You do not collect the seed.** The user runs **Gap** in `~/git/manager.sh` (→ `actions/gap.sh` → `bin/workvm-host-card-gap`). That needs **Open** + **Card Spec** first. You only **read** the artifact and report one of two exits.

Contract: `~/git/lib/gap/ARTIFACT.md`

This prompt has **exactly two exits**:

1. **No tests to add** — every card-related use case already has automated coverage in the change set.
2. **Tests to add** — a list of missing tests, each with a **title** and a **description** (Brazilian Portuguese; no prompt paths — **Card content vs chat** in `~/git/televisao/prompts/workflow-policy/card-context.md`).

**Where the list goes** depends on the entry point:

- **Own card (develop handoff)** — chat only. Do **not** write the list into the project/card content. The author closes those gaps in the same handoff before Typecheck → `finalize.md` / pull requests.
- **Colleague stack** — Cursor chat / scoreboard only by default. Write into the project/card **only** when **Colleague review outcome** moves to 'Corrigir' for a failure outside gap/mutation/coverage (see **Project content (gap / mutation / coverage)** in `workflow-policy/gates.md`).

Do **not** invent a third exit. Do **not** implement the missing tests in this paste unless the user explicitly asks. Do not run mutation testing here.

Run this **before** `~/git/televisao/prompts/coverage-testing.md` when that step applies (own-card: gap → coverage → mutation → Pest parallel → finalize).

Two entry points:

1. **Own card (develop handoff)** — after `~/git/televisao/prompts/implementation-validation.md` passes, when any product/test repo changed (`televisao-api`, fronts, meet, private e2e). Next: if `televisao-api` changed → `coverage-testing.md` → `mutation-testing.md` → `tests-parallel.md` → Tests → Typecheck → `finalize.md; if only front/e2e → after gap → Tests → Typecheck → `finalize.md. Gaps stay in chat; close them before coverage / PRs.
2. **Colleague card in 'QA/CR'** — after `~/git/televisao/prompts/colleague-review.md`, when any product/test repo changed, **before** mutation (mutation still only if `televisao-api` changed). Leave the card in 'QA/CR' until the remaining stack finishes. Gaps reported here feed the colleague scoreboard; **Colleague review outcome** decides Corrigir vs **reviewer-fix** (gap/mutation/coverage alone do not bounce the author).

Chat commands: `~/git/televisao/prompts/workflow-policy/gates.md` → **Chat commands**.

If MCP, requests, shell, Docker, or other tooling this prompt assumes will work **fails or stalls too long**: stop, report the objective error, and treat it as a signal that **this prompt needs updating**. Do not silently work around it. Exception: `olie-flow-ai` `needsAuth` while the Cursor desktop already shows that server authenticated is **MCP auth** in the shared workflow policy. Do not call `mcp_auth` and do not ask the user to sign in again. Shared detail: `~/git/televisao/prompts/workflow-policy/tools.md`.

## Scope (Televisão)

Analyze **every** side the change set touched:

| Area | What counts as tests |
| --- | --- |
| `televisao-api` | `*Test.php` under `tests/` (Pest/PHPUnit) |
| fronts / meet | unit tests those company repos already use (`bun test`) |
| `televisao-front-e2e` / `televisao-meet-front-e2e` | Vitest `unit/` + Playwright specs in the private suites |

Skip an area the change set did not touch. Skip the whole prompt only when no product/test repo changed. A front-only card still runs Gap.

**Re-run budget:** if this pass already reported No tests to add / Tests to add for the current diff in this chat, do not re-derive the matrix until requirements or tests change. Shared rule: **Expensive re-run budget** in `workflow-policy/gates.md`.

## 1. Load the seed

Default paths:

```
~/.local/share/project-card-manager/gap/televisao/<code-lower>/latest.json
televisao/cards/{{ code }}/gap-seed.md
```

1. Open `latest.json` (or `gap-seed.md`). If missing → **stop**; user runs **Card Spec** then **Gap**.
2. If `status` is `error` → **stop**; Card Spec / Open then re-run **Gap**. Do **not** MCP-rebuild.
3. If `status` is `empty` → **No tests to add** / skipped. Stop. Stale v1 (`skip_no_backend` or `tests[]` without `repo`) → ask to re-run **Gap**.
4. If `status` is `ready`: read `requirements` + `repos[]` + `tests[]`. Optionally open files under each test `root`.
5. Do **not** re-derive the change-set when the seed is fresh.

Do not judge from the title alone.

## 2. Gap analysis

From the card requirements (and only those), derive concrete use cases for automated tests. Tag each as **backend**, **frontend**, or **both**. Skim `tests[]` to decide covered vs missing. Pest does not cover a Playwright/front risk. Prefer gaps that would fail if the implementation regressed the card. Do not mark a use case covered because production code “looks right”.

Out of scope: unrelated product areas, full-suite inventory, mutation score / Pint / CI.

For every **missing** test, draft one list item:

- **Title** — short name the author can turn into a test / example title.
- **Description** — what to assert and why the card requires it (optional: suggested file or describe block).

## 3. Report

- Card {{ code }}.
- Owner(s) ('atribuído a').
- Repositories / branches / PRs reviewed.
- Exactly one of the two exits below.
- Checks that did not run, and why.

## 4. Outcome (two exits only)

1. **No tests to add** — Say so. In the **Cursor chat** only, recommend `~/git/televisao/prompts/coverage-testing.md` when backend coverage still applies; otherwise follow the handoff (`finalize.md` or colleague rules).
2. **Tests to add** — In the chat report, list each missing test as **title** + **description** + repo/layer. Do **not** approve/merge and do **not** move the funnel in this paste.
   - **Own-card:** chat only — do **not** write into the card. Still recommend mutation next is manager **Tests** (`tests-parallel.md`) → **Typecheck** (`typecheck.md`) → Tests → Typecheck → `finalize.md from this prompt. Close the gaps (or have the author close them) before pre-QA / PRs.
   - **Colleague stack:** leave 'QA/CR' and continue to `mutation-testing.md` if it still applies. Keep the list in Cursor chat for the scoreboard / **reviewer-fix** path. Write into the card only when the combined outcome moves to 'Corrigir' (colleague core fail) and the author still needs those tests.

Never invent a third exit or funnel path. Shared rules: `workflow-policy.md` index + modules.
