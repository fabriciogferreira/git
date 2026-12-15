# Gap seed — DOP-1140

- status: `ready`
- measured_at: 2026-12-15T19:16:26
- tip: `ebd241b7da0fb133d8f6cb72d948cf0c7afb6535`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1140/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1140/worktree/git/olie/cards/DOP-1140`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Http/Controllers/FunnelController.php`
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
- `app/Services/ProjectFunnel/StepAssistant/DeleteStepAssistant.php`
- `app/Services/ProjectFunnel/StepAssistant/StoreStepAssistant.php`
- `app/Services/ProjectFunnel/StepAssistant/UpdateStepAssistant.php`
- `app/Services/ProjectFunnel/StepRestriction/DeleteStepRestriction.php`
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
- **it:** rejects null required arguments on the step restriction tools with the required message
- **it:** rejects non-string direction restriction type and hierarchy scope on the write tools
- **it:** keeps validated write fields and the edit success message
- **it:** stamps activity from the loaded step funnel and keeps a missing funnel null
- **it:** keeps step assistant tools registered on a fresh ToolProvider
- **it:** rejects each missing or mistyped step-restriction tool argument
- **it:** runs index and get step-restriction tools as an agent through ToolProvider

### `tests/Feature/ProjectFunnel/CreateProjectFunnelCharacterizationTest.php`
- **describe:** create project funnel characterization (monolith POST /project-funnel)
- **it:** creates an active funnel in the current frame with the standard envelope
- **it:** creates an inactive funnel and reports objects_above_limit when the usage limit is reached
- **it:** rejects create when the user lacks project_funnels.create
- **it:** requires authentication
- **it:** fails validation when name or steps are missing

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
- **it:** keeps active step restrictions scoped and stamps activity from the loaded funnel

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
- **it:** serializes saved-filter arguments only when they are loaded
- **it:** scopes active restrictions and stamps activity from the loaded funnel
- **it:** serializes a template project without leaking the model
- **it:** serializes a funnel access entry from the precomputed flags
- **it:** serializes the funnel with its loaded graph and counters
- **it:** serializes a funnel step with its loaded relations
- **it:** serializes a form and counts its answers only when provided

### `tests/Feature/ProjectFunnel/SaveProjectFunnelConfigurationCoverageTest.php`
- **it:** boots the configuration save classes used by the screen
- **it:** saves the screen configuration and then edits tags, statuses, restrictions and assistants
- **test:** id
- **it:** keeps an existing assistant when the user cannot edit it and skips create without permission
- **it:** keeps automations when the user cannot create, update or delete them
- **test:** id
- **it:** saves a restriction inactive when the restriction plan limit is reached
- **it:** saves an inactive funnel when the funnel plan limit is reached
- **it:** covers tag, status and blocking REST paths used by the configuration services
- **it:** covers nested step, checklist, attachment, restriction and assistant routes
- **it:** covers funnel field services and the remaining screen controller actions
- **it:** lists funnels by id, filters them without view all, unlinks a project and archives an empty funnel
- **it:** assigns the first configuration order when the frame has no funnel yet
- **it:** covers the remaining configuration save branches and the uncovered service lines
- **test:** id
- **it:** covers the remaining REST branches of the configuration services
- **it:** covers the remaining uncovered branches of the configuration services
- **it:** covers the last uncovered attachment, restriction and step-delete lines
- **it:** scopes active restrictions and stamps activity from the loaded funnel
- **it:** persists restriction targets and rejects missing targets on the service
- **it:** persists the configuration fields the screen save writes and removes

### `tests/Feature/ProjectFunnel/SaveProjectFunnelConfigurationExecuteAlignTest.php`
- **it:** rejects duplicate tag name and color on save with execute validation envelope
- **it:** rejects omitting an in-use tag on save with funnel_tag_in_use
- **it:** rejects omitting an in-use status on save with funnel_status_in_use
- **it:** rejects unusable sort_config on save like StoreFunnelStep execute
- **it:** rejects a tag restriction whose target belongs to another funnel on the same frame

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
- **it:** keeps route guards, request funnel scope, and loaded filter arguments observable

## Notebook titles

- Caderno — index
- notebook_id: `01a26287-af84-72bc-a75f-03cfb6012984`
- default_page_id: `12316`
- pages: **2**
- [Página principal](./12316-p-gina-principal.md) (`12316`)
- [Como validar em produção](./12317-como-validar-em-produ-o.md) (`12317`)

## project.md excerpt

```markdown
# DOP-1140 — [Config IA] 1.6 Tela de configuração de funil passa a usar os mesmos serviços

_Dumped at 2026-12-15T17:25:50-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `01a0a6a2-9b4c-7017-830c-428c80df4ede`
- code: `DOP-1140`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Faz a tela de configuração de funil gravar pelos mesmos serviços da API, mantendo uma única regra.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Tags

_N:N project ↔ funnel tag. Branch `grupo` uses tags whose `project_funnel_id` is this dump's funnel (`286`)._

### This funnel (`286` Dev - Olie Principal)

- **Ref** (`id` 749, `project_funnel_id` 286)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Não
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): —

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

