# Colleague Card Review — coordinator

Review card `{{ code }}` in 'QA/CR'. Product review = `colleague-review-core.md`. You do **not** measure Coverage/Mutation/Tests and do **not** MCP-rebuild Card Spec.

Outcome: **Colleague review outcome** in `workflow-policy/gates.md`. Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers or the whole `workflow-policy/` tree.

<<<<<<< HEAD
If MCP (any configured server), requests, shell, Docker, or other tooling this prompt assumes will work **fails or stalls too long**: **stop this prompt**, report the objective error, and offer **`resolva` / `documente` / `resolva permanentemente`** (see **Chat commands** / **Tooling failures** in `workflow-policy.md`) and wait. Do not silently work around it, swap tools to hide the break, or keep reviewing. If the failure looks like a wrong assumption in this prompt (bad command or missing step), also say that **this prompt may need updating**. Exceptions: (1) `olie-flow-ai` `needsAuth` while the Cursor desktop already shows that server authenticated is **MCP auth** — do not call `mcp_auth` and do not ask the user to sign in again. (2) **Host-card sandbox cluster** (`Permission denied` on `~/.cursor/mcp.json`, fake DNS/`gh`/`docker.sock` failures) — follow **Shell permissions** under **Host card environment** in `~/git/olie/prompts/workflow-policy.md` (first call with `all`; approval card if Auto-review blocks). Do **not** treat that cluster as a broken host or ask for chmod/DNS/`gh auth` until unrestricted ensure has actually failed.

Contract for parallel work: `~/git/olie/sandbox/ORCHESTRATION.md`. Shared outcome rules: **Colleague review outcome** in `~/git/olie/prompts/workflow-policy.md`.

## 1. Bootstrap (serial, once)

0. **Host card environment** — `~/git/bin/workvm-host-card ensure --project olie --code '{{ code }}'` (**Host card environment** in `workflow-policy.md`; **Shell permissions** → `all` on first try). Resume if the unit already exists. If this chat is already the card’s Cursor window and the stack is up, prefer `WORKVM_HOST_CARD_OPEN_CURSOR=0` (ensure must **not** close/reopen the window mid-review — that kills the chat). Do **not** destroy when this dispatcher ends (card stays in QA/CR, Validação, or Corrigir).
1. Load the card via MCP `olie-flow-ai` (details, owners, PRs/form links, funnel step). Confirm it is in 'QA/CR'. Also read every project thread and the latest version of each one (**Reading the project notebook** in `~/git/olie/prompts/workflow-policy.md`). List project media with `get-project-media-tool` and **`filter: "default"`** (required — see **Project media** in `workflow-policy.md`) so system logs (funnel moves) are visible, not only user `content`. The card's requirements, acceptance criteria, and those notebook page texts are the source of truth — pass that context to the workers. A change that works but does not match the card is not a pass.
2. **Classify bounce vs first pass** from that timeline (**Return from production / merged bounce** + **Author “não consegui reproduzir”** in `workflow-policy.md`):
   - Walk **system logs** chronologically: rebuild the step path (e.g. Em progresso → QA/CR → Validação → Revisão produção → Concluído → Corrigir → QA/CR).
   - Cross-check forms/metrics (deploy date, merged PR links, “voltou para correção”).
   - Scan **card content / comments / media text** for an **author reproduce-handoff** (“não consegui reproduzir”, “deixar em QA/CR pra você tentar”, “dá uma olhada pra ver se consegue reproduzir”, EN equivalents). If present → force `bounce=yes` (or keep `bounce=yes`) and **quote the comment verbatim** in the bounce packet. That handoff is **never** a Pass signal.
   - If it is a **production return** (or handoff above), mark `bounce=yes`, summarize the path + the post-deploy defect evidence (media ids / comments after merge or deploy) + the quoted handoff (or “none”), and pass that packet to every worker. Core must treat post-deploy reproduction as the primary gate — not a fresh first-pass of the original PR alone, and **not** “author couldn’t reproduce → Pass”.
   - If `bounce=no` **and** no handoff signal, proceed as a normal first colleague review.
