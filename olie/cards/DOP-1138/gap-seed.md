# Gap seed — DOP-1138

- status: `ready`
- measured_at: 2026-12-01T10:01:53
- tip: `3c705d2b8666f3daedf0d569aaf38c898aab1bf1`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1138/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1138/worktree/git/olie/cards/DOP-1138`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Exceptions/Services/ProjectFunnel/FunnelConfigItemInUseException.php`
- `app/Http/Controllers/FunnelsControllers/FunnelStatusController.php`
- `app/Http/Controllers/FunnelsControllers/FunnelStepBlockingController.php`
- `app/Http/Controllers/FunnelsControllers/FunnelTagController.php`
- `app/Http/Requests/ProjectFunnel/StoreFunnelStatusRequest.php`
- `app/Http/Requests/ProjectFunnel/StoreFunnelStepBlockingRequest.php`
- `app/Http/Requests/ProjectFunnel/StoreFunnelTagRequest.php`
- `app/Http/Requests/ProjectFunnel/UpdateFunnelStatusRequest.php`
- `app/Http/Requests/ProjectFunnel/UpdateFunnelTagRequest.php`
- `app/Http/Resources/ProjectFunnel/FunnelStatusResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelStepBlockingResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelTagResource.php`
- `app/Mcp/Servers/ManagementServer.php`
- `app/Mcp/Tools/CreateFunnelStatusTool.php`
- `app/Mcp/Tools/CreateFunnelStepBlockingTool.php`
- `app/Mcp/Tools/CreateFunnelTagTool.php`
- `app/Mcp/Tools/DeleteFunnelStatusTool.php`
- `app/Mcp/Tools/DeleteFunnelStepBlockingTool.php`
- `app/Mcp/Tools/DeleteFunnelTagTool.php`
- `app/Mcp/Tools/EditFunnelStatusTool.php`
- `app/Mcp/Tools/EditFunnelTagTool.php`
- `app/Mcp/Tools/GetFunnelStatusTool.php`
- `app/Mcp/Tools/GetFunnelTagTool.php`
- `app/Mcp/Tools/IndexFunnelStatusesTool.php`
- `app/Mcp/Tools/IndexFunnelStepBlockingsTool.php`
- `app/Mcp/Tools/IndexFunnelTagsTool.php`
- `app/Mcp/Tools/RestoreFunnelStatusTool.php`
- `app/Mcp/Tools/RestoreFunnelTagTool.php`
- `app/Services/ProjectFunnel/FunnelStatus/DeleteFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStatus/GetFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStatus/IndexFunnelStatuses.php`
- `app/Services/ProjectFunnel/FunnelStatus/RestoreFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStatus/StoreFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStatus/UpdateFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStepBlocking/DeleteFunnelStepBlocking.php`
- `app/Services/ProjectFunnel/FunnelStepBlocking/IndexFunnelStepBlockings.php`
- `app/Services/ProjectFunnel/FunnelStepBlocking/StoreFunnelStepBlocking.php`
- `app/Services/ProjectFunnel/FunnelTag/DeleteFunnelTag.php`
- `app/Services/ProjectFunnel/FunnelTag/GetFunnelTag.php`
- `app/Services/ProjectFunnel/FunnelTag/IndexFunnelTags.php`
- `app/Services/ProjectFunnel/FunnelTag/RestoreFunnelTag.php`
- `app/Services/ProjectFunnel/FunnelTag/StoreFunnelTag.php`
- `app/Services/ProjectFunnel/FunnelTag/UpdateFunnelTag.php`
- `app/Services/ProjectFunnel/GetFunnelStatusUsages.php`
- `app/Services/ProjectFunnel/GetFunnelTagUsages.php`

## Tests (change-set)

### `tests/Feature/FunnelStatus/FunnelStatusCrudTest.php`
- **it:** keeps mutation scoped production classes imported
- **it:** creates lists shows updates soft-deletes and restores a funnel status
- **it:** rejects invalid color and duplicate name+color
- **it:** updates color and rejects colliding name+color on update
- **it:** blocks delete when a project assignment still uses the status
- **it:** returns 404 for a status from another funnel
- **it:** returns 404 for a funnel of another frame
- **it:** denies create without project_funnels.edit permission
- **it:** blocks delete when an automation component references the status
- **it:** blocks delete while a step restriction targets the status
- **it:** includes funnel_step_blockings on status show and index resources
- **it:** rejects store and update payloads that break form request rules
- **it:** defaults is_conclusive to false when omitted on store
- **it:** denies index and show without view permission and mutate without edit
- **it:** validates funnel status services when invoked directly
- **it:** namespaces funnel status routes away from a bare statuses.* name

