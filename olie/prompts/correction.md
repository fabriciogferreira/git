# Card Correction Workflow

Fix card `{{ code }}` after review. Read Card Spec + PR feedback → plan → TDD. Shared policy: module index `workflow-policy.md`. **Do not** `@`-attach ledgers or the whole `workflow-policy/` tree.

If tooling fails/stalls: stop, offer `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. Exception: `olie-flow-ai` `needsAuth` with desktop authenticated → **MCP auth**.

### 0. Card Spec

Assume host-card already **open** (no re-`ensure` / no destroy). Spec at `~/git/olie/cards/{{ code }}/` required. Missing → stop; user runs **Card Spec**. Do not MCP-rebuild.

Read `project.md`, `media.md`, `notebook/`. Findings + requirements + Caderno are source of truth (inspect code; list is not exhaustive). **Deferred decisions** → stop/ask/recommend (`workflow-policy/card-context.md`). Media: reuse or skill-write under `olie/cards/{CODE}/`; never post to card content; no commit in this pass.

<<<<<<< HEAD
- The card description, requirements, and acceptance criteria.
- The reviewer's findings and the reasons the card was returned.
- The pull requests associated with the card.
- The repositories and branches involved.
- The implementation changes that were reviewed.
- Any attached specifications, test results, and relevant comments.
- **Project media** (`get-project-media-tool` with **`filter: "default"`**): every image, video, audio, user message, **and** system log on the card that supports the return (including funnel-move logs). See **Project media** in `workflow-policy.md`.
=======
### 1. Stage
>>>>>>> experiment/host-cards-no-vm

If still `changes-requested` → move to `in-progress` (`workflow-policy/board.md`). Already there → continue. Other stage → report and wait. No project execution.

### 2. PR review feedback (before plan)

From Card Spec forms/content, for **each** associated PR load **threads** and **reviews** (GitHub MCP; **Tool preference** in `workflow-policy/tools.md`). Empty threads ≠ no feedback if the review body has blockers. Every actionable thread/body point is a finding.

<<<<<<< HEAD
1. `git pull` the meta-repo if needed, then list media via MCP `get-project-media-tool` with **`filter: "default"`** (required; never omit / never `content` alone).
2. For each image, video, or audio item that belongs to this card and is part of the return (or is cited by a finding):
   - If `~/git/olie/cards/{CARD_CODE}/{MEDIA_ID}.md` exists and is non-empty → **Read** it. Do not re-analyze.
   - If that file is **missing** → analyze now: `olie-project-image-analysis` for images, `olie-project-video-conversion` for video (API first; agent-local fallback when vid2agent is unreachable). Write the `.md` under `~/git/olie/cards/{CARD_CODE}/`.
3. Re-analyze or call vid2agent again **only** when the user asks to redo a specific media id (overwrite that file).
4. Use those analyses when diagnosing findings (section 3) and when writing the correction plan. Cite the media id that shows the defect.
5. **Never** post image, video, or audio analysis to project content (`save-media-tool` or any MCP write of that markdown).
6. After writing **new** analysis files, commit and push them on the meta-repo `~/git` when you finish this media pass (or when the user asks), so a later correction reuses them.
=======
### 3. Merge conflicts only
>>>>>>> experiment/host-cards-no-vm

Never touch `olie/docs`. If the return is conflicts: fetch/ff `develop`, checkout the **existing** card branch, **start** `git rebase develop`, **do not** resolve markers / continue / abort — leave for the user and **stop**. When they resume: verify rebase finished; do corrections/TDD locally; **`--force-with-lease` last** after verification (never push an unverified tip).

### 4. Branches

Use the card/PR branch in every involved repo (incl. private e2e root — `workflow-policy/host.md`). Preserve dirty work; never invent alternate branch names; never edit `olie/docs`.

### 5. Plan (Plan mode)

`SwitchMode` → **plan**. Document: PRs checked (threads + bodies); each finding + root cause; files; expected behavior; tests; TDD steps; checklist; issues log.

**Scope triage** per item: in-scope / simple (fix here) / out-of-scope (propose card). If **>3 new** findings not in the return → stop and ask before expanding.

**Stop** until `next` (or explicit waive). Re-run budget: only what this correction changed (`workflow-policy/gates.md`).

### 6. TDD + execute

Per fix: Red (failing regression) → Green (minimal) → verify → refactor → recheck → update plan. Observable behavior; no weakened asserts; `pt-br.json` only. Controlled mode: one item per `next`.

reCAPTCHA: **Temporary E2E CAPTCHA** in `workflow-policy/host.md`.

### 7. GitHub close — prepare only

Do **not** Resolve threads or post review-body audit comments in this paste (**Closing PR review feedback** in `workflow-policy/card-context.md`). Draft the audit checklist in the chat report. Public close = `pre-qa.md` Phase B after manager Pre-QA + validations.

### 8. Done

Every finding addressed or documented (non-issue / out-of-scope); checklist verified; report triage + new-finding count + touched paths + tests.

Refresh `~/git/olie/cards/{{ code }}/pre-qa-docs.json` if the docs/Postman answer changed (same schema as `implementation.md` §5). **Do not** `set-form-answers-tool` here.

**Do not** commit/push/PR hint — next is `implementation-validation.md`. Post `### Evidência — {N}º Correção` now (`workflow-policy/evidence.md`); Pre-QA refreshes the same heading later.
