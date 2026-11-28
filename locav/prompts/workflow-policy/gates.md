# Locav Workflow Policy — Gates

Load for re-run budget, Pest TIA, change-set, colleague outcome, chat commands.

Index: `~/git/locav/prompts/workflow-policy.md`

## Expensive re-run budget

Do **not** repeat an expensive step when nothing material changed since the last run of that step in this chat (same code/asserts/env/deploy, same card diff).

| Expensive step | Re-run only when |
| --- | --- |
| `pest --mutate` / `pest --coverage` | Test or production blobs under test changed (`sha:` mismatch / missing stamp), or tooling was fixed; mutation also allows ≤1 re-mutate per `--class` after killable asserts (see mutation/coverage prompts). Matching `sha:` in the ledger → skip sandbox across chats. |
| Full Pest suite (`pest-parallel`) | A fix landed after a red suite, or the user sent `try again` after that fix. Always `--ci` (TIA `locally()` must not shrink the regression suite). |
| Gap analysis / implementation-validation | Diff or requirements changed, or `try again` after `add` / `to correct`. |
| Colleague dispatcher gates | A gate was blocked/failed and the user asks to retry **that** gate — do not re-dispatch green gates “to confirm”. |
| Pre-QA checklist / production smoke | Code, PR, or production deploy changed; or a prior check failed and was fixed. |
| Correction verification | Re-check only what this correction changed — not the whole unrelated suite “for safety”. |

`try again` means “run again **after** a real change or unblock”, not “repeat the same measurement on an unchanged tree”.

## Pest TIA (local, meta only)

Do **not** edit `LocavApi` `tests/Pest.php` / `.gitignore` (company repo). Enable with `PEST_TIA_LOCALLY=1` on the **sandbox** compose when Locav sandboxes exist (meta only). Needs `git` + coverage driver. **Regression** (`pest-parallel`) always passes `--ci`. Opt out once: `--no-tia`.

## Backend change-set (when base...HEAD is empty)

Shared recipe for gap / mutation / coverage / colleague bootstrap on `LocavApi` (repository base from `project.md`). Same idea as Olie when the feature is already merged and three-dot is empty.

1. **Always** include dirty paths: `git status --short`, `git diff --name-only HEAD`, and untracked files.
2. **Primary** branch diff: `git diff --name-only <base>...HEAD` (three-dot). In-scope hunks: `git diff -U0 <base>...HEAD -- <path>`.
3. If that list is **empty** but the card still has backend work: resolve feature tip vs base; else PR merge commits (`git log --merges --grep='<CODE>'`, skip “merge base into branch” sync merges) → `git diff --name-only M^1...M^2`; else non-merge `--grep='<CODE>'` + `git diff-tree -r`. In-scope hunks from those commit diffs, not bare `HEAD`.
4. **Never** treat empty three-dot alone as “no backend” when the card/PRs say the API changed.

## Colleague review outcome

For a colleague card in 'QA/CR' (logical `quality-review`), the board move waits until **every** gate that applies has finished:

1. **Colleague review** (`colleague-review.md`) — pass or fail; write fail findings into the card content (OlieFlowAi).
2. **Test gap analysis** (`test-gap-analysis.md`) — when the change set touched `LocavApi` and/or `locav-front`. Skip when neither changed. Report in Cursor chat only on this stack (own-card is also chat-only — see `test-gap-analysis.md`).
3. **Coverage testing** (`coverage-testing.md`) — only when the change set touched `LocavApi`. Skip when there is no backend. Report coverage-driven work in Cursor chat only.
4. **Mutation testing** (`mutation-testing.md`) — only when the change set touched `LocavApi`. Skip when there is no backend. Report mutation-driven work in Cursor chat only. **Re-run budget:** after one mutate report, classify in-scope survivors as killable vs `equivalent` immediately; re-mutate only after a real assert change (prefer ≤1 re-run per `--class`); never re-mutate an unchanged tree “to confirm”. Coverage has a matching re-measure budget.

**Project content (gap / mutation / coverage):** do **not** write gap, mutation, or coverage results into the project/card while the reviewing user will fix them (**reviewer-fix**). Paste those three onto the card **only** when the combined outcome moves to 'Corrigir' because of a failure **outside** those gates (colleague review / product / acceptance) — so the author still sees the test debt alongside the bounce.

Own-card stage order: gap → coverage → mutation → `pest-parallel.md` → `pre-qa.md`. Within coverage/mutation the default is **`correct coverages` / `correct mutations`** (parallel drain); `next coverage` / `next mutation` are opt-in one-file.

Order when the stack applies (colleague sequential): colleague-review → test-gap-analysis → coverage-testing → mutation-testing (mutation/coverage only if `LocavApi`). Own-card: gap → coverage → mutation → pest-parallel → pre-qa.

**Do not move to 'Corrigir' or set 'Revisado' after only the colleague paste** when gap analysis, mutation, or coverage still applies. Leave the card in 'QA/CR', recommend `test-gap-analysis.md` then `mutation-testing.md` then `coverage-testing.md` when backend applies **in the Cursor chat only** (never on the card — **Card content vs chat**), and finish that stack first (or the user explicitly skips it). Do **not** approve or merge PRs until the combined outcome below.

