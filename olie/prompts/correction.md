# Card Correction Workflow

Fix card `dop-1140` after review. Read Card Spec + PR feedback → plan → TDD. Shared policy: module index `workflow-policy.md`. **Do not** `@`-attach ledgers or the whole `workflow-policy/` tree.

If tooling fails/stalls: stop, offer `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. Exception: `olie-flow-ai` `needsAuth` with desktop authenticated → **MCP auth**.

### 0. Card Spec

Assume host-card already **open** (no re-`ensure` / no destroy). Spec at `olie/cards/<CODE>/` required — **`<CODE>` UPPERCASE** (`DOP-1180`, not lowercase); resolve case-insensitive before stopping. Missing → stop; user runs **Card Spec**. Do not MCP-rebuild. If a finding needs a product repo not in `repos.json` / workspace yet → **Expand Repos** (`workflow-policy/host.md`) before editing it.

Read `project.md`, `media.md`, `notebook/`, and `prs.md` (reviews, threads, comentários **e** `mergeable`/`mergeStateStatus` — já vem no dump, não buscar no GitHub). Findings + requirements + Caderno are source of truth (inspect code; list is not exhaustive). Every actionable point in `prs.md` with `local: aberto` is a finding. `local: resolvido` is already closed. **Also mandatory findings (in-scope):** any OPEN PR with `mergeable: CONFLICTING` or `mergeStateStatus: DIRTY` (do **not** wait for chat comments); media/chat asking to fix merge/rebase/conflito. **Deferred decisions** → stop/ask/recommend (`workflow-policy/card-context.md`). Media: reuse or skill-write under `olie/cards/{CODE}/` (**UPPER** `{CODE}`); never post to card content; no commit in this pass.

**Return from QA/CR:** if media (or the latest review note) includes **Testes esperados** and/or a Gap **Tests to add** list from colleague review, treat that block as a **mandatory checklist** alongside product findings — implement the fix **and** the tests that prove each scenario before handoff. Do not rediscover from scratch when the packet is already on the card.

### 1. Stage

If still `changes-requested` → **stop**. Tell the user to run manager **Prepare** (moves to `in-progress`). Already `in-progress` → continue. Other stage → report and wait. Do not move and do not start a project execution.

### 2. Merge conflicts only

Never touch `olie/docs`. If `prs.md` shows **merge conflict: yes** / `CONFLICTING` / `DIRTY` on an OPEN card PR, or the return/media asks to fix conflicts: fetch/ff `develop`, checkout the **existing** card branch, **start** `git rebase develop`, **do not** resolve markers / continue / abort — leave for the user and **stop**. When they resume: verify rebase finished; do corrections/TDD locally; **`--force-with-lease` last** after verification (never push an unverified tip). Put this item first in the plan even when every review thread is `resolvido`.

### 3. Branches

Use the card/PR branch in every involved repo (incl. private e2e root — `workflow-policy/host.md`). Preserve dirty work; never invent alternate branch names; never edit `olie/docs`.

### 4. Plan (Plan mode)

`SwitchMode` → **plan**. Document: PRs checked (`prs.md`: reviews, threads, comentários, `mergeable`/`mergeStateStatus`); each finding + root cause; files; expected behavior; tests; TDD steps; checklist; issues log. Include every **Testes esperados** / Gap item from the QA/CR return.

**Scope triage** per item: in-scope / simple (fix here) / out-of-scope (propose card). If **>3 new** findings not in the return → stop and ask before expanding.

**Stop** until `next` (or explicit waive). Re-run budget: only what this correction changed (`workflow-policy/gates.md`).

### 5. TDD + execute

Per fix: Red (failing regression) → Green (minimal) → verify → refactor → recheck → update plan. Observable behavior; no weakened asserts; `pt-br.json` only. Controlled mode: one item per `next`. Prefer red tests that match **Testes esperados** first when that packet exists.

**Generate, do not format or typecheck.** Same ban as `implementation.md`: no Pint, Prettier, php-cs-fixer, `eslint --fix`, or other formatter; no PHPStan, `vue-tsc`, `tsc`, or other type checker. Behavior tests still run on the official wrappers, with their worker defaults (**Commands** in `workflow-policy/frontend-testing.md`; **Agent test workers** in `workflow-policy/host.md`). Do not lower `--processes`, `--workers`, or `E2E_WORKERS`. Private Vitest: `workvm-host-card-front-unit` (Docker `node:22` + npm). The style commit is manager **Format** only (`workflow-policy/host.md` **Formatting**) — do not make it here. If you think a format run is needed, ask the user in chat and wait for the answer; do not run it.

reCAPTCHA: **Temporary E2E CAPTCHA** in `workflow-policy/host.md`.

### 6. GitHub close — prepare only

Do **not** Resolve threads or post review-body audit comments in this paste (**Closing PR review feedback** in `workflow-policy/card-context.md`). Draft the audit checklist in the chat report. Public close = `finalize.md` Phase B after manager **Finalize** + validations.

### 7. Done

Every finding addressed or documented (non-issue / out-of-scope); **Testes esperados** / Gap checklist cleared or explicitly deferred with user OK; checklist verified; report triage + new-finding count + touched paths + tests.

For each finding from `prs.md` closed this pass (fixed, non-issue, or out-of-scope): set its `- local:` line to `` `resolvido` `` and write the same id in `prs-status.json` (`status: resolvido`, one-line `note`). One mark per review, thread, or comment id — shape is in the header of `prs.md`. A review body with several points stays `aberto` until every point in it is closed; record partial progress in `note`. Do not call GitHub here — Resolve stays in finalize Phase B. The next Card Spec keeps `resolvido`.

If the fix changed how to prove acceptance on gui1, refresh **`finalize-notebook-como-validar.json`** (same contract as `implementation.md` §5 — text only; Finalize posts). Missing file after a behavior fix → write it before handoff.

Refresh `olie/cards/dop-1140/pre-qa-docs.json` if the docs/Postman answer changed (same schema as `implementation.md` §5). **Do not** `set-form-answers-tool` here.

**Do not** commit/push/PR/Format here — next is `implementation-validation.md`, then gates, then `finalize.md` **Author → 'QA/CR'** (same exit as `implementation.md`). Manager **Finalize** owns: `finalize-commits.json` → product commit → Format as its own commit → push tip / edit-or-create PR → move to 'QA/CR'. Leave dirty product trees for that script; write commit messages only in Phase A of `finalize.md`. Write `### Evidência — {N}º Correção` only into `olie/cards/dop-1140/finalize-evidence.md` (`workflow-policy/evidence.md`). The agent generates that markdown; it does **not** call `save-media-tool` or any other card-write MCP. Manager **Finalize** posts Evidência and Decisões. Finalize refreshes the same heading later.
