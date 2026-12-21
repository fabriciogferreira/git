# Test gap analysis (agent)

Review card {{ code }}. Compare the card’s requirements with the tests already written for this change set — Pest on `api-main`, Vitest/Playwright in `olie-front-tests`, and tests in any other changed repo (`olie-fronts`, backoffice, landing, websocket).

**You do not collect the seed.** The user runs **Gap** in `~/git/manager.sh` (→ `actions/gap.sh` → `bin/workvm-host-card-gap`). That needs **Open** + **Card Spec** first. You only **read** the artifact and report one of two exits.

Contract: `~/git/lib/gap/ARTIFACT.md`

This prompt has **exactly two exits**:

1. **No tests to add** — every card-related use case already has automated coverage in the change set, in the right repo/layer.
2. **Tests to add** — a list of missing tests, each with a **title**, a **description**, and the **repo/layer** (Pest / Vitest / Playwright / other; Brazilian Portuguese; no prompt paths — **Card content vs chat** in `~/git/olie/prompts/workflow-policy/card-context.md`).

**Where the list goes** depends on the entry point:

- **Own card (develop handoff)** — chat only. Do **not** write the list into the project/card content. The author closes those gaps in the same handoff before `finalize.md` / pull requests.
- **Colleague stack** — Cursor chat / scoreboard by default. On **Corrigir** (`product_change` / Core Fail), the coordinator posts scenarios as card **Testes esperados** (plus Gap titles in the scoreboard) — see **Colleague review outcome** in `workflow-policy/gates.md` and `colleague-review.md` §3a. On **reviewer-fix**, Gap lists stay in chat only.

Do **not** invent a third exit. Do **not** implement the missing tests in this paste unless the user explicitly asks (`add`). Do not run mutation / coverage measure here.

## What the user does

1. Manager → **Card Spec** (if missing) → **Gap** → project `olie` → card.
2. Script writes change-set tests from **every** changed repo + `project.md` excerpt.
3. User pastes the path to `latest.json` / `latest.md` (or asks you to open it).

Default paths:

```
~/.local/share/project-card-manager/gap/olie/<code-lower>/latest.json
olie/cards/{{ code }}/gap-seed.md
```

## What you do

1. Open `latest.json` (or `gap-seed.md` / the path the user gave).
2. If `status` is `error` → **stop**; tell the user to run **Card Spec** (and Open) then re-run **Gap**. Do **not** MCP-rebuild.
3. If `status` is `empty` → report **No tests to add** / skipped (no product or test repo in the change-set). Stop. If `status` is `skip_no_backend` or `tests[]` has no `repo` field → seed is stale (API-only v1); ask the user to re-run **Gap**. Do **not** judge on that seed.
4. If `status` is `ready`:
   - Read `requirements` (excerpt + notebook titles) and, if needed, files under `spec_dir` (`project.md`, `notebook/`).
   - Skim `repos[]` (which clones changed) and `tests[]` (`repo` + path + `kind` + `it`/`test`/`describe` titles). Optionally open those files under each test `root` for detail.
   - Derive card use cases vs covered scenarios. Tag each as **backend**, **frontend**, or **both**. A use case is covered only when the matching layer has a change-set test. Pest does **not** cover a Vue/helper/e2e risk, and a Playwright spec does **not** replace Pest for domain/permission/`frame_id`.
   - Use the lowest layer that catches the risk (`workflow-policy/frontend-testing.md`): Pest, then private Vitest `unit/`, then Playwright.
   - Do **not** mark covered because production “looks right”. Missing tests on a front-only card are still **Tests to add**.
   - Exit with **No tests to add** or **Tests to add** (title + description + repo/layer each).
5. Do **not** call `get-project-details-tool` / notebook / media MCP to rebuild the dump. Do **not** re-derive `develop...HEAD` when `tests[]` / `repos[]` are already in the artifact (unless the user says the seed is stale — then ask them to re-run **Gap**).

Out of scope: unrelated areas, full-tree inventory of every suite, mutation score. Frontend unit and e2e **are** in scope when the card changed front or private tests.

## Chat commands (this prompt)

| Command | Meaning |
| --- | --- |
| (user ran Gap / pasted artifact) | Read seed and report one exit. |
| `add` | After **Tests to add**: implement every listed missing test in the listed repo/layer (Pest in `api-main`, Vitest/Playwright in the card `olie-front-tests`, smoke only if the company front already uses `*.test.mjs`). Do not run Pint or any formatter (ask the user in chat if you think one is needed). Then recommend `try again` (user re-runs **Gap**, you re-read). |
| `try again` | After `add` or a new Gap run: read the new seed / re-judge. Do not re-scan an unchanged seed “to confirm”. |
| `next prompt` | After **No tests to add**, recommend Coverage (manager) when backend applies; otherwise Tests. While **Tests to add** remain, refuse until `add` / closed. |
| `to correct` | Not for this list — use `add`. |

**Re-run budget:** if this pass already reported for the current seed tip in this chat, do not re-derive until requirements or tests change. Shared: **Expensive re-run budget** in `workflow-policy/gates.md`.

If tooling fails: stop, report, offer `resolva` / `documente` / `resolva permanentemente`. Exception: `olie-flow-ai` `needsAuth` with desktop authenticated → **MCP auth**. Shared: `workflow-policy/tools.md`.

## Report

- Card {{ code }}.
- Repos / branch / tip from seed (`repos[]`).
- Exactly one of the two exits.
- Checks that did not run, and why.

## Outcome

1. **No tests to add** — Say so. Recommend manager **Coverage** next on develop handoff when backend applies; otherwise **Tests**.
2. **Tests to add** — List title + description. Do not approve / move funnel. User may `add` then `try again`.

Never invent a third exit. Shared index: `~/git/olie/prompts/workflow-policy.md` (open only the named module).
