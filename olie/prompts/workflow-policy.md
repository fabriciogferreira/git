# Olie Workflow Policy

Shared Olie rules split so agents **open only the module the current prompt needs** — do not load every file under `workflow-policy/`.

| Module | When to open |
| --- | --- |
| [`workflow-policy/tools.md`](./workflow-policy/tools.md) | Tool preference (`gh` only for GitHub), MCP auth, tokens, tooling failures / `resolva` |
| [`workflow-policy/gates.md`](./workflow-policy/gates.md) | Re-run budget, Pest TIA, backend change-set, colleague review outcome, chat commands |
| [`workflow-policy/board.md`](./workflow-policy/board.md) | Board stages, moves that `finalize.md` owns, bans on hand checklist/curl (author → QA/CR = manager Finalize) |
| [`workflow-policy/funnel-dev-olie-principal.md`](./workflow-policy/funnel-dev-olie-principal.md) | Ids estáveis das etapas do funil **Dev - Olie Principal** (286) — move por nome → `funnel_step_id` |
| [`workflow-policy/host.md`](./workflow-policy/host.md) | Host-card ensure/open/destroy, CAPTCHA, payment cards, production URL, docs ban, private e2e, language/formatting |
| [`workflow-policy/frontend-testing.md`](./workflow-policy/frontend-testing.md) | Front layers; private suite `olie-front-tests` (Vitest + Playwright); never personal tests in company `olie-fronts` |
| [`workflow-policy/card-context.md`](./workflow-policy/card-context.md) | Caderno, project media, Card Spec/media analyses, deferred decisions, card content vs chat, PR feedback/links |
| [`workflow-policy/evidence.md`](./workflow-policy/evidence.md) | Decisions + Evidence tables (`finalize-*.md` → script `save-media`) |

Prompts should cite the **section name** and the **module path** (e.g. **Host card environment** in `workflow-policy/host.md`). Legacy references to this file alone still mean: open the matching module above — not the whole tree.

**Never `@`-attach** in chat:

- this index, every file under `workflow-policy/`, or a “policy dump”
- `mutation-ledger.md` / `coverage-ledger.md` / XDG `ledgers/olie/*` (manager tables — agent uses `latest.json`)
- fat Card Spec trees beyond the card you are on

Use **Read** on **one** module path when the paste needs it.

Not usually pasted alone; other Olie prompts pull the slice they need.