**Move to 'Corrigir'** only after all applicable gates finished **and** the colleague review failed (or any failure **outside** test-gap / mutation / coverage). Product/acceptance defects bounce to the author.

**Reviewer-fix path** — colleague review **Pass**, but test-gap and/or mutation and/or coverage reported work: leave the card in 'QA/CR'; do **not** move to 'Corrigir'; do **not** write gap/mutation/coverage into the project/card. The reviewing user may fix those gates in this chat (`add` / `to correct` / `correct mutations` / `correct coverages` / `try again` as applicable). When those gates are clean (or the user explicitly skips remaining work), apply the Pass path.

**Pass path** (approve PRs via GitHub MCP `pull_request_review_write` event `APPROVE`, merge when all approved, funnel status 'Revisado'): only when the colleague review passed **and** gap analysis was skipped or clean **and** mutation either was skipped (no `LocavApi`) or finished without fixes to send back **and** coverage either was skipped (no `LocavApi`) or finished without fixes to send back. Resolve 'Revisado' with `index-project-funnels-tool` → that board's `funnel_status[]` by display name, then `edit-project-tool` with `funnel_status`; never hard-code the id. Do not use HTTP `get-available-steps` when MCP works. If that funnel has no 'Revisado' status, use the move procedure above for the closest live step and report the available statuses.

## Chat commands (develop handoff)

Exact phrases from the user in this chat (match case-insensitively after trim). Not the same as controlled-mode checklist `next` inside `implementation.md` / `correction.md` (those prompts: **Plan mode** before creating the plan, then `next` per checklist item).

| Command | Meaning |
| --- | --- |
| `next prompt` | Open and **run** the next prompt this chat already recommended (path under `~/git/locav/prompts/`). Do not wait for the user to paste that file. If none was recommended yet, say so and stop. **Exception — mutation stack:** refuse while changed `LocavApi` `*Test.php` files lack a done `mutation-ledger.md` row — tell the user to send `next mutation`. **Exception — coverage stack:** refuse while changed `app/**/*.php` files lack a done `coverage-ledger.md` row — tell the user to send `next coverage` or `correct coverages`. |
| `next mutation` | Opt-in one file during the personal mutation stack. Prefer default `correct mutations`. |
| `correct mutations` | **Default** personal mutation drain: every remaining changed `*Test.php` in this turn (subagent per file; Locav has no mutation sandbox yet). Opening `mutation-testing.md` with files remaining does this. |
| `next coverage` | Opt-in one file during the personal coverage stack. Prefer default `correct coverages`. |
| `correct coverages` | **Default** personal coverage drain: every remaining changed production file in this turn. Opening `coverage-testing.md` with files remaining does this. |
| `try again` | Resume or re-run the **current** prompt after a stop or manual fix. Continue from the blocked step when safe; otherwise restart that prompt’s procedure. Do not jump to another prompt. |
| `to correct` | Fix the latest corrective list in this chat: either **Needs code fixes** from `~/git/locav/prompts/implementation-validation.md`, or **Tests to add** from `~/git/locav/prompts/test-gap-analysis.md`. Implement those items only; then recommend `try again` on that same pass (re-run validation or gap analysis). Not board `correction.md` / 'Corrigir' unless the card is already in `changes-requested`. |
| `open locav CODE` / `open PROJECT CODE` | **Funnel (`locav` / `olie` / `televisao`): CODE required** — omit → stop and ask; do not guess. **Single-unit** (`use-url-query`, `opbed`, `boilerplate-*`, `fabriciogferreira`): `open PROJECT` → `--code` = project name. With CODE: `~/git/bin/workvm-host-card open --project locav --code <CODE>`. Ensure + focus/open the card `.code-workspace`. Syncs meta `worktree/git` to live `~/git` HEAD. Print `workspace=` / `api_worktree=`. |
| `finish card` / `finalize card` | **Local only:** (1) `~/git/bin/workvm-host-card destroy --project locav --code <CODE>` (card state + DBs + clones → branch base); (2) **then** `docker compose -f ~/git/locav/LocavApi/docker-compose.yml down` (Sail/`locavapi` — see **Destroy**). Does **not** close Cursor; does **not** tear down `hc-locav-data`. Tell the user they can close the card window manually. Do **not** ask about or move the board to concluído. |
| `resolva` | After a **prompt-health** stop: fix the blocker **in this session only**. Do not encode a permanent meta-repo solution. Then resume the interrupted prompt. |
| `documente` | After a **prompt-health** stop: write the problem into `~/git/HISTORICO.md` (and a short rule/prompt note if useful). Small local unblock if safe; if the real fix is too large for this card, **document only**. |
| `resolva permanentemente` | After a **prompt-health** stop: unblock now **and** leave a durable fix for the next card (`HISTORICO.md` + rule / workflow-policy / `bin`/`lib` / overlay as needed). |

When a prompt finishes and names a next paste, remember that path so `next prompt` can load it without a new paste.
