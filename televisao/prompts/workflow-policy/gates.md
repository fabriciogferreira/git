# Televisão Workflow Policy — Gates & chat commands

Load for re-run budget, change-set, colleague outcome, develop chat commands.

Index: `~/git/televisao/prompts/workflow-policy.md`

## Expensive re-run budget

Do not repeat an expensive step when nothing material changed.

| Step | Re-run only when |
| --- | --- |
| mutate / coverage | Blob/`sha:` changed, tooling fixed, or ≤1 re-measure after assert change |
| Full Pest | Fix after red, or `try again` after that fix |
| Gap / validation | Diff/requirements changed, or `try again` after `add` / `to correct` |
| Colleague gates | User retries a failed gate |
| Pre-QA / production | Code, PR, or deploy changed |
| Correction verify | Only what this correction changed |

## Pest TIA (meta only)

Do not edit company `tests/Pest.php`. Sandbox may enable TIA; regression must not shrink via TIA.

## Backend change-set

Prefer dump/PRs. Empty three-dot alone ≠ no backend when the card says `televisao-api` changed — dirty + merge-parent / `--grep=<CODE>`.

## Colleague review outcome

Wait for: core (`colleague-review-core.md`) → gap when API → coverage/mutation when API → Pass/Corrigir/reviewer-fix.

Own-card: gap → coverage → mutation → pest-parallel → pre-qa. Private e2e results stay in chat.

**Corrigir** for product fail after gates. **Reviewer-fix** for open personal gates. **Pass** when clean/skipped.

## Chat commands

| Command | Meaning |
| --- | --- |
| `next prompt` | Next recommended; refuse while coverage/mutation incomplete for touched API |
| `next mutation` / `correct mutations` | `mutation-testing.md` |
| `next coverage` / `correct coverages` | `coverage-testing.md` |
| `try again` / `add` / `to correct` | Same spirit as Olie |
| `open televisao CODE` | `workvm-host-card open` |
| `finish card` | destroy + main compose down |
| `colleague review CODE` / `run prompt NAME CODE` | In-memory substitute |
| `resolva` / `documente` / `resolva permanentemente` | Prompt-health: `resolva` = no meta writes; others = workspace `git/` only, never bare `~/git` |

**Do not** `@`-attach ledgers or the whole `workflow-policy/` tree.
