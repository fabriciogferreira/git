# Pre-QA/CR (agent)

Prepare card `{{ code }}` for 'QA/CR'. After Tests (or after `implementation-validation.md` when no API gates). Own-card: gap → coverage → mutation → Tests → **this**.

You judge Phase A (UX/code/docs) and Phase B (artifact + Decisões/Evidência). Manager **Pre-QA** owns `gh pr`, checklist, board move. Contract: `~/git/lib/pre_qa/ARTIFACT.md`.

Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` — treat it as a signal that **this prompt needs updating**. MCP auth: `tools.md`. **Do not** `@` ledgers / whole `workflow-policy/` tree. Re-run budget: `gates.md`.

## User

1. Gap → Coverage → Mutation when backend changed, then Tests for every changed repo.
2. You finish **Phase A** → state **`docs: sim|nao`**.
3. Manager → **Pre-QA** → Apply (env: `WORKVM_PR_ASSIGNEE` / `REVIEWERS` / `GITHUB_LOGIN_MAP` — see ARTIFACT).
4. You finish **Phase B**.

Artifact: `~/.local/share/project-card-manager/pre-qa/olie/<code-lower>/latest.json`

## Phase A — before manager

Card Spec dump when present. Report UX/code (feedback, no dup submit, no stray console/debug, enums, dialog sizing, `useLocalStorage`, no unrelated layout). Smoke: PHPStan/tests/Pint on touched `api-main`; `yarn lint` in management when changed; no new `en.json` keys. Note dirty meta (`olie/cards/`, e2e) — you commit/push meta; script does not. Output **`docs: sim`** or **`docs: nao`**. Hand to user — do **not** `gh pr create` / checklist / move unless asked to bypass.

## Phase B — after Apply

1. Read `latest.json` / `latest.md`.
2. `blocked` / `needs_work` / `error` → fix `agent_actions` / commitlint / PR fields; user re-runs Pre-QA.
3. Apply `pass`: confirm move/checklist/PRs; on return from Corrigir → Resolve + audit (`card-context.md`); for each thread Resolved and each review covered by the audit, set `- local: resolvido` in `prs.md` and the same id in `prs-status.json` if correction left it `aberto`; Decisões then Evidência (`evidence.md`).
4. Report: repos, lint, PR URLs, docs, stage, open actions.

## Forbidden (while manager owns Apply)

Primary `gh pr create/edit`; checklist/move to finish handoff; claiming QA/CR on dry-run / `needs_work`.

| Chat | Do |
| --- | --- |
| (Pre-QA ran / artifact pasted) | Phase B |
| `try again` | Re-read `latest.json` after re-run |
| `next prompt` | Only Apply `pass` + Phase B done |

Assumes `implementation-validation.md` already cleared code criteria when this follows implementation.
