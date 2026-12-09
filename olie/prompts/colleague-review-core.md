# Colleague review — core (miolo)

Review card `{{ code }}` in 'QA/CR': pass/fail, e2e if needed, fail findings. Do **not** move the funnel, approve PRs, or measure Coverage/Mutation/Tests. Coordinator `colleague-review.md` records the outcome; `finalize.md` applies the move.

If pasted alone: do the body, then tell the user to finish via `colleague-review.md` + manager gates. Tooling fail → stop + chat commands (`workflow-policy/tools.md` / `gates.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers / whole policy tree.

## 1. Objective

Does the change match the Card Spec dump? Missing dump → **stop**; user runs **Card Spec**. Do not MCP-rebuild.

If coordinator **`bounce=yes`**: did the **shipped** change fail (post-deploy evidence)? Local happy path alone is not a Pass.

**HARD:** author “não consegui reproduzir” / leave-in-QA handoff = reproduce duty for you, never Pass (`workflow-policy/gates.md` § Colleague review outcome).

## 2. Context (disk only)

Read `olie/cards/{{ code }}/{project.md,media.md,notebook/}` (raiz do meta-repo) + host-card branches/PRs (incl. merged tips).

**Funnel from `media.md` logs:** ordered moves → `bounce=yes` if already hit Validação/Revisão produção/Concluído then returned, or deploy + post-deploy defect media. Else `bounce=no`. On bounce, prioritize that media package.

**Media before verdict:** use `media.md`; for each relevant id, Read `olie/cards/{CODE}/{MEDIA_ID}.md` or analyze via skills (write under cards/). Never post analysis to card content; no commit mid-media-pass.

## 3. What you may change

No product repos. Private e2e only (**Private E2E** in `workflow-policy/host.md` — workspace `olie-e2e`). Add/extend specs for front behavior the card asked; do not rewrite covering tests. Filename: `tests/features/<descriptive>.spec.ts` — **no** `dop-NNNN-` / `os-NNN-` prefix (suite is project-owned; Finalize/purge strip leftovers). Closing meta: commit/push e2e + new media analyses on card `git/` worktree (never dirty `{{ code }}` in prompt templates).

**Generate, do not format or typecheck.** Specs only. No Pint, Prettier, php-cs-fixer, `eslint --fix`, or other formatter. No PHPStan, `vue-tsc`, `tsc`, or other type checker. No style commit here (**Formatting** in `workflow-policy/host.md` — manager **Format** only). If you think a format run is needed, ask the user in chat and wait for the answer; do not run it.

Card findings via OlieFlowAi: product behavior only — no e2e/host-card/ledger jargon (`workflow-policy/card-context.md`). On the card, do **not** write class labels (`tests_only` / `simple_fix` / `product_change`); those stay in the return to the coordinator.

## 4. Branches

Prefer Open checkout. Else author’s card branch; never rename/commit on it. Unrelated dirty work → stop.

**Stale after author rebase:** if `git status -sb` shows ahead/behind vs `origin/<card-branch>`, the local tip is wrong for review. Sync to `origin/<branch>` before reading the diff (re-**Open**/ensure, or `workvm-host-card-git checkout -B <branch> origin/<branch>`). Do not review pre-rebase local commits; do not invent a develop→delete→recreate dance.

## 5. Checks

- Match card + stated edges. Payments: **Payment test cards** in `workflow-policy/host.md`.  
- CAPTCHA: **Temporary E2E CAPTCHA** in `host.md` (env only).  
- UX when UI changed (**UX rows** in `evidence.md`): contraste claro+escuro (padrão Olie, no axe), feedback loading/erro, comportamento aceite/overlay/clicável.  
- Do not fail for missing `en.json` (`pt-br.json` only).

**Bounce:** reproduce post-deploy scenario first. Reproduced → Fail (+ media ids). Cannot reproduce → say what you tried; unrebutted production evidence still Fail unless a newer fix cleared it. Prefer e2e locking the regression.

## 6. Classify each finding (return to coordinator)

Every actionable finding gets **exactly one** class. Doubt → `product_change`. Heuristic: *without the patch, can the user/API still get the wrong behavior?* → yes = `product_change`.

| Class | When | Who acts later |
| --- | --- | --- |
| `tests_only` | Behavior already correct; missing assert/scenario only. Requires Core **Pass** for this item. | Reviewer (`add`) |
| `simple_fix` | Core **Pass**; tiny patch; **no** change to HTTP/MCP contract, slug, status, envelope, or business rule (typo, defensive null-guard, flaky assert). | Reviewer |
| `product_change` | Rule/contract/side-effect changes, **or** this item (or Core overall) is a product **Fail**. | Author → Corrigir |

Core overall **Fail** ⇒ at least one finding is `product_change` (never classify the Fail set as only `tests_only` / `simple_fix`).

For each finding return: short title · class · one-line why · (optional) expected test scenario if already obvious.

## 7. Out of scope / re-run

No author product-code fixes here; no funnel move/approve; no related-improvements search; no measure gates / MCP dump rebuild. One Pass/Fail per diff unless user retries (`gates.md` re-run budget). Classification + e2e specs only as above.

## 8. Return to coordinator

Code · owners · repos/branches · bounce path/media · Pass/Fail (+ bounce reproduce?) · UX/E2E/payment/CAPTCHA · checks skipped · **findings[] with class** (`tests_only` / `simple_fix` / `product_change`).

Fail → write **product** findings on card (no class labels / no gate jargon); do not approve. Coordinator adds the **Testes esperados** packet and outcome.
