# Gap seed — DOP-1140

- status: `ready`
- measured_at: 2026-12-10T21:43:01
- tip: `ff4c556f611642246f72f1bbf3e0b8522ef64e8b`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1140/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1140/worktree/git/olie/cards/DOP-1140`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Http/Controllers/FunnelController.php`
- `app/Http/Controllers/FunnelsControllers/FunnelStepRestrictionController.php`
- `app/Http/Controllers/ProjectFunnelStepAssistantController.php`
- `app/Http/Requests/ProjectFunnel/ChecksStepRestrictionRoute.php`
- `app/Http/Requests/ProjectFunnel/StoreProjectFunnelStepAssistantRequest.php`
- `app/Http/Requests/ProjectFunnel/StoreStepRestrictionRequest.php`
- `app/Http/Requests/ProjectFunnel/UpdateProjectFunnelStepAssistantRequest.php`
- `app/Http/Requests/ProjectFunnel/UpdateStepRestrictionRequest.php`
- `app/Http/Resources/ProjectFunnel/StepAssistantResource.php`
- `app/Http/Resources/ProjectFunnel/StepRestrictionResource.php`
- `app/Mcp/Servers/ManagementServer.php`
- `app/Mcp/Tools/Concerns/DescribesQueryingFilters.php`
- `app/Mcp/Tools/Concerns/HasStepAssistantWriteSchema.php`
- `app/Mcp/Tools/Concerns/HasStepRestrictionWriteSchema.php`
- `app/Mcp/Tools/CreateStepAssistantTool.php`
- `app/Mcp/Tools/CreateStepRestrictionTool.php`
- `app/Mcp/Tools/DeleteStepAssistantTool.php`
- `app/Mcp/Tools/DeleteStepRestrictionTool.php`
- `app/Mcp/Tools/EditStepAssistantTool.php`
- `app/Mcp/Tools/EditStepRestrictionTool.php`
- `app/Mcp/Tools/GetStepAssistantTool.php`
- `app/Mcp/Tools/GetStepRestrictionTool.php`
- `app/Mcp/Tools/IndexStepAssistantsTool.php`
- `app/Mcp/Tools/IndexStepRestrictionsTool.php`
- `app/Models/StepRestriction.php`
- `app/Rules/ScalarFilterValue.php`
- `app/Services/AI/Providers/ToolProvider.php`
- `app/Services/ProjectFunnel/FunnelAttachment/StoreFunnelAttachment.php`
- `app/Services/ProjectFunnel/FunnelStatus/DeleteFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStatus/RestoreFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStatus/StoreFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStatus/UpdateFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStepBlocking/DeleteFunnelStepBlocking.php`
- `app/Services/ProjectFunnel/FunnelStepBlocking/StoreFunnelStepBlocking.php`
- `app/Services/ProjectFunnel/FunnelTag/DeleteFunnelTag.php`
- `app/Services/ProjectFunnel/FunnelTag/RestoreFunnelTag.php`
- `app/Services/ProjectFunnel/FunnelTag/StoreFunnelTag.php`
- `app/Services/ProjectFunnel/FunnelTag/UpdateFunnelTag.php`
- `app/Services/ProjectFunnel/ReplaceProjectFunnelAccess.php`
- `app/Services/ProjectFunnel/ReplaceProjectFunnelTemplateProjects.php`
- `app/Services/ProjectFunnel/SaveProjectFunnelConfiguration.php`
- `app/Services/ProjectFunnel/StepAssistant/Concerns/ResolvesFunnelStepOwnership.php`
- `app/Services/ProjectFunnel/StepAssistant/DeleteStepAssistant.php`
- `app/Services/ProjectFunnel/StepAssistant/GetStepAssistant.php`
- `app/Services/ProjectFunnel/StepAssistant/IndexStepAssistants.php`
- `app/Services/ProjectFunnel/StepAssistant/StoreStepAssistant.php`
- `app/Services/ProjectFunnel/StepAssistant/UpdateStepAssistant.php`
- `app/Services/ProjectFunnel/StepRestriction/DeleteStepRestriction.php`
- `app/Services/ProjectFunnel/StepRestriction/GetStepRestriction.php`
- `app/Services/ProjectFunnel/StepRestriction/IndexStepRestrictions.php`
- `app/Services/ProjectFunnel/StepRestriction/StoreStepRestriction.php`
- `app/Services/ProjectFunnel/StepRestriction/UpdateStepRestriction.php`
- `app/Services/ProjectFunnel/Steps/DeleteFunnelStep.php`
- `app/Services/ProjectFunnel/Steps/DeleteStepChecklist.php`
- `app/Services/ProjectFunnel/Steps/LinkFunnelStepAttachments.php`
- `app/Services/ProjectFunnel/Steps/ReorderFunnelSteps.php`
- `app/Services/ProjectFunnel/Steps/StoreFunnelStep.php`
- `app/Services/ProjectFunnel/Steps/StoreStepChecklist.php`
- `app/Services/ProjectFunnel/Steps/UpdateFunnelStep.php`
- `app/Services/ProjectFunnel/StoreProjectFunnel.php`
- `app/Services/ProjectFunnel/UpdateProjectFunnel.php`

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
- **it:** ignores null on edit fields that cannot be cleared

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

