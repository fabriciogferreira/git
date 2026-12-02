# Televisão Workflow Policy — Board

Load for stages, MCP moves, project execution.

Index: `~/git/televisao/prompts/workflow-policy.md`

## Board stages

The OlieFlowAi project funnel is the source of truth for stage display names and IDs. Read the card and its funnel before moving a card:

- Never hard-code a funnel-step ID.
- Match a stage by its live display name, case-insensitively after trimming whitespace.
- If no unique matching live stage exists, report the available stages and stop before moving the card.

Televisão develop lifecycle (logical key → live display name on this board):

1. `not-started` — 'Não Iniciado'
2. `in-progress` — 'Em andamento'
3. `quality-review` — 'QA/CR'
4. `changes-requested` — 'Corrigir'
5. `validation` — 'Validação'
6. `production-review` — 'Revisão de produção'
7. `done` — 'Concluído'

Earlier board stages ('Backlog', 'Planejamento') and terminal 'Cancelado/Duplicado' are outside the develop handoff prompts. Do not take work from them unless the user explicitly asks.

The live label wins if it differs from the examples above. Resolve the numeric step id from MCP / the live funnel at move time — never from memory.

## Resolving funnel steps and funnel statuses (MCP first)

Follow **Tool preference**. Shell `curl` to `api.olie.ai` often triggers an unnecessary permission prompt for a read that MCP already covers.

1. **Card + current step** — `get-project-details-tool` (or search then details). Use the card UUID and the linked `funnel_steps` / funnel pivot.
2. **Board catalog (steps, tags, funnel statuses)** — `index-project-funnels-tool` only. Optional `search` (e.g. `Tele.Visão` or `Revisado`) or `id` of a known step/tag/status. From the matching funnel (`Dev - Tele.Visão` for this product):
   - `steps[]` — board columns (`id`, `name`) for moves like 'Corrigir' / 'QA/CR'
   - `funnel_status[]` — status badges (`id`, `name`) such as 'Revisado' (not a step)
3. Match display names case-insensitively after trim. Never hard-code step or status ids.
4. **Hard ban while MCP works:** do **not** call `GET /api/management/get-available-steps`, and do **not** open a shell/`curl` “fallback” for the step/status catalog, when `index-project-funnels-tool` has already returned successfully in this chat (including an empty `funnels: []` for a narrow `search`/`id`). Empty filter result ≠ MCP down. Retry: call again with **no** `search`/`id`, or a broader `search` (board name, `Revisado`, prefix `TV`), then pick the product funnel by display name. Management HTTP for this catalog is allowed **only** under **MCP auth** below (`needsAuth` / 401 on the tool itself), or when a write has no working MCP tool.

## Moving a card (agent-owned moves)

Resolve **card id** and **funnel steps** through MCP `olie-flow-ai`. Never hard-code `step_id`. Never paste a Bearer token into a prompt, chat, or repo file.

**Name the destination step when asking to approve a move.** Whenever you call `move-project-to-funnel-step-tool` (or equivalent), state the **live display name** of the destination (and current step when known). Example: “Move TV-16 from QA/CR to Validação”. Do **not** ask for confirmation with only a numeric `funnel_step_id`.

Prefer MCP move tools. Do **not** invent management HTTP / curl recipes in chat — QA/CR handoff checklist/PR writes are manager **Pre-QA** when that flow exists; other moves stay MCP. On failure or ambiguous funnel match: stop (prompt-health).

## Project execution

Do not start or end a project execution. Do not POST `project-executions` and do not call an MCP tool that starts one. The Opbed Job page (`/job`) owns that request. Continue the card work without waiting for an execution to start.
