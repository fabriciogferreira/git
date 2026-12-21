# Locav Workflow Policy — Gates & chat commands

Load for re-run budget, change-set, colleague outcome, develop chat commands.

Index: `~/git/locav/prompts/workflow-policy.md`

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

Do not edit company `tests/Pest.php`. Sandbox may use `PEST_TIA_LOCALLY=1`. Regression (`workvm-host-card-pest` Locav sandbox / Olie host-card Pest) forces TIA off / no `--ci` on artisan. Locav: never `agent-docker --container app` or login `locav-backend` (**Pest / artisan** in `host.md`).

## Backend change-set

Trust manager Gap/Coverage/Mutation artifacts (`app_files[]` / `tests[]`). Do not re-derive git recipes when a fresh seed exists. Empty `develop...HEAD` alone ≠ “no backend” if the card says LocavApi changed — re-run the manager gate.

## Colleague review outcome

Coordinator order (`colleague-review.md`):

1. **Core** (`colleague-review-core.md`) — product pass/fail + findings with class  
2. **Gap** (`LocavApi` and/or `locav-front`, obrigatório) — manager seed; **Tests to add** / none  
3. **Classify** — each finding: `tests_only` | `simple_fix` | `product_change` (doubt → `product_change`; Core Fail ⇒ at least one `product_change`)  
4. **Branch** — Corrigir (author) **or** Reviewer (`tests_only` / `simple_fix` only)  
5. **Coverage / Mutation / Tests / Typecheck** — manager measure only (agent never measures). **Both** branches orchestrate the sweep: Corrigir **collects** gate debt into the handoff packet (no product/`tests_only` edits); Reviewer **closes** gaps via `next coverage` / …  

`finalize` applies the outcome (author → 'QA/CR', colleague Pass → 'Validação', production Pass → 'Concluído'). The review paste does not move.

**Corrigir** (`result: fail`) when Core Fail **or** any `product_change`. Revisor does **not** ship product fixes and does **not** implement `tests_only` here. **Before** `fail` / Finalize: orchestrate Gap (if needed) → Coverage → Mutation → Tests → Typecheck (front-only: Gap → Tests → Typecheck); fold artifact `needs_work` / Gap into **Testes esperados** + scoreboard — one Corrigir round with product **and** gate debt (`colleague-review.md` §3a). User may skip a gate (`skipped (user)`). Exit = files + scoreboard + **`Pode rodar o script Finalize`** — script posts Evidência / moves; do **not** say “rode Finalize”.  

**Reviewer-fix** (`result: reviewer-fix`): Core Pass, only `tests_only` / `simple_fix` (or none), and gap/coverage/mutation/tests still open after the reviewer stops — stay QA/CR; no bounce for gate-only debt. Revisor may commit tests/simple fixes on that branch (`colleague-review.md` §3b).  

**Pass** (`result: pass`): Core Pass and test gates clean/skipped (Reviewer branch finished, or nothing to fix). Approve PRs in `finalize.md` after manager **Finalize** has moved the card. Do not move here.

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
| `add` | Implement gap **Tests to add** only. Durante colleague review, o revisor (não autor) só commita `tests_only` (e `simple_fix` no branch elegível) — nunca `product_change` (`colleague-review.md`). |
| `to correct` | Fix validation / Tests failures list only. |
| `open locav CODE` | `workvm-host-card open` (CODE required for funnel). |
| `add front` / `add back` | `workvm-host-card add --group …` |
| `finalize` | Close the current stage and move to the next (`finalize.md`). |
| `i run` | After the gate you just measured: read that artifact. After **Typecheck** green (+ Tests green), auto-run `finalize.md` Phase A and say when they may run the **Finalize** script — do not wait for “rode o finalize prompt”. |
| `colleague review CODE` / `run prompt NAME CODE` | Load template; substitute CODE **in memory**; never write the file. |
| `resolva` / `documente` / `resolva permanentemente` | After prompt-health stop (`stop-on-broken-tooling`). `resolva` = no meta writes; `documente` / `resolva permanentemente` = workspace `git/` only, never bare `~/git`. |

**Do not** `@`-attach ledgers or the whole `workflow-policy/` tree — Read **one** module path when needed.
