# Implementation Validation

Use **after** `implementation.md` / a code-changing correction, **before** handoff. Code-only while `in-progress` — not Validação, not QA/CR, not pre-QA, not production.

**Reviewers only** — no full Pest here (`tests-parallel.md` after gap → coverage → mutation when backend applies).

If tooling fails/stalls: stop — treat as **this prompt needs updating**. Exception: `olie-flow-ai` `needsAuth` → **MCP auth** (`workflow-policy/tools.md`).

### Chat commands

| Command | Do this |
| --- | --- |
| `next prompt` | After **Ready for handoff**, open the next recommended file. |
| `try again` | Re-run **this** pass after a fix. Do not re-score an unchanged diff. |
| `to correct` | Fix **Needs code fixes**, then `try again`. |

**Re-run budget:** one verdict per local diff until that diff/requirements change (`workflow-policy/gates.md`).

### Next after Ready

1. Backend touched (`televisao-api`) → `test-gap-analysis.md` → `coverage-testing.md` → `mutation-testing.md` → `tests-parallel.md` → Tests → Typecheck → `finalize.md.
2. No backend → Tests → Typecheck → `finalize.md (front Playwright debt stays in chat / private suites — not a blocker for this verdict unless Requirements fail).

## 1. Objective

Decide if local work for `{{ code }}` is ready for the test/quality stacks. Criterion-by-criterion justification. No implement unless `to correct`.

## 2. Out of scope

No PRs/push/forms/checklist/stage/full-suite green. Do not commit/push/PR or move the card. Do not cite private Playwright suites on the card.

## 3. Context → code

1. **Card Spec** at `~/git/televisao/cards/{{ code }}/` required. Missing → **stop**; user runs **Card Spec**. Read `project.md`, `media.md`, `notebook/`.
2. State the proposal before opening code.
3. Inspect **local** branches/diffs for every repo the card touches.
4. Score §4 with reviewers (§5).

## 4. Five criteria

| Criterion | Look for |
| --- | --- |
| Security | Vuln, exposed data, authz wrong place. |
| Integrity | Claims match code; no obvious broken path. |
| Maturity | Complete; not half-finished (no full-suite green required). |
| Requirements | Whole card request delivered. |
| Front / back coherence | Contract/types/payloads match across repos. |

## 5. Reviewers (parallel)

Always: `autorizacao` (clinic/doctor/patient/consultation ownership leaks; front HTTP must send API ownership/auth ids) · `advogado-do-diabo`.

Optional: `segurança`, `integridade`, `requisitos`, `front-back`, `performance`.

No solid spec in Card Spec media → say so for Requirements. API contract changes: expect Scribe source annotations (dedicated generate commit is Finalize).

## 6. Verdict

**Ready for handoff** — next paste per § Next after Ready.

**Needs code fixes** — criterion, reviewer, location. `to correct` then `try again`. No gap/coverage/mutation/Pest/pre-QA yet.

## Done when

Report names `{{ code }}`, diffs, reviewers, five criteria, Ready (with next) or Needs code fixes.
