# Implementation Validation

Use **after** `implementation.md` / a code-changing correction, **before** handoff. Code-only while the card is `in-progress` — not board Validação, not QA/CR, not finalize, not production.

**Reviewers only** — no suites here (`tests-parallel.md` after gap → coverage → mutation when backend applies).

If tooling fails/stalls: stop — treat as **this prompt needs updating**. Exception: `olie-flow-ai` `needsAuth` → **MCP auth** (`workflow-policy/tools.md`).

### Chat commands

| Command | Do this |
| --- | --- |
| `next prompt` | After **Ready for handoff**, open the next file below. Once coverage/mutation started, use `next coverage` / `correct coverages` / `next mutation` / `correct mutations` — do **not** jump to `finalize.md` while those (or Tests) remain. |
| `try again` | Re-run **this** pass after a fix. Do not re-score an unchanged diff. |
| `to correct` | Fix **Needs code fixes** items, then `try again`. Do not fix during the scoring pass. |

**Re-run budget:** one verdict per local diff until that diff/requirements change (`workflow-policy/gates.md`).

### Next after Ready

1. Any product or test repo touched (`api-main`, fronts, backoffice, landing, websocket, `olie-front-tests`) → `test-gap-analysis.md`. If `api-main` also changed → `coverage-testing.md` → `mutation-testing.md`. Then `tests-parallel.md` → `~/git/olie/prompts/typecheck.md` → `finalize.md`.
2. No product/test repo changed → `~/git/olie/prompts/typecheck.md`, then `finalize.md`.

## 1. Objective

Decide if local work for `{{ code }}` is ready for the test/quality stacks. One verdict with criterion-by-criterion justification. No implement unless `to correct`.

## 2. Out of scope

Do **not** require PRs, push, forms, checklist, stage moves, or green full suite. Do not commit/push/PR or move the card.

## 3. Context → code

1. **Card Spec** at `olie/cards/{{ code }}/` required. Missing → **stop**; user runs **Card Spec**. Read `project.md`, `media.md`, `notebook/` — do not MCP-rebuild.
2. State the proposal (what / for whom / behavior) before opening code.
3. Inspect **local** branches/diffs for every repo the card touches (exact card branch). No invented PR.
4. Score §4 with specialized reviewers (§5).

## 4. Five criteria (any fail → fail)

| Criterion | Look for |
| --- | --- |
| Security | Vuln, exposed secrets, authz in the wrong place. |
| Integrity | Does what it claims; no obvious broken path. |
| Maturity | Complete structure; test *design* OK — not full-suite green. |
| Requirements | Whole card request delivered. |
| Front / back coherence | Contract/types/payloads match across repos. |

## 5. Reviewers (parallel)

Always: `multitenancy` (frame_id / tenant leak; front HTTP must send frame when API scopes by frame) · `advogado-do-diabo` (premises, edges, maturity).

Optional when needed: `segurança`, `integridade`, `requisitos`, `front-back`, `performance`.

No solid spec/PRD in Card Spec media → say so for Requirements; do not invent from the title. Do not fail for missing `en.json` — require `pt-br.json` for new UI copy.

## 6. Verdict

**Ready for handoff** — all five passed, no blocker. State whether `api-main` is in the diffs and the next paste (gap→…→finalize or finalize only).

**Needs code fixes** — each failure: criterion, reviewer, location. `to correct` then `try again`. No gap/coverage/mutation/Tests/finalize yet.

## Done when

Report names `{{ code }}`, diffs reviewed, reviewers, five criteria, and Ready (with next paste) or Needs code fixes.
