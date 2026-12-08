# Finalize

Close the stage just finished for card `{{ code }}` and move it to the next one. Do every step that move needs (forms, PRs, checklist, approvals). If the stage is not ready, stop and name what is missing — do not move.

Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` — treat it as a signal that **this prompt needs updating**. MCP auth: `tools.md`. **Do not** `@` ledgers / whole `workflow-policy/` tree. Re-run budget: `gates.md`.

## Which exit

Read the current step from the Card Spec dump (`olie/cards/{{ code }}/project.md`). Dump stale → `get-project-details-tool`. Stage names: `workflow-policy/funnel-dev-olie-principal.md`.

| Leaving | Ready when | Next |
| --- | --- | --- |
| Implementation or correction ('Em progresso' / 'Corrigir') | `implementation-validation.md` Ready; backend gates pass/empty/skipped when `api-main` changed; Tests pass/empty | 'QA/CR' |
| Colleague review ('QA/CR'), core Pass | gates pass/empty/skipped (or user skipped) | 'Validação' |
| Colleague review, core Fail | findings already on the card | 'Corrigir' |
| Production review Pass | gui1 verdict is Pass | 'Concluído' |
| Production review Fail | verdict is Fail | 'Corrigir' |

Reviewer-fix (core Pass, a test gate still open), Blocked, or any other stage → **stop**. Do not move. Do not approve PRs.

## Author → 'QA/CR'

**Same exit for `implementation.md` and `correction.md`.** Card on 'Em progresso' or 'Corrigir' → `handoff=author`. Shared mechanical contract with colleague Pass: dirty clones need `finalize-commits.json`, product commit, then Format as its own commit, then push tip — destination here is 'QA/CR' (and PR create/edit), not 'Validação'.

You judge Phase A (UX/code/docs) and Phase B (artifact + Decisões/Evidência). Manager **Finalize** owns commit, Format, push, `gh pr`, checklist, docs form, and the move. Contract: `~/git/lib/pre_qa/ARTIFACT.md`. The menu label is **Finalize**; the artifact directory is still `pre-qa/`.

**Auto-entry:** after Typecheck `i run` with Tests + Typecheck green, `typecheck.md` already continues here into Phase A — do not ask for another paste.

1. Phase A — state **`docs: sim|nao`**. Card Spec when present. Report UX/code (feedback, no dup submit, no stray console/debug, enums, dialog sizing, `useLocalStorage`, no unrelated layout). Smoke: Tests and Typecheck artifacts are `pass` or `empty`. Do not re-run PHPStan, `vue-tsc`, or `tsc`. `yarn lint` in management when changed; no new `en.json` keys. Do not commit product clones and do not run Pint. Ensure `olie/cards/{{ code }}/pre-qa-docs.json` exists (write/refresh if missing — **Finalize docs answers** in `implementation.md`). Write `olie/cards/{{ code }}/finalize-commits.json` with one conventional commit message per dirty clone (`feat|fix|…(scope)?: subject` + blank line + why). Keys are directory names (`api-main`, `olie-fronts`, `backoffice`, `landing`, `websocket`). **api-main** CaptainHook `scopeCase: lower` → scope is **one** `[a-z]+` word only (`funnels`, `channels`, `notifications`) — **no** hyphens (`project-funnel`), underscores, or camelCase; mirror recent `git log` scopes. Fronts: no trailing `.` on the subject (`subject-full-stop`). If Finalize `commits[]` shows `Invalid Commit Message` / `needs_work`, fix the JSON and ask the user to re-run — do not hand-commit. Hand to the user — do **not** `git commit` / `gh pr create` / checklist / move.
2. **Close Phase A with an explicit line** (pt-BR or EN, but unmistakable):
   - Ready → **`Pode rodar o script Finalize`** (manager **Finalize**). Do not wait for them to ask “quando posso rodar”.
   - Not ready → **`Ainda não rode o Finalize`** + the blockers (missing docs JSON, Tests/Typecheck not green, dirty unrelated work, etc.).
3. User runs manager **Finalize**. The script reads that file, commits, runs Format as its own commit, pushes the tip, creates a pull request only when none is open (otherwise edits the open one), fills GitHub **assignees** (fallback `@me`) and **reviewers** (`WORKVM_PR_REVIEWERS` or `~/.config/workvm/pr-defaults.json`), toggles **Pull Request criado** only when it created one, ensures a board **assignee** when missing (Em progresso filter 8663), and moves to 'QA/CR'. Docs answers are `olie/cards/{{ code }}/pre-qa-docs.json`.
4. Phase B — read `~/.local/share/project-card-manager/pre-qa/olie/<code-lower>/latest.json`. `blocked` / `needs_work` / `error` → fix `agent_actions`; user re-runs **Finalize**. Apply `pass`: confirm move/checklist/PRs; on return from Corrigir → Resolve + audit (`card-context.md`); for each thread Resolved and each review covered by the audit, set `- local: resolvido` in `prs.md` and the same id in `prs-status.json` if correction left it `aberto`; Decisões then Evidência (`evidence.md`). Report repos, lint, PR URLs, docs, stage.

| Chat | Do |
| --- | --- |
| Typecheck `i run` (green) / `next prompt` / `finalize` | Phase A → say when they may run the Finalize **script** |
| (Finalize ran / artifact pasted) | Phase B |
| `try again` | Re-read `latest.json` after re-run |

## Colleague → 'Validação' or 'Corrigir'

The review prompt writes `olie/cards/{{ code }}/review-outcome.json` (`{"version":1,"result":"pass"|"fail"|"reviewer-fix"}`). When Pass leaves dirty product clones, also write `olie/cards/{{ code }}/finalize-commits.json` (same shape as author handoff — one conventional message per dirty directory; **api-main** scope = one `[a-z]+` word).

The user runs manager **Finalize**. On `pass`: the script commits dirty clones, runs Format as its own commit, pushes the tip so open PRs update, sets **Revisor** to the authenticated user when empty (Olie filter 8665), then moves to 'Validação'. On `fail`: sets Revisor if needed + move-only to 'Corrigir' (no commit/Format). `reviewer-fix` stays on 'QA/CR'.

After the artifact: on Pass, approve the card PRs and post evidence. On Fail, post evidence. Do not move again.

## Production → 'Concluído' or 'Corrigir'

The production review writes the same file with `pass` or `fail` (`blocked` does not get a pass/fail file). The user runs **Finalize**. The script moves `pass` → 'Concluído' and `fail` → 'Corrigir'.

After a pass artifact, `workvm-host-card destroy` and `docker compose -f ~/git/olie/docker-compose.yml down`. Commit/push new `olie/cards/{CODE}/` analyses before destroy. Do not move again.

Name the destination in any confirm UI. Incoming restrictions: fill the form, then retry the move once (`workflow-policy/board.md`).
