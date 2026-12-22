# Card Correction Workflow

Fix card `tv-41` after review. Read Card Spec + PR feedback → plan → TDD. Shared policy: module index `workflow-policy.md`. **Do not** `@`-attach ledgers or the whole `workflow-policy/` tree.

If tooling fails/stalls: stop, offer `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. Exception: `olie-flow-ai` `needsAuth` with desktop authenticated → **MCP auth**.

### 0. Card Spec

Assume host-card already **open** (no re-`ensure` / no destroy). Spec at `televisao/cards/<CODE>/` required — **`<CODE>` UPPERCASE** (`tv-41`, not `tv-41`); if only a lowercase sibling exists, resolve case-insensitive (prefer `project.md` / `README.md`) before stopping. Missing → stop; user runs **Card Spec**. Do not MCP-rebuild.

Read `project.md`, `media.md`, `notebook/`, and `prs.md` when present. Findings + requirements + Caderno are source of truth. Every actionable point in `prs.md` with `local: aberto` is a finding. **Also mandatory findings (in-scope):** any OPEN PR in `prs.md` with `mergeable: CONFLICTING` or `mergeStateStatus: DIRTY` (Card Spec dumps these via `gh` — do **not** wait for chat comments); media/chat asking to fix merge/rebase/conflito. **Deferred decisions** → stop/ask/recommend (`workflow-policy/card-context.md`). Media: reuse or skill-write under `televisao/cards/{CODE}/` (**UPPER** `{CODE}`); never post to card content; no commit in this pass.

**Return from QA/CR:** if media includes **Testes esperados** and/or a Gap **Tests to add** list, treat that block as a **mandatory checklist** alongside product findings.

### 1. Stage

If still on 'Corrigir' / `changes-requested` → **stop**. Tell the user to run manager **Prepare** (moves to 'Em andamento'). Already 'Em andamento' → continue. Other stage → report and wait. Do not move and do not start a project execution.

### 2. Merge conflicts only

If `prs.md` shows **merge conflict: yes** / `CONFLICTING` / `DIRTY` on an OPEN card PR, or the return/media asks to fix conflicts: fetch/ff `preview`, checkout the **existing** card branch, **start** rebase onto base, **do not** resolve markers — leave for the user and **stop**. When they resume: verify rebase finished; corrections/TDD locally; **`--force-with-lease` last** after verification. Put this item first in the plan even when every review thread is `resolvido`.

### 3. Branches

Use the card/PR branch in every involved repo (incl. private suite clones `televisao-*-e2e` — `workflow-policy/private-test-repos.md`). Preserve dirty work; never invent alternate branch names.

### 4. Plan (Plan mode)

`SwitchMode` → **plan**. Document: PRs checked (`prs.md` reviews **and** `mergeable`/`mergeStateStatus`); each finding + root cause; files; expected behavior; tests; TDD steps; checklist; issues log. Include every **Testes esperados** / Gap item from the QA/CR return.

**Scope triage** per item: in-scope / simple / out-of-scope. If **>3 new** findings not in the return → stop and ask before expanding.

**Stop** until `next` (or explicit waive). Re-run budget: only what this correction changed (`workflow-policy/gates.md`).

### 5. TDD + execute

Per fix: Red → Green → verify → refactor → recheck → update plan. Front: company `bun test` when that file already exists; personal Vitest/Playwright in the private suites (**frontend-testing.md**). API: Pest when editing `televisao-api`. Prefer red tests that match **Testes esperados** first.

**Generate, do not format or typecheck.** No PHP CS Fixer, Biome `--write`; no PHPStan/`tsc`. Behavior tests keep official worker defaults (Pest `min(nproc, 31)`, e2e `E2E_WORKERS=12`; **Agent test workers** in `workflow-policy/host.md`). Do not lower `--processes`, `--workers`, or `E2E_WORKERS`. Style = manager **Format**. Ask before formatting. Scribe regenerate when API contract annotations changed (`host.md`).

### 6. GitHub close — prepare only

Do **not** Resolve threads here. Draft the audit checklist in chat. Public close = `finalize.md` Phase B after manager **Finalize**.

### 7. Done

Every finding addressed or documented; **Testes esperados** / Gap checklist cleared or deferred with user OK. Mark `prs.md` / `prs-status.json` `resolvido` when those files exist.

**Do not** commit/push/PR/Format here — next is `recommendation.md` → `implementation-validation.md`, then gates, then `finalize.md` **Author → 'QA/CR'**. Write `### Evidência — {N}º Correção` only into `televisao/cards/{{ code }}/finalize-evidence.md` (`evidence.md`). The agent generates that markdown; it does **not** call `save-media-tool` or any other card-write MCP. Manager **Finalize** posts Evidência and Decisões.
