# Finalize

Close the stage just finished for card `{{ code }}` and move it to the next one. Do every step that move needs (forms, PRs, checklist, approvals). If the stage is not ready, stop and name what is missing — do not move.

Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` — treat it as a signal that **this prompt needs updating**. MCP auth: `tools.md`. **Do not** `@` ledgers / whole `workflow-policy/` tree. Re-run budget: `gates.md`.

## Which exit

Read the current step from the Card Spec dump (`olie/cards/{{ code }}/project.md`). Dump stale → `get-project-details-tool`. Stage names: `workflow-policy/funnel-dev-olie-principal.md`.

| Leaving | Ready when | Next |
| --- | --- | --- |
| Implementation or correction (`in-progress`) | `implementation-validation.md` Ready; backend gates pass/empty/skipped when `api-main` changed; Tests pass/empty | 'QA/CR' |
| Colleague review ('QA/CR'), core Pass | gates pass/empty/skipped (or user skipped) | 'Validação' |
| Colleague review, core Fail | findings already on the card | 'Corrigir' |
| Production review Pass | gui1 verdict is Pass | 'Concluído' |
| Production review Fail | verdict is Fail | 'Corrigir' |

Reviewer-fix (core Pass, a test gate still open), Blocked, or any other stage → **stop**. Do not move. Do not approve PRs.

## Author → 'QA/CR'

You judge Phase A (UX/code/docs) and Phase B (artifact + Decisões/Evidência). Manager **Finalize** owns `gh pr`, checklist, docs form, and the move. Contract: `~/git/lib/pre_qa/ARTIFACT.md`. The menu label is **Finalize**; the artifact directory is still `pre-qa/`.

1. Phase A — state **`docs: sim|nao`**. Card Spec when present. Report UX/code (feedback, no dup submit, no stray console/debug, enums, dialog sizing, `useLocalStorage`, no unrelated layout). Smoke: Tests and Typecheck artifacts are `pass` or `empty`. Do not re-run PHPStan, `vue-tsc`, or `tsc`. `yarn lint` in management when changed; no new `en.json` keys. Do not run Pint or any formatter on your own; if you think one is needed, ask the user in chat and wait for the answer — manager **Format** makes the style commit (**Formatting** in `workflow-policy/host.md`). Commit/push dirty meta (`olie/cards/`, e2e); the script does not. Hand to the user — do **not** `gh pr create` / checklist / move unless asked to bypass.
2. User runs manager **Finalize** → Apply (`WORKVM_PR_ASSIGNEE` / `REVIEWERS` / `GITHUB_LOGIN_MAP` — ARTIFACT). Docs answers are `olie/cards/{{ code }}/pre-qa-docs.json` (written on `i run` after Tests and Typecheck).
3. Phase B — read `~/.local/share/project-card-manager/pre-qa/olie/<code-lower>/latest.json`. `blocked` / `needs_work` / `error` → fix `agent_actions`; user re-runs **Finalize**. Apply `pass`: confirm move/checklist/PRs; on return from Corrigir → Resolve + audit (`card-context.md`); for each thread Resolved and each review covered by the audit, set `- local: resolvido` in `prs.md` and the same id in `prs-status.json` if correction left it `aberto`; Decisões then Evidência (`evidence.md`). Report repos, lint, PR URLs, docs, stage.

| Chat | Do |
| --- | --- |
| (Finalize ran / artifact pasted) | Phase B |
| `try again` | Re-read `latest.json` after re-run |

## Colleague → 'Validação' or 'Corrigir'

The review prompt only scored. This paste applies it.

- **Pass:** approve the card PRs, answer incoming forms on 'Validação', `move-project-to-funnel-step-tool`, verify the stage.
- **Core Fail:** move to 'Corrigir'. Do not approve PRs.
- **Reviewer-fix:** stop. Stay on 'QA/CR'.

## Production → 'Concluído' or 'Corrigir'

- **Pass:** answer incoming forms on 'Concluído', move, verify. Then `workvm-host-card destroy` and `docker compose -f ~/git/olie/docker-compose.yml down`. Commit/push new `olie/cards/{CODE}/` analyses before destroy.
- **Fail:** move to 'Corrigir'. No destroy.
- **Blocked:** stop. No move, no destroy.

Name the destination in any confirm UI. Incoming restrictions: fill the form, then retry the move once (`workflow-policy/board.md`).
