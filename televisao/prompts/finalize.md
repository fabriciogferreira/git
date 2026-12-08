# Finalize

Close the stage just finished for card `{{ code }}` and move it to the next one. Do every step that move needs (forms, PRs, approvals). If the stage is not ready, stop and name what is missing — do not move.

Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` — treat it as a signal that **this prompt needs updating**. MCP auth: `tools.md`. **Do not** `@` ledgers / whole `workflow-policy/` tree. Re-run budget: `gates.md`.

## Which exit

Read the current step from the Card Spec dump (`televisao/cards/{{ code }}/project.md`). Dump stale → `get-project-details-tool`. Resolve stage names live via MCP (`Dev - Tele.Visão`); do not hard-code funnel ids.

| Leaving | Ready when | Next |
| --- | --- | --- |
| Implementation or correction ('Em andamento' / 'Corrigir') | `implementation-validation.md` Ready; backend gates pass/empty/skipped when `televisao-api` changed; Tests pass/empty | 'QA/CR' |
| Colleague review ('QA/CR'), core Pass | gates pass/empty/skipped (or user skipped) | 'Validação' |
| Colleague review, core Fail | findings already on the card | 'Corrigir' |
| Production review Pass | production verdict is Pass | 'Concluído' |
| Production review Fail | verdict is Fail | 'Corrigir' |

Reviewer-fix (core Pass, a test gate still open), Blocked, or any other stage → **stop**. Do not move. Do not approve PRs.

## Author → 'QA/CR'

**Same exit for `implementation.md` and `correction.md`.** Card on 'Em andamento' or 'Corrigir' → `handoff=author`. Dirty clones need `finalize-commits.json` + `pr-bodies.json`, product commit, then Format as its own commit, then push tip — destination 'QA/CR'.

You judge Phase A (UX/code/Scribe) and Phase B (artifact + Decisões/Evidência). Manager **Finalize** owns commit, Format (PHP CS Fixer), push, `gh pr`, form fields, and the move. Contract: `~/git/lib/pre_qa/ARTIFACT.md`. The menu label is **Finalize**; the artifact directory is still `pre-qa/`.

**Auto-entry:** after Typecheck `i run` with Tests + Typecheck green, `typecheck.md` already continues here into Phase A — do not ask for another paste.

1. Phase A — Card Spec when present. Report UX/code. Private Playwright results stay in chat only. Scribe: regenerate if API contract annotations changed (**Scribe** in `host.md`) — dedicated commit message when required. Smoke: Tests and Typecheck artifacts are `pass` or `empty`. Do not re-run Pest, PHPStan, Biome, or PHP CS Fixer. Do not commit product clones. Write `televisao/cards/{{ code }}/finalize-commits.json` with one conventional commit message per dirty clone. Keys: `televisao-api`, `televisao-front`, `televisao-meet-front`, `televisao-meet-core`. Write `televisao/cards/{{ code }}/pr-bodies.json` with filled `.github/pull_request_template.md` per clone that needs a new PR (keep headings; missing template → stop). Meet repos without a matching form field are skipped by Finalize. Hand to the user — do **not** `git commit` / `gh pr create` / move.
2. **Close Phase A with an explicit line**:
   - Ready → **`Pode rodar o script Finalize`** (manager **Finalize**).
   - Not ready → **`Ainda não rode o Finalize`** + blockers.
3. User runs manager **Finalize**. The script commits, runs Format as its own commit, pushes, creates a PR only when none is open, fills **Pull Request (front)** / **Pull Request (back)** when present, and moves to 'QA/CR'.
4. Phase B — read `~/.local/share/project-card-manager/pre-qa/televisao/<code-lower>/latest.json`. `blocked` / `needs_work` / `error` → fix `agent_actions`; user re-runs **Finalize**. Apply `pass`: confirm move/PRs; on return from Corrigir → Resolve + audit (`card-context.md`); Decisões then Evidência (`evidence.md`). Report repos, Scribe, PR URLs, stage.

| Chat | Do |
| --- | --- |
| Typecheck `i run` (green) / `next prompt` / `finalize` | Phase A → say when they may run the Finalize **script** |
| (Finalize ran / artifact pasted) | Phase B |
| `try again` | Re-read `latest.json` after re-run |

## Colleague → 'Validação' or 'Corrigir'

The review prompt writes `televisao/cards/{{ code }}/review-outcome.json` (`{"version":1,"result":"pass"|"fail"|"reviewer-fix"}`). When Pass leaves dirty product clones, also write `finalize-commits.json` (same shape as author handoff).

The user runs manager **Finalize**. On `pass`: commit + Format + push → 'Validação'. On `fail`: move-only to 'Corrigir'. `reviewer-fix` stays on 'QA/CR'.

After the artifact: on Pass, approve the card PRs and post evidence. On Fail, post evidence. Do not move again.

## Production → 'Concluído' or 'Corrigir'

The production review writes the same file with `pass` or `fail` (`blocked` does not get a pass/fail file). The user runs **Finalize**. The script moves `pass` → 'Concluído' and `fail` → 'Corrigir'.

After a pass artifact, `workvm-host-card destroy` when appropriate. Commit/push new `televisao/cards/{CODE}/` analyses before destroy. Do not move again.

Name the destination in any confirm UI. Incoming restrictions: fill the form, then retry the move once (`workflow-policy/board.md`).
