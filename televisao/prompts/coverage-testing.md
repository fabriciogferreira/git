# Coverage testing (personal)

Use this when the card changed `~/git/televisao/televisao-api` and you want **patch (diff) line coverage** for the change set. Skip entirely when there is no backend.

This is a personal WorkVM stack, same family as `~/git/televisao/prompts/mutation-testing.md`. It **measures** whether the lines you touched ran under tests; it does not replace mutation testing. Pest answers “did this line run?”, not “would a bad change fail a test?”.

**Pest has no native “only my diff” flag.** It always reports whole-file %. This stack still runs Pest `--coverage`, then **scores only in-scope lines** (the same hunk idea as mutation). Do **not** require 100% of a fat pre-existing file when the card changed one line.

Three entry points:

1. **Own card (develop handoff)** — after `~/git/televisao/prompts/test-gap-analysis.md` when backend changed. **Default:** drain every remaining changed `app/**/*.php` in this paste (`correct coverages`). Use **`next coverage`** only when the user asks for one file. When finished, next is `~/git/televisao/prompts/mutation-testing.md`, then `pest-parallel.md`, then `pre-qa.md`.
2. **Colleague card via dispatcher** — launched **in parallel** by `~/git/televisao/prompts/colleague-review.md` with core / gap / mutation when backend changed. **Dispatcher mode:** drain **every** remaining changed `app/**/*.php` in this run. Prefer `~/git/bin/workvm-sandbox create --project televisao --profile mutation` (same exclusive Pest DB isolation as mutation — see `~/git/televisao/sandbox/ORCHESTRATION.md`). Do **not** recommend `next coverage` / `correct coverages` / `next prompt`. Do **not** apply the funnel move — return Pass/Fixes/Blocked to the dispatcher; it applies **Colleague review outcome**.
3. **Colleague card pasted alone** — same default as own-card (parallel drain); **`next coverage`** only if the user asks for one file; when none remain, tell the user to return to `colleague-review.md` if that owns the card.

**Stack gate (develop handoff / alone):** while any changed `app/**/*.php` from the card’s `televisao-api` diff is missing a done row in `coverage-ledger.md` (or fails the Close gates), this stack is **incomplete**. Do **not** recommend or run `~/git/televisao/prompts/pre-qa.md`. Do **not** treat `next prompt` as permission to leave coverage early. Only when every remaining file is closed (or the user explicitly stops / skips the personal stack) may you recommend `pre-qa.md`. If there is no `app/` PHP in the change set, the stack is empty — say so and recommend `pre-qa.md`.

Chat commands: `~/git/televisao/prompts/workflow-policy/gates.md` → **Chat commands** (includes `next coverage` and `correct coverages`).

**Own-card / alone:** default = **`correct coverages`** (drain **all** remaining). **`next coverage`** = one file only when asked. Prefer `workvm-sandbox` so host-card `testing` stays untouched.

If MCP, requests, shell, Docker, or other tooling this prompt assumes will work **fails or stalls too long**: stop, report the objective error, and treat it as a signal that **this prompt needs updating**. Do not silently work around it. Exception: `olie-flow-ai` `needsAuth` while the Cursor desktop already shows that server authenticated is **MCP auth** in the shared workflow policy. Shared detail: `~/git/televisao/prompts/workflow-policy/tools.md`.

Personal workflow on this VM. Do not add coverage gates to `televisao-api` CI, `phpunit.xml` thresholds, Dockerfiles, `docker-workspace`, or Composer. Do not commit temporary `covers()` into company tests. Do not open a pull request whose purpose is coverage reporting. Assertion edits that cover in-scope lines are normal test changes; do not commit or push them unless the user asks in this chat.

**Progressive ratchet (goal):** every touch must cover **all changed lines**, then leave the file a bit healthier than before, so repeated edits climb toward 100% without demanding a fat-file rewrite on day one.

Never walk the whole `app/` tree for suite Total. Never treat Pest’s suite-wide `Total: X%` as the gate.

### Chat commands (this stack)

| Command             | Do this                                                                                                                                                                                                                                                                                            |
| ------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `next coverage`     | Opt-in: one changed `app/**/*.php` only. Prefer the default parallel drain. Do not open `pre-qa.md`.                                                                                                                                                                                               |
| `correct coverages` | **Default own-card / alone drain** (also what opening this prompt does when files remain): process **every** remaining changed production file in this turn. Prefer one sandbox **and** one subagent per file; parent writes the ledger.                                                           |
| `next prompt`       | **Blocked** while the change-set stack still has remaining production files. Refuse, list how many files remain (and the next path), and tell the user to send `next coverage` or `correct coverages`. Only after the stack is complete may `next prompt` run `~/git/televisao/prompts/pre-qa.md`. |
| `try again`         | Resume or re-run coverage on the **current** (last attempted) production file after a stop or fix. Do not skip ahead to another file or to pre-QA. After a failed `correct coverages` shard, retry that file (or re-send `correct coverages` for all still-missing rows).                          |

