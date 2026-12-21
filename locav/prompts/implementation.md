# Card Development Workflow

Implement card `lcv-39`. Read Card Spec → plan → code. Shared policy: open only the module you need (`workflow-policy.md` index). **Do not** `@`-attach ledgers or the whole `workflow-policy/` tree — `Read` one path when required.

If tooling fails/stalls: stop, offer `resolva` / `documente` / `resolva permanentemente` (**Tooling failures** in `workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. Exception: `olie-flow-ai` `needsAuth` with desktop authenticated → **MCP auth** (no `mcp_auth`).

### Chat commands

| Command | Do this |
| --- | --- |
| `next` | Next checklist item (controlled mode). |
| `next prompt` | After this paste: run `implementation-validation.md`. |
| `try again` | Resume this prompt from the blocked item. |
| `to correct` | Only after validation **Needs code fixes**. |
| `add` | Only after gap **Tests to add**. |
Full table: `workflow-policy/gates.md`.

### 0. Card Spec

Assume host-card already **open** (do not re-`ensure` / do not destroy). Spec at `~/git/locav/cards/<CODE>/` (**UPPERCASE** `LCV-17`) (`README.md`, `project.md`, `media.md`, `notebook/`). Missing → **stop**; user runs manager **Card Spec**. Do not MCP-rebuild.

Read `project.md`, `media.md`, `notebook/` (from `index.md`). **Deferred decisions** (`workflow-policy/card-context.md`): stop, ask, recommend + why; read parent/children dumps when listed. Media: reuse `locav/cards/{CODE}/{MEDIA_ID}.md` or analyze via skills; never post analysis to card content; no commit in this pass.

### 1. Stage

MCP move: `not-started` → `in-progress` only (`workflow-policy/board.md`). Already there → continue. Other stage → report and wait. No project execution.

### 2. Git

Per repo the card touches: preserve dirty work; update base (`project.md`); **derive** the card branch from Card Spec (**Card branch** in `workflow-policy/card-context.md`) — do **not** ask the user for a name and do **not** use an Olie-style form recommendation. Create/checkout that exact branch. Never implement on the base branch (`preview`).

### 3. Plan (Plan mode)

`SwitchMode` → **plan**. Investigate read-only. `CreatePlan` (or ignored local dir — not a product doc). Include: objective, AC, codebase findings, interference, test gaps (Cypress under `locav-front/cypress` when front changes; Pest on `LocavApi` when API changes), ordered checklist, risks, **Issues encountered during development**. Front/API cards also: means, request/perf impacts, screens+why, foreseen problems (plan/chat only — not card content).

**Stop.** Do not code until the user sends `next` (or explicitly waives controlled mode).

### 4. Implement

Default: one checklist item per `next`. Mark complete only after that item’s verification. Update the plan/issues log. On new scope/risk, stop and adjust the plan before continuing.

Quality (short): smallest correct change; no unrelated refactors; tests for behavior; UX contraste/feedback/comportamento when UI touched. **`locav-front`:** Cypress specs under `cypress/e2e` for the UI behavior (same branch); run via **Running Cypress** in `workflow-policy/host.md`. **`LocavApi`:** new/edited tests are Pest 4; host-card Pest stays on `workvm-host-card-pest` (sandbox, serial — one test DB). Do not pass `--parallel` / `--processes` on that sandbox. Convert a PHPUnit file this card edits with Drift (`pest --drift <file>` in `locav-backend`). **LocavApi is in production:** never edit a migration that already ran in shared/prod — only **new** migrations; when schema/data changes touch existing rows, plan for real data (backfill, revoke/re-issue, nullable→constrain), do not assume empty tables. Do not run PHP CS Fixer or Pint — manager **Format** makes the style commit.

### 5. Done

Checklist complete + report (paths, tests, Cypress/Pest notes, open issues).

**Caderno — Como validar em produção (required):** write **only** `locav/cards/{{ code }}/finalize-notebook-como-validar.json` (no MCP notebook tools). Shape: `{"version":1,"name":"Como validar em produção","markdown":"…"}` with **3–7** steps for the production host (where to click, what to observe, expected result). No passwords, no localhost, no private e2e jargon. **Manager Finalize** creates/updates the Caderno page from that file (`ARTIFACT.md`). Production review prefers this page when planning.

**Do not** commit/push/PR or hint at it — next is `implementation-validation.md` (`next prompt`). Evidence table is Finalize’s job (`workflow-policy/evidence.md`).
