# Locav Workflow Policy — Gates & chat commands

Load for re-run budget, change-set, colleague outcome, develop chat commands.

Index: `~/git/locav/prompts/workflow-policy.md`

## Expensive re-run budget

Do not repeat an expensive step when nothing material changed.

| Step | Re-run only when |
| --- | --- |
| mutate / coverage | Blob/`sha:` changed, tooling fixed, or ≤1 re-measure after assert change |
| Full Pest (`pest-parallel`) | Fix after red, or `try again` after that fix (always `--ci`) |
| Gap / validation | Diff/requirements changed, or `try again` after `add` / `to correct` |
| Colleague gates | User retries a failed gate |
| Pre-QA / production | Code, PR, or deploy changed |
| Correction verify | Only what this correction changed |

## Pest TIA (meta only)

Do not edit company `tests/Pest.php`. Sandbox may use `PEST_TIA_LOCALLY=1`. Regression always `--ci`.

## Backend change-set

Prefer dump/PRs + gap seed. Empty `base...HEAD` alone ≠ no backend when the card says `LocavApi` changed — use dirty + merge-parent / `--grep=<CODE>` recipe (same spirit as Olie).

## Colleague review outcome

Wait for: colleague review → gap (API and/or front) → coverage/mutation when `LocavApi` → then Pass/Corrigir/reviewer-fix.

Own-card: gap → coverage → mutation → `pest-parallel.md` → `pre-qa.md`. Default drain: `correct coverages` / `correct mutations`; `next *` is one-file opt-in.

**Corrigir** only for product/core fail after gates finished. **Reviewer-fix:** personal gates open → stay QA/CR. **Pass:** approve PRs in `pre-qa.md` after manager **Finalize** has moved the card. Write `locav/cards/<CODE>/review-outcome.json` (`{"version":1,"result":"pass"|"fail"|"reviewer-fix"}`) and do not move here.

## Chat commands

| Command | Meaning |
| --- | --- |
| `next prompt` | Run next recommended prompt; refuse while coverage/mutation ledger/stack incomplete for touched API |
| `next mutation` / `correct mutations` | Mutation stack (`mutation-testing.md`) |
| `next coverage` / `correct coverages` | Coverage stack (`coverage-testing.md`) |
| `try again` / `add` / `to correct` | Same spirit as Olie |
| `open locav CODE` | `workvm-host-card open` |
| `finish card` | destroy + Sail compose down |
| `colleague review CODE` / `run prompt NAME CODE` | Substitute in memory; never write template |
| `resolva` / `documente` / `resolva permanentemente` | Prompt-health: `resolva` = no meta writes; others = workspace `git/` only, never bare `~/git` |

**Do not** `@`-attach ledgers or the whole `workflow-policy/` tree.
