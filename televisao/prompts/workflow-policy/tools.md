# Televisão Workflow Policy — Tools

Load for tool preference, GitHub MCP vs `gh`, MCP auth, tooling failures.

Index: `~/git/televisao/prompts/workflow-policy.md`

## Tool preference

When more than one tool can do the same job, use this order (do not skip ahead to avoid a prompt):

1. **MCP** — `olie-flow-ai` for card/board/forms; GitHub MCP for PR approve/merge/read when the prompt uses those tools.
2. **`gh`** — GitHub CLI when MCP is the wrong tool or unavailable. **Exception:** pre-QA **creates** PRs with `gh` first (GitHub MCP App form deferral / weak assignee-label support); see `pre-qa.md`.
3. **curl** — last resort for Olie management HTTP when MCP itself is `needsAuth` / 401, or inside **scripts** (card dump). Never prefer HTTP over working MCP. Never invent Caderno curl in chat.

Never paste a Bearer token. Never silently swap tools to hide a failure (except `olie-flow-ai` `needsAuth` → **MCP auth** below).

## MCP auth

Cursor desktop can show `olie-flow-ai` as authenticated, and the MCP request status can say the same, while this agent still receives `needsAuth`. `https://api.olie.ai` publishes OAuth discovery, so Cursor ignores the `Authorization` header in `mcp.json`. Interactive `mcp_auth` does not run in this agent.

Do not call `mcp_auth`. Do not ask the user to sign in again. Do not stop the card for that status.

With `MCP=olie`, login rewrites the server URL to `http://127.0.0.1:47331/mcp/management`. That proxy returns 404 for OAuth discovery and forwards to `https://api.olie.ai/mcp/management` with `OLIE_FLOW_AI_MCP_TOKEN`. Use the MCP tools against that server.

If the tools are still `needsAuth`, or the call returns 401, fall back per **Tool preference** step 3 (curl). Load `OLIE_MANAGEMENT_TOKEN` from `~/.config/environment.d/*.conf` without printing it. Search projects (`POST .../projects/search`, `name_code` contains the card code) and `GET .../projects/${CARD_PROJECT_ID}`. For the step/status catalog, `GET .../get-available-steps` **only** when `index-project-funnels-tool` itself is `needsAuth` / 401 (MCP auth), not when a filtered call returned `[]` or when another MCP read already succeeded. Prefer restoring MCP and calling `index-project-funnels-tool` again (unfiltered if needed). Match by display name. Never hard-code a step or status id. Never paste a Bearer token.

Caderno / project media: prefer **Card Spec** dump on disk (`televisao/cards/<CODE>/`). See **Reading the project notebook** / **Project media** in `workflow-policy/card-context.md`. If tools stay `needsAuth` / 401: prefer that dump; otherwise stop (prompt-health).

## Tooling failures and stalls (prompt health)

If a request, MCP call, shell command, Docker/compose wait, git/gh, or other step **this prompt assumes will work** fails or takes unusually long — or the same **recurring** host-card friction burns time on every card — **stop**. Do not silently work around it or swap tools to hide the break. `olie-flow-ai` `needsAuth` is the **MCP auth** case above, not this stop. Host-card sandbox permission cluster: retry with `required_permissions: ["all"]` first.

Diagnose **in chat only**, then **wait** for `resolva` / `documente` / `resolva permanentemente` (table above). Do not pick the path yourself. Until the user picks one: **do not** create/edit meta files.

Write targets: `resolva` → no meta writes; `documente` / `resolva permanentemente` → only workspace meta root (host-card = folder `git/`, never bare `~/git`; `host-card-meta-repo-path.mdc`).

Report:

1. What you were doing
2. The objective error (status, short message) or that it hung past a reasonable wait
3. The most likely cause
4. Whether workspace `git/HISTORICO.md` (or an existing rule/prompt) **already documents** this — cite it if so; resolve habit `~/git/HISTORICO.md` → that workspace path
5. The three commands and that you are waiting

Expected failures of the current task (e.g. testing an error path) can be reported and continued when that still makes sense.
