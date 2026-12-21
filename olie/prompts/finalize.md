# Finalize

Close the stage just finished for card `{{ code }}` and move it to the next one. Do every step that move needs (forms, PRs, checklist, approvals). If the stage is not ready, stop and name what is missing — do not move.

Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` — treat it as a signal that **this prompt needs updating**. MCP auth: `tools.md`. **Do not** `@` ledgers / whole `workflow-policy/` tree. Re-run budget: `gates.md`.

## Which exit

Read the current step from the Card Spec dump (`olie/cards/{{ code }}/project.md`). Dump stale → `get-project-details-tool`. Stage names: `workflow-policy/funnel-dev-olie-principal.md`.

| Leaving | Ready when | Next |
| --- | --- | --- |
| Implementation or correction ('Em progresso' / 'Corrigir') | `implementation-validation.md` Ready; Gap pass/empty/skipped when any product/test repo changed; Coverage/Mutation pass/empty/skipped when `api-main` changed; Tests pass/empty | 'QA/CR' |
| Colleague review ('QA/CR'), core Pass | gates pass/empty/skipped (or user skipped) | 'Validação' |
| Colleague review, core Fail | findings already on the card | 'Corrigir' |
| Production review Pass | gui1 verdict is Pass | 'Concluído' |
| Production review Fail | verdict is Fail | 'Corrigir' |

Reviewer-fix (core Pass, a test gate still open), Blocked, or any other stage → **stop**. Do not move. Do not approve PRs.

## Author → 'QA/CR'

**Same exit for `implementation.md` and `correction.md`.** Card on 'Em progresso' or 'Corrigir' → `handoff=author`. Shared mechanical contract with colleague Pass: dirty clones need `finalize-commits.json`, product commit, then Format as its own commit, then push tip — destination here is 'QA/CR' (and PR create/edit), not 'Validação'. Dirty **private** front suite (`olie-front-tests`) also needs a conventional message in that JSON; Finalize commits + pushes it (no company PR).

You judge Phase A (UX/code/docs + **text files only**). Phase B only **confirms** the artifact. Manager **Finalize** owns commit, Format, push, `gh pr`, checklist, docs form, Resolve, audit, Decisões/Evidência post, and the move. Contract: `~/git/lib/pre_qa/ARTIFACT.md`. The menu label is **Finalize**; the artifact directory is still `pre-qa/`.

**Auto-entry:** after Typecheck `i run` with Tests + Typecheck green, `typecheck.md` already continues here into Phase A — do not ask for another paste.

1. Phase A — state **`docs: sim|nao`**. Card Spec when present. Report UX/code in chat. Smoke: Tests and Typecheck artifacts are `pass` or `empty`. Do not re-run PHPStan, `vue-tsc`, or `tsc`. `yarn lint` in management when changed; no new `en.json` keys. Do not commit product clones (nor the private suite) and do not run Pint. **Do not** Resolve / `gh pr comment` / `set-form-answers` / `save-media` / notebook create-edit MCP on handoff. Ensure `olie/cards/{{ code }}/pre-qa-docs.json` exists. Write `finalize-commits.json` for every dirty clone — product **and** `olie-front-tests` when that suite is dirty (api-main scope = one `[a-z]+` word; prefer `{"message":"…","paths":[…]}` so Finalize does not `git add -A` leftover fixtures/snapshots), plus **`finalize-evidence.md` (obrigatório — sem ele o script aborta antes de commit/push/move)**, **`finalize-notebook-como-validar.json`** (Caderno page text), optional `finalize-decisions.md` / `finalize-audit.json` (Corrigir). Never cite the private suite on company PR bodies / Caderno / card. If Finalize `commits[]` shows `Invalid Commit Message` / `needs_work`, fix the JSON and ask the user to re-run — do not hand-commit.
2. **Close Phase A with an explicit line** (pt-BR or EN, but unmistakable):
   - Ready → **`Pode rodar o script Finalize`** (manager **Finalize**). Do not wait for them to ask “quando posso rodar”. Only after docs + evidence (+ commits JSON if dirty) exist.
   - Not ready → **`Ainda não rode o Finalize`** + the blockers (missing docs/evidence JSON, Tests/Typecheck not green, dirty unrelated work, etc.).
3. User runs manager **Finalize**. The script commits, Format, push, PR, checklist, docs form, media/audit/Resolve (Corrigir), assignee, move to 'QA/CR'.
4. Phase B — read `~/.local/share/project-card-manager/pre-qa/olie/<code-lower>/latest.json`. `blocked` / `needs_work` / `error` → fix text files / `agent_actions`; user re-runs **Finalize**. Apply `pass`: confirm move/checklist/PRs/`media`/`resolve`; sync `local: resolvido` in `prs.md` / `prs-status.json` if still `aberto` — **do not** re-drive Resolve/`save-media`. Report repos, lint, PR URLs, docs, stage.

| Chat | Do |
| --- | --- |
| Typecheck `i run` (green) / `next prompt` / `finalize` | Phase A → say when they may run the Finalize **script** |
| (Finalize ran / artifact pasted) | Phase B |
| `try again` | Re-read `latest.json` after re-run |

## Colleague → 'Validação' or 'Corrigir'

The review prompt writes under `olie/cards/{{ code }}/`:
- `review-outcome.json` (`{"version":1,"result":"pass"|"fail"|"reviewer-fix"}`)
- `finalize-evidence.md` (obrigatório em Pass/Fail — `evidence.md`; agent **does not** `save-media`)
- `finalize-commits.json` when Pass leaves dirty product clones (same shape as author — one conventional message per dirty directory; **api-main** scope = one `[a-z]+` word)

After the files exist, the review paste ends with **`Pode rodar o script Finalize`** (do not say “rode o menu”). The **script** on `pass`: commit dirty clones, Format as its own commit, push tip, `gh pr review --approve` on each open card-branch PR, post Evidência, set **Revisor** when empty (filter 8665), → 'Validação'. On `fail`: post Evidência + set Revisor if needed + move-only to 'Corrigir' (no approve). `reviewer-fix` stays on 'QA/CR'. Phase B confirms the artifact — **do not** `gh pr review` and **do not** re-drive `save-media`.

After the artifact: confirm `approvals` in `latest.json`. Do not approve PRs yourself. Do not move again.

## Production → 'Concluído' or 'Corrigir'

The production review writes the same file with `pass` or `fail` (`blocked` does not get a pass/fail file). The user runs **Finalize**. The script moves `pass` → 'Concluído' and `fail` → 'Corrigir'.

After a pass artifact: commit/push new `olie/cards/{CODE}/` analyses if needed. Leave the host-card in place. Login `purge-done` destroys Concluído cards later. Do **not** run destroy yourself. Do not move again.

Name the destination in any confirm UI. Incoming restrictions: fill the form, then retry the move once (`workflow-policy/board.md`).
