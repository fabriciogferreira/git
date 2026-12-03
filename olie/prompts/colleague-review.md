# Colleague Card Review — coordinator

Review card `{{ code }}` in 'QA/CR'. Product review = `colleague-review-core.md`. You do **not** measure Coverage/Mutation/Tests and do **not** MCP-rebuild Card Spec.

Outcome: **Colleague review outcome** in `workflow-policy/gates.md`. Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers or the whole `workflow-policy/` tree.

## 0. Preconditions (user / manager)

| Need | Source |
| --- | --- |
| Host-card | Manager **Open** |
| Card Spec | `olie/cards/{{ code }}/` (raiz do meta-repo) — missing → **stop** |
| Gap / Coverage / Mutation (if backend) / Tests | Manager artifacts under `~/.local/share/project-card-manager/…` |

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
- **Refuse Pass** — `bounce=yes` from author reproduce-handoff (or unrebutted post-deploy defect media) without the triad → back to core as Fail (`workflow-policy/gates.md`)  

Evidence on Pass/Corrigir (`workflow-policy/evidence.md`). Card notes: findings only (**Card content vs chat**).

## 5. Scoreboard

Card · owners · started/ended · duration · backend · dump path · core Pass/Fail · bounce · author reproduce-handoff yes/no (quote) · Gap/Coverage/Mutation/Tests status · UX/E2E/CAPTCHA · PRs · funnel · incidents.
