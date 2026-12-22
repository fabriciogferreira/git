# Gap seed — DOP-1140

- status: `ready`
- measured_at: 2026-12-22T14:44:51
- tip: `cf529cb98eae0c5560c5fcf739d702e0bc1af52d`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1140/worktree/api-main`
- worktree: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1140/worktree`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1140/worktree/git/olie/cards/DOP-1140`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[] from every changed repo (Pest, Vitest, Playwright, Cypress, other suite files). Report exactly one exit: **No tests to add** or **Tests to add** (title + description + repo/layer each). Missing front tests are gaps even when Pest is complete. Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## Repos (change-set)

- `api-main` (pest, changed, 49 path(s))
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
  - `app/Services/ProjectFunnel/GetFunnelStatusUsages.php`
  - `app/Services/ProjectFunnel/GetFunnelTagUsages.php`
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
  - `app/Services/ProjectFunnel/Steps/FunnelStepSortConfigRules.php`
  - `app/Services/ProjectFunnel/Steps/LinkFunnelStepAttachments.php`
  - `app/Services/ProjectFunnel/Steps/ReorderFunnelSteps.php`
  - `app/Services/ProjectFunnel/Steps/StoreFunnelStep.php`
  - `app/Services/ProjectFunnel/Steps/StoreStepChecklist.php`
  - `app/Services/ProjectFunnel/Steps/UpdateFunnelStep.php`
  - `app/Services/ProjectFunnel/StoreProjectFunnel.php`
  - `app/Services/ProjectFunnel/UpdateProjectFunnel.php`
  - `routes/applications/management.php`
  - `tests/Feature/Mcp/Tools/StepAssistantToolsTest.php`
  - `tests/Feature/Mcp/Tools/StepRestrictionToolsTest.php`
  - `tests/Feature/ProjectFunnel/CreateProjectFunnelCharacterizationTest.php`
  - `tests/Feature/ProjectFunnel/CreateProjectFunnelSaveCharacterizationTest.php`
  - `tests/Feature/ProjectFunnel/FunnelControllerTest.php`
  - `tests/Feature/ProjectFunnel/FunnelLabelColorTest.php`
  - … 9 more
- `olie-fronts` (front, changed, 4 path(s))
  - `packages/management/src/locales/content/pt-br.json`
  - `packages/management/src/modules/billing/views/invoice/invoice_pay_wizard/PaymentSection.vue`
  - `packages/management/src/modules/billing/views/subscription/subscription_wizard_modal/SeatSelectionStep.vue`
  - `packages/ui/src/utils/utilities.js`
- `backoffice` (front, clean, 0 path(s))
- `landing` (front, clean, 0 path(s))
- `websocket` (front, clean, 0 path(s))
- `olie-front-tests` (e2e, clean, 0 path(s))

## App files (api-main change-set)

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
- `app/Services/ProjectFunnel/GetFunnelStatusUsages.php`
- `app/Services/ProjectFunnel/GetFunnelTagUsages.php`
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
- `app/Services/ProjectFunnel/Steps/FunnelStepSortConfigRules.php`
- `app/Services/ProjectFunnel/Steps/LinkFunnelStepAttachments.php`
- `app/Services/ProjectFunnel/Steps/ReorderFunnelSteps.php`
- `app/Services/ProjectFunnel/Steps/StoreFunnelStep.php`
- `app/Services/ProjectFunnel/Steps/StoreStepChecklist.php`
- `app/Services/ProjectFunnel/Steps/UpdateFunnelStep.php`
- `app/Services/ProjectFunnel/StoreProjectFunnel.php`
- `app/Services/ProjectFunnel/UpdateProjectFunnel.php`

## Tests (change-set, every repo)

### `api-main` / `tests/Feature/Mcp/Tools/StepAssistantToolsTest.php` (pest)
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

### `api-main` / `tests/Feature/Mcp/Tools/StepRestrictionToolsTest.php` (pest)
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

### `api-main` / `tests/Feature/ProjectFunnel/CreateProjectFunnelCharacterizationTest.php` (pest)
- **describe:** create project funnel characterization (monolith POST /project-funnel)
- **it:** creates an active funnel in the current frame with the standard envelope
- **it:** creates an inactive funnel and reports objects_above_limit when the usage limit is reached
- **it:** rejects create when the user lacks project_funnels.create
- **it:** requires authentication
- **it:** fails validation when name or steps are missing

### `api-main` / `tests/Feature/ProjectFunnel/CreateProjectFunnelSaveCharacterizationTest.php` (pest)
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
- **it:** saves a funnel that already holds legacy duplicates without changing them

### `api-main` / `tests/Feature/ProjectFunnel/FunnelControllerTest.php` (pest)
- **describe:** legacy project funnel routes handled by FunnelController
- **it:** keeps POST delete-funnel archiving an empty funnel and returning it
- **it:** keeps GET get-project-funnels listing funnels matching the search term
- **it:** keeps GET get-project-funnels returning only the funnel requested by id
- **it:** keeps POST project-funnel-link-toggle linking a project to a funnel with steps
- **it:** keeps POST update-project-funnel-status assigning the status to the project funnel
- **it:** keeps POST restore-funnel restoring an archived funnel
- **it:** keeps POST project-funnels/reorder assigning positions from the listed keys
- **it:** keeps POST clone-funnel returning a new funnel copy with the requested name
- **it:** keeps POST update-required-step-attachment toggling the watch flag of a step attachment
- **it:** rejects update-required-step-attachment without a valid id or watch flag
- **it:** keeps POST toggle-funnel-tag attaching and then detaching a tag from a project
- **describe:** legacy project funnel save branches
- **it:** keeps PATCH project-funnel merging omitted fields from the stored funnel
- **it:** regenerates the prefix when a stored funnel receives a different caller prefix
- **it:** keeps the template projects linked to the funnel when saving
- **it:** links an unattached funnel attachment to the saved funnel
- **it:** associates the business area sent on save and dissociates it when the payload omits it
- **it:** saves the sensation amount and the allow_execution flag of a step

### `api-main` / `tests/Feature/ProjectFunnel/FunnelLabelColorTest.php` (pest)
- **it:** creates a tag without color
- **it:** creates a status without color nor is_conclusive
- **it:** keeps the color and is_conclusive of an existing status sent without them
- **it:** keeps the color of an existing tag sent without it
- **it:** still clears the color of a status sent with color null

### `api-main` / `tests/Feature/ProjectFunnel/PatchProjectFunnelTest.php` (pest)
- **describe:** PATCH /project-funnel keeps what is omitted
- **it:** renames the funnel and keeps everything else
- **it:** renames a step sent with only id and name and keeps its configuration
- **it:** updates a tag without funnel_step_blockings and keeps its blockings
- **it:** updates a status without color or blockings and keeps them
- **it:** keeps archived tags and statuses
- **it:** restores an archived tag sent with only its id and action
- **it:** accepts an empty patch as a no-op
- **describe:** PATCH /project-funnel still clears what is sent explicitly
- **it:** clears funnel fields sent as null or false
- **it:** clears step fields sent as null, false or empty
- **it:** treats a sent steps list as the full list and removes the steps left out
- **it:** removes tag blockings sent as an empty list
- **it:** replaces the access list when it is sent
- **it:** adds a new step sent without id
- **describe:** PATCH /project-funnel guards
- **it:** requires the funnel id
- **it:** answers 404 for a funnel of another frame and leaves it untouched
- **it:** answers 404 for a funnel id that does not exist
- **it:** forbids users without the funnel edit permission
- **it:** ignores a step id from another funnel and creates it as a new step
- **describe:** POST /project-funnel keeps the full-replace contract
- **it:** still clears the funnel form, step sort config and blockings when they are omitted

### `api-main` / `tests/Feature/ProjectFunnel/ProjectFunnelResourcesTest.php` (pest)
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

### `api-main` / `tests/Feature/ProjectFunnel/SaveProjectFunnelConfigurationCoverageTest.php` (pest)
- **it:** boots the configuration save classes used by the screen
- **it:** saves the screen configuration and then edits tags, statuses, restrictions and assistants
- **test:** id
- **it:** keeps an existing assistant when the user cannot edit it and skips create without permission
- **it:** keeps automations when the user cannot create, update or delete them
- **it:** saves a restriction inactive when the restriction plan limit is reached
- **it:** saves an inactive funnel when the funnel plan limit is reached
- **it:** covers tag, status and blocking REST paths used by the configuration services
- **it:** covers nested step, checklist, attachment, restriction and assistant routes
- **it:** covers funnel field services and the remaining screen controller actions
- **it:** lists funnels by id, filters them without view all, unlinks a project and archives an empty funnel
- **it:** assigns the first configuration order when the frame has no funnel yet
- **it:** covers the remaining configuration save branches and the uncovered service lines
- **it:** covers the remaining REST branches of the configuration services
- **it:** covers the remaining uncovered branches of the configuration services
- **it:** covers the last uncovered attachment, restriction and step-delete lines
- **it:** scopes active restrictions and stamps activity from the loaded funnel
- **it:** persists restriction targets and rejects missing targets on the service
- **it:** persists the configuration fields the screen save writes and removes
- **it:** covers persistConfigurationTag and persistConfigurationStatus wrappers
- **it:** kills screen-save defaults, business area toggle, omitted steps and execute allow_execution
- **it:** keeps unchanged restriction targets for enum, string, status and step-name payloads
- **it:** kills remaining configuration-save mutation survivors
- **it:** covers remaining persist branches left untested after the last mutation measure
- **it:** covers remaining in-scope persist lines after the latest mutation measure
- **it:** covers remaining untested save, persist and restriction branches after the last mutation measure
- **it:** covers remaining untested uniqueness, default and response branches after mutation
- **it:** covers remaining untested persist, order, restriction and response lines after mutation
- **it:** covers remaining untested status, tag, automation and restriction lines after mutation
- **it:** covers remaining untested persist casts, order, automation load and restriction params after mutation
- **it:** covers remaining untested omit, automation delete, filter persist and response loads after mutation
- **it:** covers remaining untested status wrappers, filter create path and step target compares after mutation
- **it:** covers remaining untested persist branches, rollback, attachments and status casts after mutation
- **it:** covers remaining untested persist deletes, step order, checklists and restriction keeps after mutation
- **it:** covers remaining untested template persist, automation limit retry and restriction load after mutation
- **it:** covers remaining untested omitted status recreate, step order and restriction type change after mutation
- **it:** covers remaining untested swapped step order, assistant update and filter persist after mutation
- **it:** covers remaining untested response loads, automation components and filter rewrite after mutation
- **it:** kills remaining in-scope persist mutants in one configuration batch
- **it:** kills remaining persist name-lookup and over-limit automation mutants
- **it:** kills remaining sort-shape and restriction-limit update mutants
- **it:** kills remaining unchanged legacy tag and step target mutants

### `api-main` / `tests/Feature/ProjectFunnel/SaveProjectFunnelConfigurationExecuteAlignTest.php` (pest)
- **it:** rejects duplicate tag name and color on save with execute validation envelope
- **it:** rejects two statuses with the same name and color on save
- **it:** still rejects renaming a status onto a sibling with the same name and color
- **it:** rejects omitting an in-use tag on save with funnel_tag_in_use
- **it:** rejects omitting an in-use status on save with funnel_status_in_use
- **it:** rejects unusable sort_config on save like StoreFunnelStep execute
- **it:** boots FunnelStepSortConfigRules assertShape for Via coverage
- **it:** rejects empty sort_config array on screen save like StoreFunnelStep execute
- **it:** rejects malformed sort_config missing arguments on screen save like StoreFunnelStep execute
- **it:** rejects a tag restriction whose target belongs to another funnel on the same frame
- **it:** persists configuration step defaults and rejects duplicate step names like execute
- **it:** keeps explicit allow_execution false on StoreFunnelStep execute coalesce default
- **it:** saves a legacy funnel without changes when statuses collide with a trashed twin
- **it:** saves a legacy funnel without changes when tags share a name and a null color
- **it:** saves an unchanged step whose sibling name differs only by case
- **it:** still rejects renaming a step onto a sibling name that differs only by case
- **it:** saves a legacy restriction whose target belongs to another funnel when the target is unchanged
- **it:** still rejects changing a restriction target to a tag from another funnel
- **it:** still rejects renaming a tag onto a sibling with the same name and null color
- **it:** keeps a legacy funnel savable through PATCH when uniqueness would otherwise fail
- **it:** rejects a new step blocking whose step belongs to another funnel on the same frame
- **it:** saves a legacy tag blocking that already points at another funnel when the blocking is unchanged
- **it:** does not attach an orphan funnel attachment from another frame through persistConfigurationAttachments
- **it:** replaces a tag with another identical tag in the same save
- **it:** replaces a status with another identical status in the same save
- **it:** keeps an omitted unused tag when a later uniqueness check fails on the same save
- **it:** loads step forward and backward relations after configuration links
- **it:** force-deletes an archived tag omitted after a later save and frees the name
- **it:** force-deletes an archived status omitted after a later save and frees the name
- **it:** reuses a step name after omitting the previous step on the same save
- **it:** renames a remaining step onto a name freed by omitting another step on the same save
- **it:** swaps two step names on the same save
- **it:** still rejects two equal step names in the screen-save payload
- **it:** still rejects renaming a step onto a sibling that keeps the same name
- **it:** swaps name and color between two statuses on the same save
- **it:** rejects omitting an archived tag that is still attached to a project
- **it:** rejects omitting an archived status that is still referenced by an automation

### `api-main` / `tests/Feature/ProjectFunnel/SaveProjectFunnelTest.php` (pest)
- **describe:** create project funnel with help text in step
- **it:** should create a project funnel with steps having help text and null values
- **describe:** save project funnel tags
- **it:** should create funnel tags correctly
- **it:** should update funnel tags correctly
- **it:** should not update a tag that is soft-deleted
- **it:** should permanently delete tag when not included in payload
- **it:** should create and manage step blockings correctly
- **it:** should reject step blockings for a step from another project funnel
- **it:** should archive a tag (soft delete)
- **it:** should restore an archived tag
- **describe:** save project funnel status
- **it:** should create funnel status correctly
- **it:** should update funnel status correctly
- **it:** should not edit a funnel status that is soft-deleted
- **it:** should permanently delete funnel status if not included in payload
- **it:** should create and manage step blockings correctly for statuses
- **it:** should reject step blockings for a step from another project funnel (statuses)
- **it:** should archive a funnel status (soft delete)
- **it:** should restore an archived funnel status
- **describe:** save show cost info
- **it:** should create a project funnel with show_cost_info default true when not sent
- **it:** should create a project funnel with show_cost_info false when sent
- **it:** should update show_cost_info when re-saving the funnel
- **describe:** save project funnel prefix
- **it:** should create a project funnel with custom prefix when provided
- **it:** should update prefix when editing funnel and prefix is sent
- **describe:** save project funnel access sync
- **it:** grants listed access on create and clears it when access is omitted on a full save

### `api-main` / `tests/Feature/ProjectFunnel/UpdateProjectFunnelTest.php` (pest)
- **describe:** PUT /api/management/project-funnels/{id} (UpdateProjectFunnel)
- **it:** should update funnel_config_template_id
- **it:** returns the updated funnel through the resource shape
- **it:** should unset funnel_config_template_id
- **it:** accepts PATCH with the same template_id contract
- **it:** no-ops successfully when funnel_config_template_id is omitted
- **it:** should fail when funnel_config_template_id does not belong to project_funnel
- **it:** fails validation for a non-integer funnel_config_template_id
- **it:** fails validation for an unknown funnel_config_template_id
- **it:** fails validation when funnel_config_template_id is 0
- **it:** prevents unauthorized users from updating project funnel
- **it:** rejects update when the user only has edit on a neighboring funnel
- **it:** returns 404 for a funnel from another frame
- **it:** returns 404 for an unknown project funnel id
- **it:** requires authentication
- **it:** updates scalar name and boolean flags without touching omitted fields
- **it:** updates prefix via GenerateFunnelAcronym when provided
- **it:** passes frame context and exclude id into GenerateFunnelAcronym when setting prefix
- **it:** updates project_term, show_cost_info, and allow_execution
- **it:** rejects an invalid prefix and keeps the previous value
- **it:** rejects malformed project_term payloads and keeps the previous value
- **it:** ignores hostile steps and tags and only applies scalar changes
- **it:** accepts frame-scoped business_area_id and form_id
- **it:** rejects foreign-frame business_area_id and form_id
- **it:** returns 402 when activating a funnel would exceed the usage limit
- **it:** deactivates even when the frame is already at its funnel limit
- **describe:** step
- **describe:** sort_config
- **it:** should update from x to y
- **it:** should call the service 
- **it:** shouldn't call the service 
- **it:** fails because validations
- **describe:** ProjectFunnelRequest funnel_config_template_id closure
- **it:** returns early when the custom rule receives null
- **describe:** UpdateProjectFunnel service contract
- **it:** leaves the funnel untouched when only the identifiers are sent
- **it:** treats null on NOT NULL fields as an omitted value
- **it:** accepts an empty prefix as a no-op
- **it:** clears nullable references and project_term when null is sent
- **it:** rejects invalid input for every service rule and keeps the funnel unchanged
- **it:** requires the frame and funnel identifiers
- **it:** rejects business areas, forms and templates that do not belong to the frame or funnel
- **it:** rejects numeric-looking business area, form and template ids
- **describe:** ProjectFunnelRequest rules over HTTP
- **it:** keeps optional fields nullable and partial updates valid
- **it:** rejects invalid values for each request rule with a validation error on that field
- **describe:** UpdateProjectFunnel / ProjectFunnelRequest rule pins (mutation)
- **it:** pins UpdateProjectFunnel validation rule lists
- **it:** pins ProjectFunnelRequest validation rule lists
- **it:** writes configuration-screen fields through UpdateProjectFunnel::persistConfigurationFields

### `api-main` / `tests/Feature/StepRestriction/StepRestrictionCrudTest.php` (pest)
- **it:** keeps mutation scoped production classes imported
- **it:** snapshots validation rules on step-restriction services
- **it:** lists filter_objects rules and required_if targets on form requests
- **it:** throws when step-restriction services are called without required keys
- **it:** validates identifier types at the delete service boundary
- **it:** creates lists shows updates and hard-deletes a step-type restriction
- **it:** rejects execute targets outside the funnel with the same domain messages as the screen save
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
- **it:** persists configuration-screen restrictions with name targets, filters, updates and omit-delete
- **it:** kills persist restriction mutation survivors with string targets, filters and omit-delete
- **it:** covers persist restriction branches for unchanged targets, type change, empty filters and plan limit
- **it:** covers remaining persist restriction lines with enum types omitted filters and cleared targets
- **it:** covers remaining persist restriction comparisons with string types and omitted targets
- **it:** covers remaining persist restriction unchanged targets, active cast and plan-limit retry
- **it:** covers remaining persist restriction name lookup, filter defaults and omitted tag targets
- **it:** covers remaining persist restriction type changes, empty filters and omitted status targets
- **it:** covers remaining persist restriction null targets, name lookup and plan-limit retry
- **it:** covers remaining persist restriction filter update, active cast and omitted tag targets
- **it:** covers remaining persist restriction filter create path and numeric step targets
- **it:** covers remaining persist restriction status keep, empty filter and plan-limit merge
- **it:** covers remaining persist restriction unchanged tag status and unknown step name
- **it:** covers remaining persist restriction load, tag null targets and plan-limit inactive
- **it:** covers remaining persist restriction direction, active cast and type change
- **it:** covers remaining persist restriction filter flag, direction and same tag keep
- **it:** covers remaining persist restriction status init, type identity and filter rewrite
- **it:** kills remaining persist restriction mutants in one batch
- **it:** kills remaining persist restriction limit-update mutant
- **it:** keeps unchanged deleted tag status and step targets on persist

### `api-main` / `tests/Service/ProjectFunnel/GetFunnelStatusUsagesTest.php` (pest)
- **it:** requires a funnel_status argument
- **it:** reports not in use when the status has no external references
- **it:** lists projects whose funnel assignment still has the status
- **it:** lists step restrictions that target the status
- **it:** lists automations whose components still reference an archived status
- **it:** lists automations whose components reference the status
- **it:** builds a funnel_status_in_use exception with the usages payload

### `api-main` / `tests/Service/ProjectFunnel/GetFunnelTagUsagesTest.php` (pest)
- **it:** requires a funnel_tag argument
- **it:** reports not in use when the tag has no external references
- **it:** lists projects that still have an archived tag attached
- **it:** lists projects that still have the tag attached
- **it:** lists step restrictions that target the tag
- **it:** lists automations whose components still reference an archived tag
- **it:** lists automations whose components reference the tag
- **it:** builds a funnel_tag_in_use exception with the usages payload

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

_Dumped at 2026-12-22T14:13:25-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `01a0a6a2-9b4c-7017-830c-428c80df4ede`
- code: `DOP-1140`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Branch

- `feature/DOP-1140-funnel-config-unified-api` (from [`media.md`](./media.md) timeline; do not fetch form 394)

## Description

Faz a tela de configuração de funil gravar pelos mesmos serviços da API, mantendo uma única regra.

## Current funnel step

- `1451` Corrigir (catalog: **Corrigir**)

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

