# Televisão prompts

Card / workday prompts for Televisão. Paste into the agent when working this project.

| Path | Role |
| --- | --- |
| `~/git/televisao/prompts/` | **This project** (versioned on the meta-repo) |
| `~/git/televisao/cards/` | Media analyses per card |
| `~/git/.cursor/rules/` | Meta-repo Cursor rules (automatic) |

Paste-ready: copy one file, replace `{{ code }}`, paste. Do that only in the chat paste — never commit or push a prompt where `{{ code }}` was replaced by a real card code (see **Prompt templates** in `workflow-policy/card-context.md`).

In the develop chat, short commands (defined in `workflow-policy/gates.md` / `implementation.md`): `next prompt` runs the recommended next file; `try again` resumes or re-runs the current prompt; `to correct` fixes items that failed `implementation-validation.md`.

Referencing another markdown/prompt is fine when the file exists in this meta-repo or in a clone you are working on — prefer an absolute path the agent can open (e.g. `~/git/televisao/prompts/workflow-policy.md`, or a path under `~/git/televisao/<clone>/`). Do not leave maintainer-only notes (“do not repeat X.md”); the paste is the instruction, not a style guide for editing prompts.

These prompt paths are private to this host. Never recommend them in Olie card content — only in the Cursor chat. See **Card content vs chat (private prompts)** in `workflow-policy/card-context.md`.

Shared policy: `~/git/televisao/prompts/workflow-policy/board.md` (not usually pasted alone). Board stages resolve live via OlieFlowAi / MCP `olie-flow-ai` — do not hard-code step IDs.

Typical develop handoff: `implementation.md` → `recommendation.md` → `implementation-validation.md` (reviewers only) → if the card changed `televisao-api`, `test-gap-analysis.md` → `coverage-testing.md` → `mutation-testing.md` → `pest-parallel.md` → `pre-qa.md` (product PRs + meta-repo commit/push on `main`; moves to 'QA/CR' when checks pass) → colleague 'QA/CR' → later board `validation.md`. When there is no backend change, skip gap analysis, mutation-testing, and coverage-testing and go straight to `pre-qa.md`. On colleague 'QA/CR', paste `colleague-review.md` once (dispatcher: core + gap + mutation + coverage in parallel when backend); move to 'Corrigir' only on colleague-core (or non-test-gate) fail; gap/mutation/coverage alone → reviewer may fix in chat; full pass sets 'Revisado' before tech lead `validation.md`.

`test-gap-analysis.md` compares card requirements to written backend tests: either **no tests to add**, or a **title + description** list. On own-card develop handoff the list stays in chat (fix before PRs); on colleague review it is also written into the card content (no implementation unless asked). Personal coverage/mutation: user runs **Coverage** / **Mutation** in `~/git/manager.sh` (project `televisao`); agent follows `coverage-testing.md` / `mutation-testing.md` on `latest.json` only. After that stack (or the user stops), the next paste is `pre-qa.md`. Do not copy mutation into CI or the company compose.
