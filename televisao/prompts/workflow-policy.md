# Televisão Workflow Policy

Shared Televisão rules split so agents **open only the module the current prompt needs** — do not load every file under `workflow-policy/`.

| Module | When to open |
| --- | --- |
| [`workflow-policy/tools.md`](./workflow-policy/tools.md) | Tool preference, GitHub MCP vs `gh`, MCP auth, tooling failures / `resolva` |
| [`workflow-policy/gates.md`](./workflow-policy/gates.md) | Re-run budget, Pest TIA, backend change-set, colleague review outcome, chat commands |
| [`workflow-policy/board.md`](./workflow-policy/board.md) | Board stages, agent MCP moves (QA/CR handoff = manager Pre-QA when available) |
| [`workflow-policy/host.md`](./workflow-policy/host.md) | Host-card ensure/open/destroy, e2e runner, language/formatting |
| [`workflow-policy/card-context.md`](./workflow-policy/card-context.md) | Caderno, Card Spec/media analyses, deferred decisions, card content vs chat, PR feedback |
| [`workflow-policy/evidence.md`](./workflow-policy/evidence.md) | Decisions + Evidence tables |

Prompts should cite the **section name** and the **module path**. Legacy references to this file alone still mean: open the matching module — not the whole tree.

**Never `@`-attach** this index, every `workflow-policy/` file, or ledger tables — `Read` **one** module path when needed.