## Ledger

Progress lives only in `~/git/televisao/prompts/coverage-ledger.md` (meta-repo). Create that file if it is missing, with a table:

| File      | Last measured         | In-scope | Uncovered (in-scope) | File raw | Via test    | Notes                              |
| --------- | --------------------- | -------- | -------------------- | -------- | ----------- | ---------------------------------- |
| `app/...` | `YYYY-MM-DD HH:MM TZ` | `100%`   | `—` or `29`          | `12.5%`  | `tests/...` | `sha:<fp>`; FQCN; hunks; +1 legacy |

A row is **done** when the **Close the file** gates pass (in-scope + ratchet / small-file rules below). Update the same row on re-measure (do not duplicate paths). The previous **File raw** on that row is the baseline for the next card’s +1pp ratchet.

**Cross-chat skip (file@blob):** when closing a row, stamp Notes with `sha:<fingerprint>` from `~/git/bin/workvm-ledger-sha.sh <televisao-api> <production-path>`. Later chats / dispatcher skip that file when the row is done **and** `sha:` matches. Done row with **no** `sha:` → re-measure once and stamp.

**Personal ledger only:** `coverage-ledger.md` lives in this private meta-repo. Other company authors do **not** stamp `sha:`. A **first** colleague review of someone else’s card is a **cold** re-measure. Skip helps **your** retries when the production blob is unchanged.

- **File** — path under `app/` (repo-relative from `televisao-api`).
- **Last measured** — local VM clock when this row was written (`date '+%Y-%m-%d %H:%M %Z'`).
- **In-scope** — covered in-scope executable lines ÷ in-scope executable lines. New files: whole file is in-scope.
- **Uncovered (in-scope)** — in-scope line numbers still red after the run (`29`, `52..60`, or `—`).
- **File raw** — Pest’s whole-file % for that path after this pass (also the ratchet baseline for the next touch).
- **Via test** — the `*Test.php` path used (comma-separate if several).
- **Notes** — FQCN; hunks; ratchet target (`raw 12.5% → ≥13.5%`); `+1 legacy` / lines added for the ratchet; small-file / new-file `100%` note; PCOV.

## Change-set file list (shared)

Work only in `~/git/televisao/televisao-api`. Resolve paths with **Backend change-set** in `~/git/televisao/prompts/workflow-policy/gates.md` (dirty + `<base>...HEAD`; if three-dot empty and the card still has backend, merge-parent / `--grep=<CODE>`).

1. Build the changed-path list from that recipe (not `git diff HEAD` alone on a merged tip).

