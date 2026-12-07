# Olie Workflow Policy — Gates & chat commands

Load for re-run budget, change-set, colleague outcome, develop chat commands.

Index: `~/git/olie/prompts/workflow-policy.md`

## Expensive re-run budget

Do not repeat an expensive step when nothing material changed in this chat.

| Step | Re-run only when |
| --- | --- |
| mutate / coverage measure | Blob/`sha:` changed, tooling fixed, or ≤1 re-measure after real assert change |
| Tests (full) | Fix after red suite, or `try again` after that fix |
| Gap / validation | Diff/requirements changed, or `try again` after `add` / `to correct` |
| Colleague gates | User asks to retry a failed gate — not green ones “to confirm” |
| Finalize / production smoke | Code, PR, or deploy changed |
| Correction verify | Only what this correction changed |

`try again` = after a real change/unblock — not the same measurement twice.

## Pest TIA (meta only)

Do not edit company `tests/Pest.php`. Sandbox may use `PEST_TIA_LOCALLY=1`. Regression (`workvm-host-card-pest`) forces TIA off / no `--ci` on artisan.

## Backend change-set

Trust manager Gap/Coverage/Mutation artifacts (`app_files[]` / `tests[]`). Do not re-derive git recipes when a fresh seed exists. Empty `develop...HEAD` alone ≠ “no backend” if the card says api-main changed — re-run the manager gate.

## Colleague review outcome

Wait for every applicable gate, in this order:

1. **Core** (`colleague-review-core.md`) — product pass/fail  
2. **Gap** (backend, obrigatório) — manager seed; revisor registra `Tests to add` como finding  
3. **Coverage** (backend) — manager measure  
4. **Mutation** (backend) — manager measure  
5. **Tests** (suite completa) — manager measure  

`finalize` applies the outcome (author → 'QA/CR', colleague Pass → 'Validação', production Pass → 'Concluído'). The review paste does not move.

**Corrigir** only if core (or non-test) failed after all gates finished.  
**Reviewer-fix:** core Pass + gap/mutation/coverage/tests open → stay QA/CR; revisor pode commitar só testes ou correções simples (`colleague-review.md`); no bounce for those alone.  
**Pass:** record Pass when core Pass and test gates clean/skipped. Approve PRs in `finalize.md` after manager **Finalize** has moved the card. Do not move here.

**Bounce:** classify from Card Spec `media.md` system logs (+ forms). Production return prioritizes post-deploy evidence over local happy path. Scoreboard: `bounce=yes/no`.

**Author reproduce-handoff (HARD RULE):** a comment like “não consegui reproduzir”, “não reproduzi”, “vou deixar em QA/CR pra você tentar”, “dá uma olhada pra ver se consegue reproduzir”, or “could not reproduce” is a **handoff to the reviewer**, never clearance. Force `bounce=yes`, quote the comment, and try the bounce scenario. Ignoring it and passing is a failed review. Local miss does not override unrebutted post-deploy media that still shows the defect.

**Refuse Pass** when `bounce=yes` (or handoff present) and the packet lacks the triad: (1) quoted handoff or “none”, (2) bounce scenario tried, (3) each post-deploy media id disposed (reproduced / could not reproduce / newer fix landed). Missing triad → back to core as Fail; do not move to Validação. Scoreboard: `Author reproduce-handoff: yes/no`.

Workers never move the funnel. The coordinator records the outcome; `finalize.md` applies the move.

## Chat commands

| Command | Meaning |
| --- | --- |
| `next prompt` | Run the next recommended prompt. Refuse if Coverage/Mutation/Tests `latest.json` is `needs_work` while backend changed. |
| `next mutation` / `correct mutations` | User runs manager Mutation; agent reads artifact / implements gaps. |
| `next coverage` / `correct coverages` | User runs manager Coverage; agent reads artifact / implements gaps. |
| `try again` | Resume current prompt after unblock. |
| `add` | Implement gap **Tests to add** only. Durante colleague review, o revisor (não autor) só commita testes (`colleague-review.md`). |
| `to correct` | Fix validation / Tests failures list only. |
| `open olie CODE` | `workvm-host-card open` (CODE required for funnel). |
| `add front` / `add back` | `workvm-host-card add --group …` |
| `finalize` | Close the current stage and move to the next (`finalize.md`). |
| `finish card` | destroy card + main `docker compose down` (local only). |
| `colleague review CODE` / `run prompt NAME CODE` | Load template; substitute CODE **in memory**; never write the file. |
| `resolva` / `documente` / `resolva permanentemente` | After prompt-health stop (`stop-on-broken-tooling`). `resolva` = no meta writes; `documente` / `resolva permanentemente` = workspace `git/` only, never bare `~/git`. |

**Do not** `@`-attach ledgers or the whole `workflow-policy/` tree — Read **one** module path when needed.
