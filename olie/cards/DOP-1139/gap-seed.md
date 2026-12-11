# Gap seed — DOP-1139

- status: `ready`
- measured_at: 2026-12-10T20:54:04
- tip: `ff4c556f611642246f72f1bbf3e0b8522ef64e8b`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1139/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1139/worktree/git/olie/cards/DOP-1139`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Http/Controllers/FunnelsControllers/FunnelStepRestrictionController.php`
- `app/Http/Requests/ProjectFunnel/ChecksStepRestrictionRoute.php`
- `app/Http/Requests/ProjectFunnel/StoreStepRestrictionRequest.php`
- `app/Http/Requests/ProjectFunnel/UpdateStepRestrictionRequest.php`
- `app/Http/Resources/ProjectFunnel/StepRestrictionResource.php`
- `app/Mcp/Servers/ManagementServer.php`
- `app/Mcp/Tools/Concerns/DescribesQueryingFilters.php`
- `app/Mcp/Tools/Concerns/HasStepRestrictionWriteSchema.php`
- `app/Mcp/Tools/CreateStepRestrictionTool.php`
- `app/Mcp/Tools/DeleteStepRestrictionTool.php`
- `app/Mcp/Tools/EditStepRestrictionTool.php`
- `app/Mcp/Tools/GetStepRestrictionTool.php`
- `app/Mcp/Tools/IndexStepRestrictionsTool.php`
- `app/Models/StepRestriction.php`
- `app/Rules/ScalarFilterValue.php`
- `app/Services/AI/Providers/ToolProvider.php`
- `app/Services/ProjectFunnel/StepRestriction/DeleteStepRestriction.php`
- `app/Services/ProjectFunnel/StepRestriction/GetStepRestriction.php`
- `app/Services/ProjectFunnel/StepRestriction/IndexStepRestrictions.php`
- `app/Services/ProjectFunnel/StepRestriction/StoreStepRestriction.php`
- `app/Services/ProjectFunnel/StepRestriction/UpdateStepRestriction.php`

## Tests (change-set)

### `tests/Feature/Mcp/Tools/HasStepRestrictionWriteSchemaTest.php`
- **it:** boots the querying-filter description trait used by the write schema
- **it:** lists every filter_objects item rule for create and edit validation
- **it:** exposes every writable step restriction field on create and edit
- **it:** marks direction and restriction_type as required only on create
- **it:** keeps the target and filter fields optional on create and edit
- **it:** promises to clear name and hierarchy_depth only on edit
- **it:** documents filter_objects with the step-restriction lead and querying filter sections
- **it:** lists project filter field names from ProjectQuerying
- **it:** lowercases every relational operator name for the filter item enum

### `tests/Feature/Mcp/Tools/StepRestrictionToolsTest.php`
- **it:** registers the step restriction tools on the management server
- **it:** registers only read step restriction tools on ToolProvider
- **it:** requires direction and restriction_type only on the create tool write schema
- **it:** declares schema and failureContext for step restriction tools
- **it:** creates indexes shows edits and hard-deletes a restriction through MCP with HTTP parity
- **it:** creates a filter restriction through MCP and deletes the owned saved filter
- **it:** rejects wrong argument types on create and edit tools
- **it:** returns not found for another frame on every MCP step-restriction tool
- **it:** creates tag and status restrictions through MCP with the same targets as HTTP
- **it:** rejects a foreign-funnel target through MCP with the same domain error as HTTP
- **it:** denies create edit delete and read tools without the matching permission while a neighbor stays granted
- **it:** updates filter_objects through MCP edit with the same value as HTTP
- **it:** rejects an invalid filter field through MCP with validation_errors
- **it:** hard-deletes the owned saved filter when MCP edit leaves the filter type
- **it:** blocks a project move after creating an incoming filter restriction through MCP
- **it:** clears hierarchy_depth and name through MCP edit when they are sent as null
- **it:** treats a blank name on MCP edit as not informed
- **it:** publishes null only for the edit arguments the service can clear
- **it:** describes the filter item format on the create and edit tools
- **it:** rejects an invalid filter item on create and edit and leaves the stored data untouched
- **it:** rejects a symbol operator and an unknown logical operator through the saved filter service
- **it:** stores a filter item with a real argument on create and edit
- **it:** treats null and blank optional arguments on create as not informed
- **it:** publishes every relational operator and the argument shape in the filter item schema
- **it:** excludes inactive restrictions from the active scope and stamps activity with the frame id
- **it:** runs index and get step-restriction tools as an agent through ToolProvider