3. Detect whether the change set touched `~/git/olie/api-main` (open PRs, form links, branch commits, notebook). That flag decides whether gap + mutation + coverage run. Resolve the file list with **Backend change-set** in `~/git/olie/prompts/workflow-policy.md` — if `develop...HEAD` is empty because the feature is already merged, still pass the merge-parent / `--grep=<CODE>` list to workers; do **not** skip backend gates on empty three-dot alone. On a bounce, empty three-dot / already-merged PRs are expected — still review the shipped tip against the bounce evidence.
4. On each company repository the card touches: find the author's branch, check it out (create from that repository's base — `develop` or `master` as it uses — only if missing). Do not rename; do not commit on it. Leave unrelated local changes untouched — stop if checkout would overwrite them. When the feature tip is already in `develop` (typical after merge/deploy bounce), keep the host-card worktree tip and still compute the change-set via step 3.
5. Record `started_at` (UTC) for the scoreboard.
6. Do **not** write the colleague verdict, gap list, or mutation/coverage fixes yet — core writes product fail findings; gap/mutation/coverage stay in chat until §4. Do **not** move the funnel or approve until §4.

## 2. Dispatch (parallel)

Open and **run** these prompts **at the same time** (Task / subagents / parallel tool batches). Pass the same card code `{{ code }}` and the shared bootstrap (project id, branches, backend yes/no). Do not wait for one gate to finish before starting another.

| Gate | Prompt | When |
| --- | --- | --- |
| Colleague core | `~/git/olie/prompts/colleague-review-core.md` | Always |
| Test gap analysis | `~/git/olie/prompts/test-gap-analysis.md` | Only if backend touched; else mark **skipped** |
| Mutation testing | `~/git/olie/prompts/mutation-testing.md` | Only if backend touched; else mark **skipped** |
| Coverage testing | `~/git/olie/prompts/coverage-testing.md` | Only if backend touched; else mark **skipped** |

Rules for workers:

- **Dispatcher mode** — each child prompt must follow its “launched by colleague-review dispatcher” section: no sequential `next prompt` / `next mutation` / `next coverage` recommendations; return a structured result to this paste; mutation drains **all** remaining changed `api-main` `*Test.php` files in this run (ledger rows), not one file per paste; coverage drains **all** remaining changed `app/**/*.php` files (ledger rows) in this run.
- **Exclusive work (mutation / coverage / Pest) must use sandboxes** (`~/git/bin/workvm-sandbox create --project olie --profile mutation|tests --from-commit <card api-main tip>`) — see `ORCHESTRATION.md`. Bootstrap (or each worker) resolves the tip from the host-card worktree; **never** bare create. Do **not** run `docker exec olie-api-main` Pest/mutation/coverage on the shared stack while gates are parallel (shared `testing` / `api_main`). Compatible work (core + gap analysis **without** Pest runtime) may stay on the host card unit.
- Workers must not checkout a different branch than bootstrap set, and must not apply the funnel move / approve.

If a worker tooling failure stops that gate, record it on the scoreboard as **failed/blocked** with the objective error; do not silently skip a required gate.

## 3. Wait and collect

**Re-run budget:** after this scoreboard is complete, do **not** re-dispatch gates that already returned Clean/Pass on an unchanged tree “to confirm”. Retry only a blocked/failed gate when the user asks (or after a real unblock). Shared rule: **Expensive re-run budget** in `workflow-policy.md`.

Wait until every dispatched gate has finished (or is skipped). Collect:

- Colleague core: Pass / Fail (+ findings posted or not)
- Gap: No tests to add / Tests to add / Skipped / Blocked
- Mutation: Clean / Fixes reported / Skipped / Blocked (+ ledger summary)
- Coverage: Clean / Fixes reported / Skipped / Blocked (+ ledger summary)

## 4. Combined outcome

Apply **Colleague review outcome** in `~/git/olie/prompts/workflow-policy.md` **once**, after all applicable gates finished (or the user explicitly skips a remaining gate in chat).