2. From that list, keep production PHP under `app/` (`*.php`). Sort by path. Skip a path only when its ledger row is done **and** its `sha:` fingerprint still matches (`workvm-ledger-sha.sh` on that production path). Do not treat “done for this card pass” as a free skip across chats without `sha:`. Re-measure when the user asks.
3. From the same change set, keep `*Test.php` under `tests/` as candidate runners.
4. Map each production path to its FQCN (PSR-4 `App\` ← `app/`).
5. Compute **in-scope line ranges** per changed `app/` file from the same recipe’s hunk source (added/modified hunks only). New files: the whole file is in-scope. Deleted-only hunks are not coverage targets.

If the change set has **no** `app/` PHP changes, stop and say there is nothing to measure for coverage (tests-only diffs do not get production coverage rows). That empty case clears the stack gate for `pre-qa.md` on own-card.

## One production file / `next coverage`

1. Take the first remaining changed production file from the shared list. If the user named an `app/` path in the same message, use that path instead (it must still be in the change set, unless they explicitly override).
2. If none remain: **dispatcher mode** → return clean/complete to the dispatcher and stop. **Own-card / alone** → say the coverage stack is complete, recommend `~/git/televisao/prompts/mutation-testing.md` as the next paste, and stop.
3. Prepare, measure that file, close using the scoring rules below. **Own-card / alone (`next coverage`):** stop — do not start the next production file in this paste. **Dispatcher mode:** after the ledger row, continue with the next remaining file.

## `correct coverages` (parallel drain)

**Default** for own-card / alone when this prompt opens (or the user sends `correct coverages`). Same Close gates per production file; orchestration is **by Via-test batch** (Olie bench DOP-1183: one coverage report can close several `app/` paths).

**Batch by Via test (required):** group remaining production files that share the same Via path. One baseline + one `pest --coverage` per batch. Do **not** re-run the same Via once per `app/` file.

**Warm pool size:** `N = min(remaining_batches, 4)` (respect Televisão `WORKVM_SANDBOX_MAX`, often **2**; use **2** if RAM is tight). Reuse slots across batches — `~/git/televisao/sandbox/ORCHESTRATION.md`.

1. Build the remaining-file list (shared steps 1–2). If empty, say the stack is complete and recommend `pre-qa.md` (`next prompt`).
2. Map Via tests and form batches. **Parent orchestrates.**
3. Create a **warm pool** of `N` sandboxes with **`--from-commit <card API tip>`**. **Forbidden:** bare create. Sync dirty `televisao-api` once; rsync dirty on reuse.
4. Drain with at most **N** batches in flight; one subagent (Task) per in-flight batch. Pass: Via path, production paths + FQCNs + hunks, sandbox id, scoring/ledger rules.
5. Each subagent: baseline once → one `pest --coverage` without per-FQCN `covers()` → Close each batch `app/` from that report → proposed ledger rows. Edit **only** tests; do **not** write `coverage-ledger.md`.
6. **Parent only** appends/updates rows in `~/git/televisao/prompts/coverage-ledger.md`. Destroy the **pool** when the drain finishes.
7. When every remaining file has a done row (or the user stops), report the aggregate and — if complete — recommend `pre-qa.md`. If a shard is Blocked, leave those paths incomplete and list retries (`try again` / `correct coverages`).

## Prepare

**Sandbox / exclusive:** run PHP inside the sandbox app container via
`~/git/bin/workvm-sandbox job run <id> -- <command>` (Televisão: cwd
`/work/televisao-api` on `televisao/api-sandbox:latest` — PHP 8.4 + PCOV;
see `~/git/televisao/sandbox/Dockerfile.app`).

**Own-card fallback only** (no sandbox create possible): host-card
`workvm-host-card agent-docker --project televisao --code … --container backend -- …`
(or `docker exec -w /srv` on the card backend). Do not use that path while
colleague exclusive gates share the host-card.

Do not run `php` on the host.

- Prefer the sandbox image (PCOV baked in). If `php -m` still lacks `pcov` on
  an old container, rebuild via `create` (Dockerfile sha label) or
  `docker rmi televisao/api-sandbox:latest` then recreate — do not pecl-patch
  the shared host-card backend. Xdebug 3+ is an alternative; prefer PCOV.
- `phpunit.xml` already includes `<source><include>app</include></source>` — do not edit it for this stack.

Pick a **Via test** runner:

1. Prefer a changed `*Test.php` that clearly targets this class (same feature folder, imports the FQCN, or named after it).
2. Else the smallest existing test under `tests/` that boots the class (search `use <FQCN>` / class basename). Prefer change-set tests over unrelated suite files.
3. If none exists: record In-scope `n/a`, Uncovered `—`, File raw `—`, Via test `—`, Notes `no related test` — then stop for this file (do not invent a full new suite unless the user asked).

If a Via test is chosen, run it green first:

```bash
~/git/bin/workvm-sandbox job run <sandbox-id> -- php artisan test --compact <test-path>
```

If that fails, stop. Do not measure coverage on a red file.

## Measure

**Batch / dispatcher / `correct coverages`:** run **without** temporary `covers()`; parse every change-set `app/` line in the batch from one report. **`next coverage` only:** optional temporary `covers(<FQCN>::class);` — remove before finishing; never leave staged/committed.

Run:

```bash
~/git/bin/workvm-sandbox job run <sandbox-id> -- \
  vendor/bin/pest --coverage \
  <test-path>
```

For each target path in the batch (e.g. `Services/AI/Credits/ConvertCostToCredits .... 29 / 83.3%`):

- **File raw** = that whole-file % (`83.3%`).
- Pest’s red line list = uncovered executable lines in the file.

Then intersect with **in-scope** hunks from the shared list:

- In-scope uncovered = uncovered lines whose numbers sit inside the diff hunks.
- In-scope covered = in-scope executable lines not in that uncovered set.
- **In-scope %** = covered ÷ (covered + uncovered) among in-scope executable lines. If the hunk only touched comments/whitespace/non-executable tokens Pest does not count, treat as In-scope `100%` with Notes `no executable in-scope lines`.

If `covers()` is unavailable or ignored, run without it and pick the target file’s line from the report manually (ignore suite Total and unrelated 0% noise).

Do **not** use Pest `--min` / `--exactly` against suite Total. File raw is scored by the **Close the file** ratchet / small-file rules, not by Pest’s `--min` flag.

## Close the file

### 1) In-scope — always required

- Cover **100%** of in-scope executable lines (the diff hunks). New file → whole file is in-scope → File raw must also be `100%`.
- In-scope uncovered: tighten or add assertions in the Via test (or a sibling change-set test) so those lines **run**. Re-measure. Do not change production code only to satisfy coverage. If hitting an in-scope line exposes a real product bug, stop and report it.
- Prefer the smallest test change that executes the touched path. Do not rewrite the suite for the whole pre-existing class unless a rule below requires File raw `100%`.
- No executable in-scope lines (comment/whitespace-only hunk): In-scope `100%`, Notes `no executable in-scope lines` — still apply the ratchet / small-file rules when they apply.

**Re-measure budget:** run `pest --coverage` again **only** after the Via test (or sibling) changed to hit uncovered in-scope lines or to satisfy the Large-file +1pp ratchet. Do **not** re-measure an unchanged tree “to confirm” a prior report.

### 2) File-size / complexity band

Count **executable** lines Pest considers for that file (from the coverage report: covered + uncovered). Choose one band:

| Band         | When                                              | Extra gate after in-scope `100%`                                    |
| ------------ | ------------------------------------------------- | ------------------------------------------------------------------- |
| **New file** | Path did not exist at `HEAD` (untracked or added) | File raw **`100%`** (same as in-scope).                             |
| **Small**    | ≤ **80** executable lines                         | File raw **`100%`**. Cheap enough to finish in one touch.           |
| **Large**    | \> **80** executable lines                        | **Ratchet** below (do **not** demand whole-file `100%` this paste). |

80 is a WorkVM heuristic (roughly one focused service/action). If the file is a known fat God-object just under 80 but finishing it would be a multi-hour suite, treat it as **Large** and say so in Notes.

### 3) Ratchet (+1 percentage point) — Large files

Goal of your example: file at `0%`, add a route → cover the new route **and** leave the file at least **+1pp** healthier so the next person climbs further.

1. Read the previous ledger **File raw** for this path (if any). Call it `prev`.
2. After in-scope is green, read the new Pest whole-file % → `raw`.
3. **Target** = `min(100, prev + 1)` when a previous row exists. Round Pest % to one decimal like Pest prints (`12.5`).
4. If **no previous row** (first measure on this VM): in-scope `100%` alone closes the row; record `raw` as the baseline. Covering the new route often already jumps `0 → N%` — that jump *is* the first progress; do not invent an extra +1pp beyond in-scope on the first ever row unless it is free.
5. If a previous row exists and `raw < target`: cover additional **out-of-scope** uncovered lines in the **same file** (nearest cheap branches) until `raw ≥ target` or the file hits `100%`. Note which lines/tests did the ratchet (`ratchet 12.5%→13.5%: L40,L55`).
6. If reaching `target` would need a large unrelated suite (heavy HTTP matrix, flaky deps): stop, keep the row **not done**, and report Blocked with what remains — do not fake the %.

Do **not** use a bare “+1% of the diff” or “+1 random line” as the Large-file rule when a ledger baseline exists — the **file-level +1pp** is what makes coverage climb across cards. A single legacy line is only a tool to help hit that +1pp (or the first-row optional nudge below).

### 4) First-row nudge (optional)

On the **first** ledger row for a Large file, after in-scope `100%`, you may cover **one** cheap out-of-scope line (`+1 legacy: L173`) if it is free. Skip if not cheap. This is optional; the mandatory climb starts on the **second** touch via the ratchet.

### Done criteria (summary)

| Situation                                 | Done when                                                                                                       |
| ----------------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| New or Small file                         | In-scope `100%` **and** File raw `100%`                                                                         |
| Large, first ledger row                   | In-scope `100%` (optional +1 legacy)                                                                            |
| Large, ledger already had File raw `prev` | In-scope `100%` **and** File raw ≥ `min(100, prev + 1)`                                                         |
| No related test                           | In-scope `n/a` + Notes `no related test` (stack incomplete for that path until a test exists or the user skips) |

Remove temporary `covers()` before writing the ledger row.

### After the row

Report the file, in-scope %, file raw %, ratchet target vs result, any legacy/ratchet lines, and how many changed production files are still absent or failing the gate.

- **Dispatcher mode:** if files remain, continue with the next one in this run.
- **Own-card / alone after `next coverage`:** if files remain, say to send `next coverage` (one more file) or `correct coverages` (drain the rest). Do **not** recommend `pre-qa.md`. Do **not** say the stack is ready for `next prompt`.
- **Own-card / alone after `correct coverages`:** if every shard closed, treat as stack complete for the after-row “none remain” branch. If some failed, list missing paths and offer `try again` / `correct coverages` — still do **not** open `pre-qa.md`.

When **none** remain:

- **Dispatcher mode:** return Clean/complete to the dispatcher in chat only. Do **not** apply the funnel move yourself.
- **Develop handoff** (came from test-gap-analysis): recommend `~/git/televisao/prompts/mutation-testing.md` as the next paste (`next prompt` runs it).
- **Alone on colleague stack:** tell the user to return to `colleague-review.md` if that owns the card.

Do not move Televisão funnel steps from this prompt.
