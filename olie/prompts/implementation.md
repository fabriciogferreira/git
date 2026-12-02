# Card Development Workflow

Implement card `{{ code }}`. Read Card Spec → plan → code. Shared policy: open only the module you need (`workflow-policy.md` index). **Do not** `@`-attach ledgers, the whole `workflow-policy/` tree, or unrelated cards — `Read` one path when required.

If tooling fails/stalls: stop, offer `resolva` / `documente` / `resolva permanentemente` (**Tooling failures** in `workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. Exception: `olie-flow-ai` `needsAuth` with desktop authenticated → **MCP auth** (no `mcp_auth`).

### Chat commands

| Command | Do this |
| --- | --- |
| `next` | Next checklist item (controlled mode). |
| `next prompt` | After this paste: run `implementation-validation.md`. |
| `try again` | Resume this prompt from the blocked item. |
| `to correct` | Only after validation **Needs code fixes**. |
| `add` | Only after gap **Tests to add**. |
| `finish card` | Destroy host-card (**Host** in `workflow-policy/host.md`). |

Full table: `workflow-policy/gates.md`.

### 0. Card Spec

Assume host-card already **open** (do not re-`ensure` / do not destroy). Spec at `~/git/olie/cards/{{ code }}/` (`README.md`, `project.md`, `media.md`, `notebook/`). Missing → **stop**; user runs manager **Card Spec**. Do not MCP-rebuild.

Read `project.md`, `media.md`, `notebook/` (from `index.md`). **Deferred decisions** (`workflow-policy/card-context.md`): stop, ask, recommend + why; read parent/children dumps when listed. Media: reuse `olie/cards/{CODE}/{MEDIA_ID}.md` or analyze via skills; never post analysis to card content; no commit in this pass.

### 1. Stage

<<<<<<< HEAD
1. `git pull` the meta-repo if needed, then list media via MCP `get-project-media-tool` with **`filter: "default"`** (required — see **Project media** in `workflow-policy.md`; do not use the tool default `content`).
2. For each image, video, or audio item that belongs to this card and is part of the specification (or is cited by the description):
   - If `~/git/olie/cards/{CARD_CODE}/{MEDIA_ID}.md` exists and is non-empty → **Read** it. Do not re-analyze.
   - If that file is **missing** → analyze now: `olie-project-image-analysis` for images, `olie-project-video-conversion` for video (API first; agent-local fallback when vid2agent is unreachable). Write the `.md` under `~/git/olie/cards/{CARD_CODE}/`.
3. Re-analyze or call vid2agent again **only** when the user asks to redo a specific media id (overwrite that file).
4. Use those analyses in the plan and checklist. Cite the media id when a requirement comes from a screenshot or screencast.
5. **Never** post image, video, or audio analysis to project content (`save-media-tool` or any MCP write of that markdown).
6. After writing **new** analysis files, commit and push them on the meta-repo `~/git` when you finish this media pass (or when the user asks).
=======
MCP move: `not-started` → `in-progress` only (`workflow-policy/board.md`). Already there → continue. Other stage → report and wait. No project execution.
>>>>>>> experiment/host-cards-no-vm

### 2. Git

Per repo the card touches: preserve dirty work; update base (`project.md`); create/checkout the **exact** card branch from the form. Never implement on the base branch.

### 3. Plan (Plan mode)

`SwitchMode` → **plan**. Investigate read-only. `CreatePlan` (or ignored local dir — not a product doc). Include: objective, AC, codebase findings, interference, test gaps (private e2e root per **Private E2E** in `workflow-policy/host.md`), ordered checklist, risks, **Issues encountered during development**. Front/API cards also: means, request/perf impacts, screens+why, foreseen problems (plan/chat only — not card content).

**Stop.** Do not code until the user sends `next` (or explicitly waives controlled mode).

### 4. Implement

Default: one checklist item per `next`. Mark complete only after that item’s verification. Update the plan/issues log. On new scope/risk, stop and adjust the plan before continuing.

Quality (short): smallest correct change; no unrelated refactors; `pt-br.json` only (no `en.json`); tests for behavior; UX contraste/feedback/comportamento when UI touched; gradual JS→TS and Options→Composition when blast radius fits (track reasons for evidence). **No Pint** unless asked (Pre-QA exception — `workflow-policy/host.md` **Formatting**).

reCAPTCHA local bypass: **Temporary E2E CAPTCHA** in `workflow-policy/host.md` (or Cursor rule) — env only.

### 5. Done

Checklist complete + report (files, tests, open issues).

**Pre-QA docs answers (required, written on `i run`):** do **not** write this at the end of implementation. When the user sends `i run` after the last green gate (manager **Tests** `pass`/`empty` — every changed repo green, see `tests-parallel.md`), write `~/git/olie/cards/{{ code }}/pre-qa-docs.json` so manager **Pre-QA** can POST the QA/CR docs form. Manager Pre-QA refuses to run without this file. Decide from the change set:

| Field id | Question | Value |
| --- | ---: | --- |
| `4163` | Precisa atualizar a documentação do api-main no Postman? | `"Sim"` or `"Não"` |
| `4164` | Adicione informações sobre o que precisa ser atualizado | Non-empty markdown when `4163` is Sim; omit or `null` when Não |

```json
{
  "version": 1,
  "code": "{{ code }}",
  "form_id": 762,
  "funnel_step": "QA/CR",
  "answers": [
    {"id": 4163, "answer": "Não"},
    {"id": 4164, "answer": null}
  ]
}
```

(`funnel_step` = catalog name; Pre-QA maps via `workflow-policy/funnel-dev-olie-principal.md`.)

Do **not** call `set-form-answers-tool` here — only the file. **Do not** commit/push/PR — next is `implementation-validation.md` (`next prompt`). Evidence table is Pre-QA’s job (`workflow-policy/evidence.md`).
