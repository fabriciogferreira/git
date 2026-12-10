# Gap seed — DOP-1306

- status: `ready`
- measured_at: 2026-12-10T15:48:45
- tip: `75f33150bf5c62047da490f92028a9e15b2473dd`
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
- **it:** rejects create that leaves the assistant without a result destination via MCP
- **it:** rejects ai_agent_id from another frame on MCP create
- **it:** rejects invalid failure_funnel_step_id on MCP create and edit
- **it:** declares schemas for index get create edit and delete step assistant tools
- **it:** rejects invalid MCP write payloads and exposes failureContext keys
- **it:** clears failure_funnel_step_id and result_as_dynamic_form with null via edit tool
- **it:** rejects edit that leaves the assistant without a result destination via MCP
- **it:** creates the same assistant shape via nested HTTP and MCP
- **it:** returns the same foreign-agent validation key on nested HTTP and MCP create
- **it:** registers step assistant tools on ToolProvider

### `tests/Feature/Mcp/Tools/ToolAnnotationsTest.php`
- **describe:** mcp tool contract
- **it:** builds every registered tool on the shared BaseTool
- **describe:** mcp tool annotations
- **it:** declares every behavior hint explicitly on all management server tools
- **it:** annotates each tool consistently with its actual behavior
- **describe:** dop-1298 tool execute validation (mutation)
- **it:** rejects invalid typed payloads for funnel step and checklist tools
- **describe:** funnel step and attachment tool validate rules (mutation via annotations file)
- **it:** returns validation_errors for create funnel step tool validate rules
- **it:** returns validation_errors for edit funnel step tool validate rules
- **it:** returns validation_errors for delete funnel step tool validate rules
- **it:** returns validation_errors for get and index funnel step tool validate rules
- **it:** returns validation_errors for reorder funnel step tool validate rules
- **it:** returns validation_errors for funnel step attachment tool validate rules
- **it:** pins funnel step and attachment tool failureContext payloads (mutation)

### `tests/Feature/ProjectFunnel/StepAssistant/ProjectFunnelStepAssistantCrudTest.php`
- **it:** lists creates shows patches and soft-deletes nested step assistants
- **it:** rejects funnel_step_id in the body and incomplete create payloads
- **it:** returns 404 for foreign frame funnel, wrong step, or assistant from another step
- **it:** denies mutate without project_funnels.edit and index without view
- **it:** returns 402 when the step assistant plan limit is reached without soft-failing
- **it:** keeps the legacy steps assistants config route working
- **it:** creates a nested assistant with result_as_dynamic_form
- **it:** rejects create that leaves the assistant without a result destination
- **it:** rejects ai_agent_id from another frame on create
- **it:** rejects failure_funnel_step_id from another frame or the same step
- **it:** clears failure_funnel_step_id on patch and covers nullable step rule branches
- **it:** rejects patch that leaves the assistant without a result destination
- **it:** resolves route step id when the route parameter is a scalar
- **it:** resolves route step id from a bound FunnelStep model
- **it:** rejects a bound step object that has no id when resolving routeStepId
- **it:** declares nested store and update validation rules
- **it:** fails existsStepRule with a translated missing-step message

### `tests/Feature/Seeder/PopulateProjectFunnelsTest.php`
- **describe:** project funnel seeder
- **it:** should populate project funnels correctly

### `tests/Unit/ProjectQueryingFunnelAnswerPoolSortTest.php`
- **it:** sorts projects by funnel form answer with raw positional arguments
- **it:** sorts projects by funnel form answer when object args follow filter key order
- **it:** sorts projects by funnel form answer when object argument keys are shuffled
- **it:** rejects incomplete funnel form answer sort arguments
- **it:** rejects legacy bare edge-then-funnel sort argument order
- **it:** rejects funnel form answer sort when the funnel belongs to another frame
- **it:** rejects funnel form answer sort when the edge belongs to another frame
- **it:** declares funnel form answer sort arguments in metadata matching the filter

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

_Dumped at 2026-12-10T15:04:32-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a23373-e538-7004-bb6f-5544170727a7`
- code: `DOP-1306`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite consultar e gerenciar assistentes de uma etapa pelas rotas REST aninhadas no funil e pelo MCP, sem reenviar a configuração inteira.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): ## Nested step assistants

Documentar o CRUD aninhado:

`/project-funnels/{project_funnel}/steps/{step}/assistants`

- `GET` index, `POST` store, `GET` show, `PATCH`/`PUT` update, `DELETE` destroy
- Path params: `project_funnel`, `step`, `assistant`
- Soft-delete / 402 / ownership do funil conforme a implementação

As rotas legadas em `/steps/{step}/assistants` continuam (tela atual até DOP-1291); marcar como supersedidas no Postman se fizer sentido.

### Correção QA/CR

`POST`/`create` e `PATCH`/`edit` que deixarem o assistente sem destino de resultado (`result_as_media` falso e `result_as_dynamic_form` vazio) respondem **422**.

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

