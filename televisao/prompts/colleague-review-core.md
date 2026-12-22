# Colleague review — core (miolo)

Review card `{{ code }}` in 'QA/CR': pass/fail, private e2e if needed, fail findings. Do **not** move the funnel, approve PRs, or measure Coverage/Mutation/Tests. Coordinator `colleague-review.md` records the outcome; `finalize.md` applies the move.

If pasted alone: do the body, then tell the user to finish via `colleague-review.md` + manager gates. Tooling fail → stop + chat commands (`workflow-policy/tools.md` / `gates.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers / whole policy tree.

## 1. Objective

Does the change match the Card Spec dump? Missing dump → **stop**; user runs **Card Spec**. Do not MCP-rebuild.

If coordinator **`bounce=yes`**: did the **shipped** change fail (post-deploy evidence)? Local happy path alone is not a Pass.

**HARD:** author “não consegui reproduzir” / leave-in-QA handoff = reproduce duty for you, never Pass (`workflow-policy/gates.md` § Colleague review outcome).

## 2. Context (disk only)

Read `televisao/cards/{{ code }}/{project.md,media.md,notebook/}` (raiz do meta-repo) + host-card branches/PRs (incl. merged tips).

**Funnel from `media.md` logs:** ordered moves → `bounce=yes` if already hit Validação/'Revisão de produção'/Concluído then returned, or deploy + post-deploy defect media. Else `bounce=no`. On bounce, prioritize that media package.

**Media before verdict:** use `media.md`; for each relevant id, Read `televisao/cards/{CODE}/{MEDIA_ID}.md` or analyze via skills (write under cards/). Never post analysis to card content; no commit mid-media-pass.

## 3. What you may change

No product repos. Private Vitest/Playwright only (workspace `televisao-front-e2e` / `televisao-meet-front-e2e` — **frontend-testing.md** / **Private E2E suites** in `workflow-policy/host.md`). Add/extend specs for front behavior the card asked; do not rewrite covering tests. Chat-only results; never cite private suite on card/PR. Leave dirty suite clones for manager **Finalize** (commit+push, no company PR). New media analyses stay on the card `git/` worktree.

**Generate, do not format or typecheck.** Specs only. No Pint, Prettier, php-cs-fixer, Biome `--write`. No PHPStan/`tsc`. Ask before formatting.

Card findings via OlieFlowAi: product behavior only. On the card, do **not** write class labels (`tests_only` / `simple_fix` / `product_change`); those stay in the return to the coordinator.

## 4. Branches

Prefer Open checkout. Else author’s card branch; never rename/commit on it. Unrelated dirty work → stop.

**Stale after author rebase:** if `git status -sb` shows ahead/behind vs `origin/<card-branch>`, the local tip is wrong for review. Sync to `origin/<branch>` before reading the diff (re-**Open**/ensure, or `workvm-host-card-git checkout -B <branch> origin/<branch>`). Do not review pre-rebase local commits; do not invent a develop→delete→recreate dance.

## 5. Checks

- Match card + stated edges.
- UX when UI changed (**UX rows** in `evidence.md`).
- Scribe / meet surfaces when those repos changed.

**Bounce:** reproduce post-deploy scenario first. Reproduced → Fail (+ media ids). Cannot reproduce → say what you tried; unrebutted production evidence still Fail unless a newer fix cleared it. Prefer private e2e locking the regression.

## 6. Classify each finding (return to coordinator)

Every actionable finding gets **exactly one** class. Doubt → `product_change`. Heuristic: *without the patch, can the user/API still get the wrong behavior?* → yes = `product_change`.

| Class | When | Who acts later |
| --- | --- | --- |
| `tests_only` | Behavior already correct; missing assert/scenario only. Requires Core **Pass** for this item. | Reviewer (`add`) |
| `simple_fix` | Core **Pass**; tiny patch; **no** change to HTTP contract, slug, status, envelope, or business rule. | Reviewer |
| `product_change` | Rule/contract/side-effect changes, **or** this item (or Core overall) is a product **Fail**. | Author → Corrigir |

Core overall **Fail** ⇒ at least one finding is `product_change`.

For each finding return: short title · class · one-line why · (optional) expected test scenario if already obvious.

## 7. Out of scope / re-run

No author product-code fixes here; no funnel move/approve; no measure gates / MCP dump rebuild. One Pass/Fail per diff unless user retries (`gates.md` re-run budget).

## 8. Return to coordinator

Code · owners · repos/branches · bounce path/media · Pass/Fail (+ bounce reproduce?) · UX/E2E · checks skipped · **findings[] with class**.

Fail → write **product** findings on card (no class labels / no gate jargon); do not approve. Coordinator adds the **Testes esperados** packet and outcome.
