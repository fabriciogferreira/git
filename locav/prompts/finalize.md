# Finalize

Close the stage just finished for card `{{ code }}` and move it to the next one. Do every step that move needs (forms, PRs, approvals). If the stage is not ready, stop and name what is missing — do not move.

Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` — treat it as a signal that **this prompt needs updating**. MCP auth: `tools.md`. **Do not** `@` ledgers / whole `workflow-policy/` tree. Re-run budget: `gates.md`.

## Which exit

Read the current step from the Card Spec dump (`locav/cards/{{ code }}/project.md`). Dump stale → `get-project-details-tool`. Resolve stage names live via MCP (Dev – Locav); do not hard-code funnel ids.

| Leaving | Ready when | Next |
| --- | --- | --- |
| Implementation or correction ('Em andamento' / 'Corrigir') | `implementation-validation.md` Ready; Gap pass/empty/skipped when `LocavApi` and/or `locav-front` changed; Coverage/Mutation pass/empty/skipped when `LocavApi` changed; Tests pass/empty | 'QA/CR' |
| Colleague review ('QA/CR'), core Pass | gates pass/empty/skipped (or user skipped) | 'Validação' |
| Colleague review, core Fail | findings already on the card | 'Corrigir' |
| Production review Pass | production verdict is Pass | 'Concluído' |
| Production review Fail | verdict is Fail | 'Corrigir' |

Reviewer-fix (core Pass, a test gate still open), Blocked, or any other stage → **stop**. Do not move. Do not approve PRs.

## Author → 'QA/CR'

**Same exit for `implementation.md` and `correction.md`.** Card on 'Em andamento' or 'Corrigir' → `handoff=author`. Dirty clones need `finalize-commits.json` + `pr-bodies.json`, product commit, then Format as its own commit, then push tip — destination 'QA/CR'.

You judge Phase A (UX/code + **text files only**). Phase B only **confirms** the artifact. Manager **Finalize** owns commit, Format, push, `gh pr`, form fields, Resolve, audit, Decisões/Evidência post, and the move. Contract: `~/git/lib/pre_qa/ARTIFACT.md`. The menu label is **Finalize**; the artifact directory is still `pre-qa/`.

**Auto-entry:** after Typecheck `i run` with Tests + Typecheck green, `typecheck.md` already continues here into Phase A — do not ask for another paste.

1. Phase A — Card Spec when present. Report UX/code in chat. Cypress: author branch owns specs when UI changed. Smoke: Tests and Typecheck artifacts are `pass` or `empty`. Do not re-run Pest, PHPStan, or PHP CS Fixer. Do not commit product clones. **Do not** Resolve / `gh pr comment` / `set-form-answers` / `save-media` / notebook create-edit MCP. Write under `locav/cards/{{ code }}/`: `finalize-commits.json`, `pr-bodies.json` (new PR), `finalize-evidence.md`, `finalize-notebook-como-validar.json` (Caderno page text), optional `finalize-decisions.md` / `finalize-audit.json` (Corrigir). If Finalize `commits[]` shows `Invalid Commit Message` / `needs_work`, fix the JSON and ask the user to re-run — do not hand-commit.
2. **Close Phase A with an explicit line**:
   - Ready → **`Pode rodar o script Finalize`** (manager **Finalize**).
   - Not ready → **`Ainda não rode o Finalize`** + blockers.
3. User runs manager **Finalize**. The script commits, Format, push, PR, forms, media/audit/Resolve (Corrigir), move to 'QA/CR'.
4. Phase B — read `~/.local/share/project-card-manager/pre-qa/locav/<code-lower>/latest.json`. `blocked` / `needs_work` / `error` → fix text files / `agent_actions`; user re-runs **Finalize**. Apply `pass`: confirm move/PRs/`media`/`resolve` — **do not** re-drive Resolve/forms/`save-media`. Report repos, PR URLs, stage.

| Chat | Do |
| --- | --- |
| Typecheck `i run` (green) / `next prompt` / `finalize` | Phase A → say when they may run the Finalize **script** |
| (Finalize ran / artifact pasted) | Phase B |
| `try again` | Re-read `latest.json` after re-run |

## Colleague → 'Validação' or 'Corrigir'

The review prompt writes under `locav/cards/{{ code }}/`:
- `review-outcome.json` (`{"version":1,"result":"pass"|"fail"|"reviewer-fix"}`)
- `finalize-evidence.md` (obrigatório em Pass/Fail — `evidence.md`; agent **does not** `save-media`)
- `finalize-commits.json` when Pass leaves dirty product clones (same shape as author handoff)

After the files exist, the review paste ends with **`Pode rodar o script Finalize`** (do not say “rode o menu”). The **script** on `pass`: commit + Format + push, `gh pr review --approve` on each open card-branch PR, post Evidência, → 'Validação'. On `fail`: post Evidência + move-only to 'Corrigir' (no approve). `reviewer-fix` stays on 'QA/CR'. Phase B confirms the artifact — **do not** `gh pr review` and **do not** re-drive `save-media`.

After the artifact: confirm `approvals` in `latest.json`. Do not approve PRs yourself. Do not move again.

## Production → 'Concluído' or 'Corrigir'

The production review writes the same file with `pass` or `fail` (`blocked` does not get a pass/fail file). The user runs **Finalize**. The script moves `pass` → 'Concluído' and `fail` → 'Corrigir'.

After a pass artifact: commit/push new `locav/cards/{CODE}/` analyses if needed. Leave the host-card in place. Login `purge-done` destroys Concluído cards later. Do **not** run destroy yourself. Do not move again.

Name the destination in any confirm UI. Incoming restrictions: fill the form, then retry the move once (`workflow-policy/board.md`).
