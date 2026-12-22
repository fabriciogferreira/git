# Card Correction Workflow

Fix card `dl-235` after review. Read Card Spec + PR feedback → plan → TDD. Shared policy: module index `workflow-policy.md`. **Do not** `@`-attach ledgers or the whole `workflow-policy/` tree.

If tooling fails/stalls: stop, offer `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. Exception: `olie-flow-ai` `needsAuth` with desktop authenticated → **MCP auth**.

### 0. Card Spec

Assume host-card already **open** (no re-`ensure` / no destroy). Spec at `locav/cards/<CODE>/` required — **`<CODE>` UPPERCASE** (`LCV-17`, not lowercase); resolve case-insensitive before stopping. Missing → stop; user runs **Card Spec**. Do not MCP-rebuild.

Read `project.md`, `media.md`, `notebook/`, and `prs.md` when present (reviews/threads/`mergeable` already in dump — do not refetch GitHub mid-paste). Findings + requirements + Caderno are source of truth. Every actionable point in `prs.md` with `local: aberto` is a finding. **Also mandatory findings (in-scope):** any OPEN PR with `mergeable: CONFLICTING` or `mergeStateStatus: DIRTY` (do **not** wait for chat comments); media/chat asking to fix merge/rebase/conflito. **Deferred decisions** → stop/ask/recommend (`workflow-policy/card-context.md`). Media: reuse or skill-write under `locav/cards/{CODE}/` (**UPPER** `{CODE}`); never post to card content; no commit in this pass.

**Return from QA/CR:** if media includes **Testes esperados** and/or a Gap **Tests to add** list, treat that block as a **mandatory checklist** alongside product findings — implement the fix **and** the tests that prove each scenario before handoff.

### 1. Stage

If still on 'Corrigir' / `changes-requested` → **stop**. Tell the user to run manager **Prepare** (moves to 'Em andamento'). Already 'Em andamento' → continue. Other stage → report and wait. Do not move and do not start a project execution.

### 2. Merge conflicts only

If `prs.md` shows **merge conflict: yes** / `CONFLICTING` / `DIRTY` on an OPEN card PR, or the return/media asks to fix conflicts: fetch/ff base, checkout the **existing** card branch, **start** rebase onto base, **do not** resolve markers / continue / abort — leave for the user and **stop**. When they resume: verify rebase finished; do corrections/TDD locally; **`--force-with-lease` last** after verification. Put this item first in the plan even when every review thread is `resolvido`.

### 3. Branches

Use the card/PR branch in every involved repo (`LocavApi`, `locav-front`, …). Preserve dirty work; never invent alternate branch names.

### 4. Plan (Plan mode)

`SwitchMode` → **plan**. Document: PRs checked (`prs.md` reviews **and** `mergeable`/`mergeStateStatus`); each finding + root cause; files; expected behavior; tests; TDD steps; checklist; issues log. Include every **Testes esperados** / Gap item from the QA/CR return.

**Scope triage** per item: in-scope / simple / out-of-scope. If **>3 new** findings not in the return → stop and ask before expanding.

**Stop** until `next` (or explicit waive). Re-run budget: only what this correction changed (`workflow-policy/gates.md`).

### 5. TDD + execute

Per fix: Red → Green → verify → refactor → recheck → update plan. Observable behavior; no weakened asserts. Front: Cypress as needed (**Running Cypress** in `host.md`). API: Pest when editing `LocavApi`. Controlled mode: one item per `next`. Prefer red tests that match **Testes esperados** first when that packet exists.

**Generate, do not format or typecheck.** No PHP CS Fixer, Prettier, `eslint --fix`; no PHPStan/`tsc`. Behavior tests still run on `workvm-host-card-pest` (Locav sandbox serial). Do not pass `--parallel` on that sandbox. Style = manager **Format** (Finalize runs it). Ask before formatting.

### 6. GitHub close — prepare only

Do **not** Resolve threads or post review-body audit comments here (**Closing PR review feedback** in `card-context.md`). Draft the audit checklist in the chat report. Public close = `finalize.md` Phase B after manager **Finalize**.

### 7. Done

Every finding addressed or documented; **Testes esperados** / Gap checklist cleared or explicitly deferred with user OK. For each finding from `prs.md` closed this pass: set `- local: resolvido` and `prs-status.json` when those files exist.

**Do not** commit/push/PR/Format here — next is `implementation-validation.md`, then gates, then `finalize.md` **Author → 'QA/CR'**. Manager **Finalize** owns commits/PRs/move. Write `### Evidência — {N}º Correção` only into `locav/cards/{{ code }}/finalize-evidence.md` (`evidence.md`). The agent generates that markdown; it does **not** call `save-media-tool` or any other card-write MCP. Manager **Finalize** posts Evidência and Decisões.
