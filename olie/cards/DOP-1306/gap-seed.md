# Gap seed — DOP-1306

- status: `ready`
- measured_at: 2026-12-06T18:43:51
- tip: `fba4a29e4ada3e855ecd3298c4a69dd379716852`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1306/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1306/worktree/git/olie/cards/DOP-1306`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Http/Controllers/ProjectFunnelStepAssistantController.php`
- `app/Http/Requests/ProjectFunnel/StoreProjectFunnelStepAssistantRequest.php`
- `app/Http/Requests/ProjectFunnel/UpdateProjectFunnelStepAssistantRequest.php`
- `app/Http/Resources/ProjectFunnel/StepAssistantResource.php`
- `app/Mcp/Servers/ManagementServer.php`
- `app/Mcp/Tools/Concerns/HasStepAssistantWriteSchema.php`
- `app/Mcp/Tools/CreateStepAssistantTool.php`
- `app/Mcp/Tools/DeleteStepAssistantTool.php`
- `app/Mcp/Tools/EditStepAssistantTool.php`
- `app/Mcp/Tools/GetStepAssistantTool.php`
- `app/Mcp/Tools/IndexStepAssistantsTool.php`
- `app/Services/AI/Providers/ToolProvider.php`
- `app/Services/ProjectFunnel/StepAssistant/Concerns/ResolvesFunnelStepOwnership.php`
- `app/Services/ProjectFunnel/StepAssistant/DeleteStepAssistant.php`
- `app/Services/ProjectFunnel/StepAssistant/GetStepAssistant.php`
- `app/Services/ProjectFunnel/StepAssistant/IndexStepAssistants.php`
- `app/Services/ProjectFunnel/StepAssistant/StoreStepAssistant.php`
- `app/Services/ProjectFunnel/StepAssistant/UpdateStepAssistant.php`

## Tests (change-set)

### `tests/Feature/Mcp/Tools/StepAssistantToolsTest.php`
- **it:** creates lists gets edits and soft-deletes a step assistant via MCP tools
- **it:** returns not found for foreign frame funnel, wrong step, or another step assistant
- **it:** denies mutate without project_funnels.edit and index without view
- **it:** returns plan-limit error via create tool without saving
- **it:** creates a step assistant with result_as_dynamic_form via MCP
- **it:** rejects ai_agent_id from another frame on MCP create
- **it:** rejects invalid failure_funnel_step_id on MCP create and edit

### `tests/Feature/Mcp/Tools/ToolAnnotationsTest.php`
- **describe:** mcp tool contract
- **it:** builds every registered tool on the shared BaseTool
- **describe:** mcp tool annotations
- **it:** declares every behavior hint explicitly on all management server tools
- **it:** annotates each tool consistently with its actual behavior

### `tests/Feature/ProjectFunnel/StepAssistant/ProjectFunnelStepAssistantCrudTest.php`
- **it:** lists creates shows patches and soft-deletes nested step assistants
- **it:** rejects funnel_step_id in the body and incomplete create payloads
- **it:** returns 404 for foreign frame funnel, wrong step, or assistant from another step
- **it:** denies mutate without project_funnels.edit and index without view
- **it:** returns 402 when the step assistant plan limit is reached without soft-failing
- **it:** keeps the legacy steps assistants config route working
- **it:** creates a nested assistant with result_as_dynamic_form
- **it:** rejects ai_agent_id from another frame on create
- **it:** rejects failure_funnel_step_id from another frame or the same step

## Notebook titles

- Caderno — index
- notebook_id: `01a23374-cdab-7333-878b-79337ddb5533`
- default_page_id: `11921`
- pages: **2**
- [Página principal](./11921-p-gina-principal.md) (`11921`)
- [Detalhes técnicos](./11922-detalhes-t-cnicos.md) (`11922`)

## project.md excerpt

```markdown
# DOP-1306 — [Config IA] 1.13 Assistentes da etapa

_Dumped at 2026-12-06T18:27:12-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a23373-e538-7004-bb6f-5544170727a7`
- code: `DOP-1306`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite consultar e gerenciar assistentes de uma etapa pelas rotas REST aninhadas no funil e pelo MCP, sem reenviar a configuração inteira.

## Current funnel step

- `1449` Não iniciado (catalog: **Não iniciado**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): —
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): —

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

