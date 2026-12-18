# Televisão Workflow Policy — Board & funnel

Load this module for stage names, MCP moves `finalize.md` still owns, and what **not** to do by hand. Mechanical handoff (PR checklist + move to 'QA/CR') is manager **Finalize** (`bin/workvm-host-card-pre-qa`) — do not paste curl recipes here.

Index: `~/git/televisao/prompts/workflow-policy.md`

## Board stages

For **Dev - Olie Principal** (DOP), stage **names and ids** live in [`live MCP resolve for the Dev funnel`](./live MCP resolve for the Dev funnel). That funnel rarely changes — use that table when the user cites a step by name.

- Match a stage by display name (case-insensitive, trim) → `funnel_step_id` from that catalog.
- If the name does not match the catalog (or another funnel), resolve live via MCP and stop if ambiguous.
- Do **not** invent ids. Do **not** reuse DOP ids on Locav/Televisão/other funnels.

Logical lifecycle (live label wins; DOP ids in the catalog file):

1. `not-started` — 'Não iniciado' (1449)
2. `in-progress` — 'Em andamento' (1450)
3. `quality-review` — 'QA/CR' (1452)
4. `changes-requested` — 'Corrigir' (1451)
5. `validation` — 'Validação' (1453)
6. `production-review` — 'Revisão de produção' (1454)
7. `done` — 'Concluído' (1455)

Also on the board: **Backlog** (1448).

## Resolving funnel steps (MCP)

Follow **Tool preference** in `workflow-policy/tools.md`. Prefer MCP reads over shell curl.

1. Card + current step — `get-project-details-tool` (or Card Spec dump when the prompt says so).
2. **DOP moves by name:** use [`live MCP resolve for the Dev funnel`](./live MCP resolve for the Dev funnel) — no need to re-fetch the full funnel catalog each time.
3. Other funnels / unknown labels — `index-project-funnels-tool` (`steps[]`). Empty filter ≠ MCP down; broaden search before HTTP.
4. While MCP works: do **not** call `GET .../get-available-steps` or curl the catalog.

## Moving a card (agent-owned moves)

Use when **finalize** owns the move (colleague Pass → 'Validação', production Pass → 'concluído', production or colleague Fail → 'Corrigir') and for implementation → 'Em andamento'. For the author handoff into **'QA/CR'**: user runs manager **Finalize** — agent does not move / toggle checklist / create PRs (see `finalize.md`).

1. `project_identifier` = card CODE (or UUID). `funnel_step_id` = catalog id for DOP, or live-resolved id otherwise. Never paste a Bearer token.
2. **Name the destination** in any Auto-review / confirm UI (e.g. “Move DOP-1272 from QA/CR to Validação”), not only a numeric id.
3. **Incoming restrictions:** if the destination requires forms, answer them first (`get-model-dynamic-forms-tool` → `set-form-answers-tool`). A move that returns `incoming_restrictions` is unanswered fields — fill, then retry once.
4. **Em andamento → QA/CR assignee:** outgoing filter 8663 requires `assignee is_not_null` (creator alone does not count). Manager **Finalize** assigns the authenticated user before the move when the card has no assignee. The same handoff also sets GitHub PR **assignees** (fallback `@me`) and **reviewers** from env / `~/.config/workvm/pr-defaults.json`.
5. **Revisor(es) on Televisão:** funnel form **[ES] | Code Review** (form 117, edge 2068). Manager **Prepare** on 'QA/CR' appends the authenticated user when the card is **not** assigned to them and they are not already listed (Olie has board automation #5625; Televisão does not).
6. Prefer `move-project-to-funnel-step-tool`. Verify the stage after the call.
7. Do **not** invent management curl in chat. If MCP cannot write and the prompt still requires a move, stop (prompt-health) — do not paste ad-hoc HTTP. Manager **Finalize** / durable scripts own HTTP fallbacks.

## Checklist items

Do **not** toggle funnel checklists (e.g. **Pull Request criado**) from the agent paste. Manager **Finalize** does that on the author → 'QA/CR' exit. If a checklist is wrong after Apply, tell the user to re-run **Finalize** (or fix in the board UI) — do not curl `toggle-funnel-checklist`.

## Project execution

Manager **Prepare** starts the timer when the card is already on 'Em andamento', 'QA/CR', or 'Revisão de produção'; on 'Não iniciado' or 'Corrigir' it assigns (if empty), moves to 'Em andamento', and starts the timer in one run. If **atribuído a** is empty, Prepare assigns the authenticated user before moving or starting the timer. On 'QA/CR', if the card is not assigned to the authenticated user and they are not in **Revisor(es)**, Prepare adds them. Do not start or end a project execution from the chat. Do not POST `project-executions` / MCP that starts one. The Opbed Job page (`/job`) still owns the board queue. Continue card work without waiting for an execution.