### `tests/Feature/ProjectFunnel/CreateProjectFunnelSaveCharacterizationTest.php`
- **it:** saves a complete funnel configuration and keeps the screen response envelope
- **it:** edits funnel fields, steps, checklists, attachments, tags, statuses, restrictions, assistants and access
- **it:** force-deletes omitted tags and statuses and hard-deletes omitted restrictions with their saved filter
- **it:** rejects an invalid step assistant with the screen validation envelope
- **it:** keeps checklists and step attachments when those keys are omitted, and soft-deletes assistants when the list is omitted or empty
- **it:** soft-deletes an omitted step and unlinks a project that was only on that step
- **it:** soft-deletes a tag or status sent with action delete and restores one sent with action restore
- **it:** rejects two tags with the same name and color and removes blockings omitted from a tag or status
- **it:** syncs step attachments, ignores a file from another frame, and detaches them when the list is empty
- **it:** links only orphan funnel attachments and leaves an attachment already bound to another funnel
- **it:** keeps template projects when the key is omitted and clears them when the list is empty
- **it:** clears access when POST omits access and keeps access when PATCH omits it
- **it:** keeps PATCH omission from deleting tags, statuses and assistants
- **it:** creates an automation on save and deletes it only when delete_requested is true
- **it:** updates an automation title and keeps it when delete_requested is false
- **it:** rejects an automation without a trigger and an invalid component with the screen validation envelope
- **it:** rejects an edit when the user lacks project_funnels.edit for that funnel
- **it:** allows an edit when the user has project_funnels.edit for that funnel
- **it:** creates a new funnel when the posted id belongs to another frame
- **it:** dissociates the business area when business_area.id is omitted on a later save
- **it:** updates a restriction saved filter in place when the same restriction id is sent again
- **it:** replaces a renamed checklist and keeps the payload order without shifting siblings
- **it:** suffixes a duplicate screen prefix instead of rejecting it
- **it:** skips a step restriction whose target name does not exist and clears restrictions when the key is omitted
- **it:** creates a status restriction against an existing status of the same funnel
- **it:** saves a step assistant inactive and reports it when the assistant plan limit is reached
- **it:** saves an automation inactive and reports it when the automation plan limit is reached
- **it:** links step forward and backward when the screen sends the target as an object with a name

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

### `tests/Feature/Rules/ScalarFilterValueTest.php`
- **it:** accepts a single scalar as a filter value
- **it:** rejects a list or an object as a filter value

### `tests/Feature/Seeder/PopulateProjectFunnelsTest.php`
- **describe:** project funnel seeder
- **it:** should populate project funnels correctly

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

- Caderno

## project.md excerpt

```markdown
# DOP-1140 — [Config IA] 1.6 Tela de configuração de funil passa a usar os mesmos serviços

_Dumped at 2026-12-10T20:48:36-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a0a6a2-9b4c-7017-830c-428c80df4ede`
- code: `DOP-1140`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Faz a tela de configuração de funil gravar pelos mesmos serviços da API, mantendo uma única regra.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): —
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): —

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