- Move to 'Corrigir' only if colleague core failed (or any failure **outside** test-gap / mutation / coverage).
- **Reviewer-fix path:** colleague core Pass but gap and/or mutation and/or coverage reported work → stay in 'QA/CR'; do **not** move to 'Corrigir'; do **not** write gap/mutation/coverage into the project/card; the reviewing user may fix those gates in this chat. Apply Pass path only after they are clean (or explicitly skipped).
- When moving to 'Corrigir' for a core (or other non-test-gate) fail, **then** also paste any open gap/mutation/coverage findings onto the card for the author.
- Pass path (approve PRs via GitHub MCP `pull_request_review_write` event `APPROVE`; move to 'Validação') only if colleague passed **and** gap was skipped or clean **and** mutation was skipped or clean **and** coverage was skipped or clean.
- **Refuse Pass** if bootstrap/`bounce=yes` found an author reproduce-handoff **or** unrebutted post-deploy defect media, and core’s return lacks the required triad (quoted handoff or “none” + bounce attempt + media disposition) — send back to core / Fail, do not move to Validação.
- Do **not** invent another path beyond Corrigir / reviewer-fix / Pass.

Card notes stay findings-only — **Card content vs chat** in `workflow-policy.md` (never prompt paths, VMs, sandboxes, dispatcher/ledger jargon, or clean-gate process wrap-ups on the card). Never post gap/mutation/coverage process wrap-ups on a Pass or reviewer-fix card.

## 5. Scoreboard (required final report)

Print one table (or equivalent bullets) covering **everything that ran**. Include timing when you have it.

| Field | Content |
| --- | --- |
| Card | {{ code }} |
| Owner(s) | 'atribuído a' |
| Started / ended (UTC) | timestamps |
| Duration | wall-clock |
| Backend touched | yes / no |
| Gates run | core + gap? + mutation? + coverage? |
| Colleague core | Pass / Fail — short reason |
| Bounce | yes / no — reconstructed step path from logs; post-deploy media ids if yes |
| Author reproduce-handoff | yes / no — quote (“não consegui reproduzir…” / leave-in-QA) or “none”; if yes, Pass is forbidden until bounce triad is complete |
| Gap analysis | No tests to add / N titles / Skipped / Blocked |
| Mutation | Clean / fixes / Skipped / Blocked — files in ledger |
| Coverage | Clean / fixes / Skipped / Blocked — files in ledger |
| Contrast | light/dark result (from core) |
| E2E | added/extended commit, or N/A / blocked |
| Payment / CAPTCHA | ok / N/A / blocked (from core when relevant) |
| PRs | approved / not approved / deferred reason (already merged is normal on bounce) |
| Funnel | stayed 'QA/CR' (reviewer-fix) / moved 'Corrigir' / moved 'Validação' |
| Incidents | tooling failures, restarts, skips |
=======
## 0. Preconditions (user / manager)

| Need | Source |
| --- | --- |
| Host-card | Manager **Open** |
| Card Spec | `~/git/olie/cards/{{ code }}/` — missing → **stop** |
| Gap / Coverage / Mutation (if backend) / Tests | Manager artifacts under `~/.local/share/project-card-manager/…` |
>>>>>>> experiment/host-cards-no-vm

Do **not** sandbox-measure or MCP-rebuild the dump. Missing backend artifacts → scoreboard **pending (user)**; Pass→Validação only when `pass`/`empty`/`skipped` (or user skips).

## 1. Bootstrap

1. Read dump: `project.md`, `media.md`, `notebook/`.
2. Confirm 'QA/CR' (dump; MCP details only if user asked to refresh board).
3. Classify bounce from `media.md` logs (`workflow-policy/gates.md`). Record `bounce=yes/no`.
4. Backend touch from dump/PRs — empty three-dot alone ≠ no backend.
5. Prefer Open checkout; no destroy at end. Record `started_at` UTC.

## 2. Product review

Run `colleague-review-core.md` for `{{ code }}` (pass bounce + dump path). Optional Gap: read manager seed only. **Forbidden:** coverage/mutation/Tests measure loops.

## 3–4. Gates + outcome

Collect core + Gap/Coverage/Mutation/Tests (artifact or pending/skipped). Then apply **Colleague review outcome**:

- **Corrigir** — core (or non-test) fail  
- **Reviewer-fix** — core Pass + personal gates open → stay QA/CR  
- **Pass** — core Pass + gates clean/skipped → approve PRs + move Validação  

Evidence on Pass/Corrigir (`workflow-policy/evidence.md`). Card notes: findings only (**Card content vs chat**).

## 5. Scoreboard

Card · owners · started/ended · duration · backend · dump path · core Pass/Fail · bounce · Gap/Coverage/Mutation/Tests status · UX/E2E/CAPTCHA · PRs · funnel · incidents.