### `tests/Feature/FunnelStepBlocking/FunnelStepBlockingCrudTest.php`
- **it:** keeps mutation scoped production classes imported
- **it:** creates lists and deletes step blockings for a funnel tag
- **it:** creates lists and deletes step blockings for a funnel status
- **it:** rejects a funnel step from another funnel
- **it:** returns 404 when the parent tag belongs to another funnel
- **it:** returns 404 when the parent status belongs to another funnel
- **it:** returns 404 for step-blockings on a funnel of another frame
- **it:** returns 404 when deleting a blocking that belongs to another parent
- **it:** denies store without project_funnels.edit permission
- **it:** rejects store payloads that break form request rules
- **it:** denies index without view and destroy without edit
- **it:** validates step blocking services when invoked directly

### `tests/Feature/FunnelTag/FunnelTagCrudTest.php`
- **it:** keeps mutation scoped production classes imported
- **it:** creates lists shows updates soft-deletes and restores a funnel tag
- **it:** rejects invalid color and duplicate name+color
- **it:** updates color and rejects colliding name+color on update
- **it:** blocks delete when the tag is attached to a project
- **it:** returns 404 for a tag from another funnel
- **it:** returns 404 for a funnel of another frame
- **it:** denies create without project_funnels.edit permission
- **it:** blocks delete when an automation component references the tag
- **it:** still soft-deletes when only a step restriction is cleared first
- **it:** includes funnel_step_blockings on tag show and index resources
- **it:** rejects store and update payloads that break form request rules
- **it:** denies index and show without view permission and mutate without edit
- **it:** validates funnel tag services when invoked directly
- **it:** does not steal the global tags.index route name from TagController

### `tests/Feature/Mcp/Tools/FunnelTagStatusBlockingToolsTest.php`
- **it:** registers the funnel tag status and blocking tools on the management server
- **it:** declares schema and failureContext for funnel tag status and blocking tools
- **it:** rejects MCP tool calls when required arguments are missing
- **it:** rejects MCP tool calls when argument types are wrong
- **it:** creates indexes soft-deletes and restores a funnel tag through MCP
- **it:** creates a funnel status and a step blocking through MCP
- **it:** rejects creating a funnel tag with an invalid color through MCP
- **it:** rejects deleting a funnel tag still attached to a project through MCP
- **it:** soft-deletes and restores a funnel status through MCP
- **it:** gets and partially edits a funnel tag and status through MCP
- **it:** creates the same funnel tag shape via HTTP and MCP
- **it:** returns the same funnel_tag_in_use slug via HTTP and MCP
- **it:** denies MCP create without project_funnels.edit while view remains
- **it:** treats null optional edit and create fields as not informed
- **it:** indexes step blockings for a tag and a status through MCP

### `tests/Service/ProjectFunnel/GetFunnelStatusUsagesTest.php`
- **it:** requires a funnel_status argument
- **it:** reports not in use when the status has no external references
- **it:** lists projects whose funnel assignment still has the status
- **it:** lists step restrictions that target the status
- **it:** lists automations whose components reference the status
- **it:** builds a funnel_status_in_use exception with the usages payload

### `tests/Service/ProjectFunnel/GetFunnelTagUsagesTest.php`
- **it:** requires a funnel_tag argument
- **it:** reports not in use when the tag has no external references
- **it:** lists projects that still have the tag attached
- **it:** lists step restrictions that target the tag
- **it:** lists automations whose components reference the tag
- **it:** builds a funnel_tag_in_use exception with the usages payload

## Notebook titles

- Caderno — index
- notebook_id: `01a20f24-a425-7355-ad92-f08481e85732`
- default_page_id: `11599`
- pages: **2**
- [Página principal](./11599-p-gina-principal.md) (`11599`)
- [Padrão REST (ajuste 24/11)](./11600-padr-o-rest-ajuste-24-11.md) (`11600`)

## project.md excerpt

```markdown
# DOP-1138 — [Config IA] 1.4 Status e etiquetas do funil, com bloqueios por etapa

_Dumped at 2026-11-28T18:41:20-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a0a6a1-d791-7052-b975-542bba68fc03`
- code: `DOP-1138`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite gerenciar status e etiquetas do funil e definir em quais etapas eles bloqueiam o card.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Docs form (Pre-QA)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): —
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): —

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

