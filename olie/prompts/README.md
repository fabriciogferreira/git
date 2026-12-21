# Olie prompts

Card / workday prompts for Olie. Paste into the agent when working this project.

| Path | Role |
| --- | --- |
| `~/git/olie/prompts/` | **This project** (versioned on the meta-repo) |
| `olie/cards/` | Media analyses per card |
| `~/git/.cursor/rules/` | Meta-repo Cursor rules (automatic) |

Do not save `{{ code }}` → real card code into the versioned file. In chat:

- `colleague review DOP-1285` (agent loads the template, substitutes in memory, runs)
- or `@colleague-review.md` + the code in the same message

Optional clipboard: `~/git/bin/workvm-paste-prompt olie colleague-review DOP-1285`. See **Prompt templates** in `workflow-policy/card-context.md` / **Chat commands** in `workflow-policy/gates.md`.

In the develop chat, short commands (defined in `workflow-policy/gates.md` / `implementation.md`): `next prompt` runs the recommended next file; `next mutation` continues the personal mutation stack one test file at a time; `correct mutations` drains every remaining mutation test file in parallel (sandbox + subagent each); `next coverage` / `correct coverages` continue the personal coverage stack (`coverage-testing.md`); `try again` resumes or re-runs the current prompt; `add` implements **Tests to add** from `test-gap-analysis.md`; `to correct` fixes **Needs code fixes** from `implementation-validation.md` (or Tests failures) — not the same as `add` or `correct mutations`.

Referencing another markdown/prompt is fine when the file exists in this meta-repo or in a clone you are working on — prefer an absolute path the agent can open (e.g. `~/git/olie/prompts/workflow-policy/gates.md`, or a path under `~/git/olie/<clone>/`). Do not leave maintainer-only notes (“do not repeat X.md”); the paste is the instruction, not a style guide for editing prompts.

These prompt paths are private to this host. Never recommend them in Olie card content — only in the Cursor chat. See **Card content vs chat** in `workflow-policy/card-context.md`.

Shared policy index: `~/git/olie/prompts/workflow-policy.md` → open only the needed file under `workflow-policy/`.

Typical develop handoff: `implementation.md` → `implementation-validation.md` (reviewers only; no full suite) → if any product/test repo changed, `test-gap-analysis.md` → if `api-main` changed, `coverage-testing.md` (`next coverage` / `correct coverages`) → `mutation-testing.md` (`next mutation` / `correct mutations`) → `tests-parallel.md` (every changed repo) → `typecheck.md` (manager **Typecheck**; on green `i run` the agent auto-runs `finalize.md` Phase A and says when you may run the **Finalize** script) → manager **Finalize** → Phase B → colleague 'QA/CR' → later board `validation.md`. When there is no backend change, skip coverage / mutation; Gap still runs for front / private-suite changes, then Tests, then Typecheck `i run` → Finalize.

`test-gap-analysis.md` compares card requirements to written tests in **every** changed repo (Pest, Vitest, Playwright, other clones): either **no tests to add**, or a **title + description** list. On own-card develop handoff the list stays in chat — send **`add`** to implement those tests, then `try again` on gap; close before coverage / PRs. On colleague review the list is also written into the card content.

Personal coverage: `coverage-testing.md` — agent reads **Coverage** `latest.json` only (do **not** `@` `coverage-ledger` / `ledgers/`). After gap. **`next coverage`** / **`correct coverages`**.

Personal mutation: `mutation-testing.md` — agent reads **Mutation** `latest.json` only (do **not** `@` ledgers). After coverage. **`next mutation`** / **`correct mutations`**.

Pass-row tables (outside git): `~/.local/share/project-card-manager/ledgers/olie/` — see `ledgers/README.md`.

Suite regression: `tests-parallel.md` reads the manager **Tests** artifact (Pest full suite, front lint/typecheck/tests, e2e — every repo the card changed) **after** mutation and **before** `typecheck.md`. `typecheck.md` reads the manager **Typecheck** artifact and fixes typings only. Do not copy mutation/coverage gates into company CI.
