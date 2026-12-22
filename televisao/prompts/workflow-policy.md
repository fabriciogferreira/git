# Televisão Workflow Policy

Shared Televisão rules split so agents **open only the module the current prompt needs** — do not load every file under `workflow-policy/`.

| Module | When to open |
| --- | --- |
| [`workflow-policy/tools.md`](./workflow-policy/tools.md) | Tool preference (`gh` only for GitHub), MCP auth, tokens, tooling failures / `resolva` |
| [`workflow-policy/gates.md`](./workflow-policy/gates.md) | Re-run budget, Pest TIA, backend change-set, colleague review outcome, chat commands |
| [`workflow-policy/board.md`](./workflow-policy/board.md) | Board stages, moves that `finalize.md` owns, bans on hand checklist/curl (author → QA/CR = manager Finalize) |
| [`workflow-policy/host.md`](./workflow-policy/host.md) | Host-card ensure/open/destroy, e2e runner, language/formatting |
| [`workflow-policy/frontend-testing.md`](./workflow-policy/frontend-testing.md) | Front layers; private suites `televisao-*-e2e` (Vitest + Playwright) |
| [`workflow-policy/private-test-repos.md`](./workflow-policy/private-test-repos.md) | Personal GitHub suites, branch per card, Finalize push-only |
| [`workflow-policy/card-context.md`](./workflow-policy/card-context.md) | Caderno, project media, Card Spec tags, **Card branch** (derive from Spec), deferred decisions, card content vs chat, PR feedback/links |
| [`workflow-policy/evidence.md`](./workflow-policy/evidence.md) | Decisions + Evidence tables (`finalize-*.md` → script `save-media`) |

Prompts should cite the **section name** and the **module path**. Legacy references to this file alone still mean: open the matching module — not the whole tree.

**Never `@`-attach** in chat:

- this index, every file under `workflow-policy/`, or a “policy dump”
- `mutation-ledger.md` / `coverage-ledger.md` / XDG `ledgers/televisao/*` (manager tables — agent uses `latest.json`)
- fat Card Spec trees beyond the card you are on

Use **Read** on **one** module path when the paste needs it.

**Host-card path:** if this chat is a host-card workspace, edit Televisão prompts / `HISTORICO` / overlay only under the workspace **`git/`** folder — never write bare `~/git/televisao/…` (outside workspace → permission prompts). Resolve `~/git/...` to that `git/` root. Shared rule: `host-card-meta-repo-path.mdc`.