### `tests/Feature/ProjectFunnel/ProjectFunnelControllerTest.php`
- **describe:** REST project funnel controller
- **it:** lists the frame funnels filtered by search
- **it:** shows the funnel with the same base representation as POST and PATCH
- **it:** does not show a funnel from another frame
- **it:** stores a funnel and returns it under project_funnel
- **it:** updates a funnel and returns the same representation
- **it:** archives and restores a funnel through the REST routes
- **it:** returns the funnel metrics for the requested period

### `tests/Feature/ProjectFunnel/ProjectFunnelResourcesTest.php`
- **describe:** project funnel resources
- **it:** serializes a funnel tag with its step blockings
- **it:** serializes a funnel status with its step blockings
- **it:** serializes a step blocking
- **it:** serializes a funnel attachment with its uploader when loaded
- **it:** serializes a funnel view config from its DTO
- **it:** serializes a step assistant
- **it:** serializes a step checklist
- **it:** serializes a step attachment with its uploader when loaded
- **it:** serializes a step restriction
- **it:** serializes a template project without leaking the model
- **it:** serializes a funnel access entry from the precomputed flags
- **it:** serializes the funnel with its loaded graph and counters
- **it:** serializes a funnel step with its loaded relations
- **it:** serializes a form and counts its answers only when provided

### `tests/Feature/Rules/ScalarFilterValueTest.php`
- **it:** accepts a single scalar as a filter value
- **it:** rejects a list or an object as a filter value

### `tests/Feature/StepRestriction/StepRestrictionCrudTest.php`
- **it:** keeps mutation scoped production classes imported
- **it:** snapshots validation rules on step-restriction services
- **it:** lists filter_objects rules and required_if targets on form requests
- **it:** throws when step-restriction services are called without required keys
- **it:** validates identifier types at the delete service boundary
- **it:** creates lists shows updates and hard-deletes a step-type restriction
- **it:** creates tag and status restrictions with targets in the same funnel
- **it:** creates a filter restriction with a saved filter and hard-deletes both
- **it:** hard-deletes the owned saved filter when the restriction type leaves filter
- **it:** rejects targets from another funnel and invalid filter payloads
- **it:** rejects wrong types on store and update without mutating the row
- **it:** ignores null on non-clearable patch fields and leaves the stored values
- **it:** clears hierarchy_depth back to all levels when patched with null
- **it:** clears the name when patched with null and keeps it when the key is absent
- **it:** keeps a non-filter restriction untouched when hierarchy_depth is patched with null
- **it:** returns 404 when the step or restriction belongs to another funnel
- **it:** returns 404 for a funnel of another frame
- **it:** denies write without project_funnels.edit and read without view while neighbor permissions stay granted
- **it:** blocks a project move when the created incoming restriction is not satisfied
- **it:** rejects a non scalar filter item value on store and update without mutating the row
- **it:** answers 404 before validating the body when the route points to another frame or funnel
- **it:** refuses a patch whose target or filter does not belong to the resulting type
- **it:** accepts a type switch that sends null for the targets of the other types
- **it:** clears the name when patched with an empty string and clears name and depth together
- **it:** returns null for a loaded missing saved filter on the resource
- **it:** patches direction and hierarchy_scope when they are sent with a real value
- **it:** requires a target when switching type without a previous target of that type
- **it:** requires a step target when switching to step without keeping the previous one
- **it:** updates a status restriction target and refuses an empty filter_objects list
- **it:** defaults hierarchy_scope when a filter restriction has none and filter_objects are missing
- **it:** loads target relations and filters by the active scope
- **it:** exposes saved-filter item keys on the resource and omits items when the relation is not loaded

## Notebook titles

- Caderno — index
- notebook_id: `01a20f24-a541-7289-a193-b1ead12e15b6`
- default_page_id: `11601`
- pages: **2**
- [Página principal](./11601-p-gina-principal.md) (`11601`)
- [Padrão REST (ajuste 24/11)](./11602-padr-o-rest-ajuste-24-11.md) (`11602`)

## project.md excerpt

```markdown
# DOP-1139 — [Config IA] 1.5 Restrições de etapa

_Dumped at 2026-12-10T20:51:40-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a0a6a2-3ef0-72d4-bd27-be58e1da56cc`
- code: `DOP-1139`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite configurar as regras de entrada e saída de cada etapa, uma de cada vez.

## Current funnel step

- `1452` QA/CR (catalog: **QA/CR**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): Tem que ver o que vai mudar

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

