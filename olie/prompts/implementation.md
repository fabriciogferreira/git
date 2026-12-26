# Card Development Workflow

Implement card `DOP-1291`. Read Card Spec → plan → code. Shared policy: open only the module you need (`workflow-policy.md` index). **Do not** `@`-attach ledgers, the whole `workflow-policy/` tree, or unrelated cards — `Read` one path when required.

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

Assume host-card already **open** (do not re-`ensure` / do not destroy). Spec at `olie/cards/<CODE>/` (**UPPERCASE** `DOP-1180`) (`README.md`, `project.md`, `media.md`, `notebook/`). Missing → **stop**; user runs manager **Card Spec**. Do not MCP-rebuild.

Read `project.md`, `media.md`, `notebook/` (from `index.md`), and `cited.md` when present. Card branch = latest `Campo Branch` / `[Gerador de branch]` in `media.md` (**Card branch** in `workflow-policy/card-context.md`). Do **not** call get-project / get-form for form 394. Cited card stages come from `cited.md` (**Cited cards** in `workflow-policy/card-context.md`) — do **not** `get-project-details` the dependencies and do **not** trust leftover sibling `cards/<OTHER>/` dumps. **Deferred decisions** (`workflow-policy/card-context.md`): stop, ask, recommend + why; read parent/children dumps when listed. Media: reuse `olie/cards/{CODE}/{MEDIA_ID}.md` or analyze via skills; never post analysis to card content; no commit in this pass.

**Repos / workspace:** Open already ran Spec→infer→(LLM if ambiguous)→clones before the Cursor window (`repos.json`; author/QA: `api-main` + `git`; **Revisão produção** is meta-only `git`). If plan needs another product repo not cloned yet: merge into `repos.json` and ask the user for manager **Expand Repos** / `expand-repos --repo <name>` (**Selective product repos** in `workflow-policy/host.md`). Do not re-`ensure` only for that.

### 1. Stage

MCP move: `not-started` → `in-progress` only (`workflow-policy/board.md`). Already there → continue. Other stage → report and wait. Do not start a project execution — manager **Prepare** does that when the card is already 'Em progresso', 'QA/CR', or 'Revisão produção'.

### 2. Git

Per repo the card touches: preserve dirty work; update base (`project.md`); create/checkout the **exact** card branch from the `media.md` timeline (**Card branch** in `workflow-policy/card-context.md`). Never implement on the base branch. Do **not** MCP-fetch the Branch form.

### 3. Plan (Plan mode)

`SwitchMode` → **plan**. Investigate read-only. `CreatePlan` (or ignored local dir — not a product doc). Include: objective, AC, codebase findings, interference, test gaps (private e2e root per **Private E2E** in `workflow-policy/host.md`), ordered checklist, risks, **Issues encountered during development**. Front/API cards also: means, request/perf impacts, screens+why, foreseen problems (plan/chat only — not card content).

**Stop.** Do not code until the user sends `next` (or explicitly waives controlled mode).

### 4. Implement

Default: one checklist item per `next`. Mark complete only after that item’s verification. Update the plan/issues log. On new scope/risk, stop and adjust the plan before continuing.

Quality (short): smallest correct change; no unrelated refactors; `pt-br.json` only (no `en.json`); tests for behavior; UX contraste/feedback/comportamento when UI touched; gradual JS→TS and Options→Composition when blast radius fits (track reasons for evidence).

Private Vitest (`olie-front-tests` `unit/`): **Host-card unit tests** via `worktree/git/bin/workvm-host-card-front-unit` (**Commands** in `workflow-policy/frontend-testing.md`). Docker `node:22` + npm. Do not run `yarn`, `npm`, or `vitest` on the host.

Verification runs the official wrappers and keeps their worker defaults (**Commands** in `workflow-policy/frontend-testing.md`; **Agent test workers** in `workflow-policy/host.md`). Pest: `workvm-host-card-pest` (`min(nproc, 31)`). Playwright: `docker exec` no container `olie-e2e`, sem `--workers` e sem `E2E_WORKERS` — vale o env do container (**12**). Mutation do manager: `min(nproc-1, 22)` e sandbox mem **15g**. Coverage: `nproc-1`, sem teto. Do not lower `--processes`, `--workers`, or `E2E_WORKERS`. Override only when the user asks for serial or to diagnose a flake.

**Generate, do not format or typecheck.** This pass writes code and the tests that prove it. Do not run Pint, Prettier, php-cs-fixer, `eslint --fix`, or any other formatter. Do not run PHPStan, `vue-tsc`, `tsc`, or any other type checker — not on the files just written, not “to be sure”. The style commit belongs to manager **Finalize** (**Formatting** in `workflow-policy/host.md`). Do not make that commit here.

reCAPTCHA local bypass: **Temporary E2E CAPTCHA** in `workflow-policy/host.md` (or Cursor rule) — env only.

### 5. Done

Checklist complete + report (files, tests, open issues).

**Caderno — Como validar em produção (required):** write **only** `olie/cards/{{ code }}/finalize-notebook-como-validar.json` (no MCP notebook tools). Shape: `{"version":1,"name":"Como validar em produção","markdown":"…"}` with **3–7** steps a production reviewer can run on **gui1** (what to prove, expected result; optional setup hints — funnel/automation shape). The reviewer creates the scenario on gui1; do not assume a ready-made path exists. No passwords, no `*.olie.localhost`, no private e2e/host jargon (`workflow-policy/card-context.md`). **Manager Finalize** creates/updates the Caderno page from that file (`ARTIFACT.md`).

**Finalize docs answers (required, written on Typecheck `i run`):** do **not** write this at the end of implementation. When the user sends `i run` after manager **Typecheck** is green and **Tests** is also `pass`/`empty` (`typecheck.md`), write `olie/cards/DOP-1291/pre-qa-docs.json` so manager **Finalize** can POST the QA/CR docs form. Manager **Finalize** refuses to run without this file. That same `i run` continues into `finalize.md` Phase A automatically. Decide from the change set:

| Field id | Question | Value |
| --- | ---: | --- |
| `4163` | Precisa atualizar a documentação do api-main no Postman? | `"Sim"` or `"Não"` |
| `4164` | Adicione informações sobre o que precisa ser atualizado | Non-empty markdown when `4163` is Sim; omit or `null` when Não |

```json
{
  "version": 1,
  "code": "DOP-1291",
  "form_id": 762,
  "funnel_step": "QA/CR",
  "answers": [
    {"id": 4163, "answer": "Não"},
    {"id": 4164, "answer": null}
  ]
}
```

(`funnel_step` = catalog name; Finalize maps via `workflow-policy/funnel-dev-olie-principal.md`. Substitute `DOP-1291` with the real card code in the file on disk.)

Do **not** call `set-form-answers-tool` here — only the file. **Do not** commit/push/PR at end of implementation — next is `implementation-validation.md` (`next prompt`). Evidence table is finalize’s job (`workflow-policy/evidence.md`).
