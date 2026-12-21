# Gap seed — DOP-1291

- status: `ready`
- measured_at: 2026-12-19T16:28:33
- tip: `74db51df79fa66a5b5aefd6476c45b203ad3318e`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1291/worktree/api-main`
- worktree: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1291/worktree`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1291/worktree/git/olie/cards/DOP-1291`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[] from every changed repo (Pest, Vitest, Playwright, Cypress, other suite files). Report exactly one exit: **No tests to add** or **Tests to add** (title + description + repo/layer each). Missing front tests are gaps even when Pest is complete. Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## Repos (change-set)

- `api-main` (pest, changed, 57 path(s))
  - `app/Http/Controllers/FunnelController.php`
  - `app/Http/Controllers/FunnelsControllers/FunnelStatusController.php`
  - `app/Http/Controllers/FunnelsControllers/FunnelTagController.php`
  - `app/Http/Controllers/ProjectFunnelController.php`
  - `app/Http/Controllers/ProjectFunnelStepController.php`
  - `app/Http/Requests/ProjectFunnel/ReorderProjectFunnelsRequest.php`
  - `app/Http/Resources/ProjectFunnelResource.php`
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
  - `app/Services/ProjectFunnel/Steps/FunnelStepSortConfigRules.php`
  - `app/Services/ProjectFunnel/Steps/LinkFunnelStepAttachments.php`
  - `app/Services/ProjectFunnel/Steps/ReorderFunnelSteps.php`
  - `app/Services/ProjectFunnel/Steps/StoreFunnelStep.php`
  - `app/Services/ProjectFunnel/Steps/StoreStepChecklist.php`
  - `app/Services/ProjectFunnel/Steps/UpdateFunnelStep.php`
  - `app/Services/ProjectFunnel/StoreProjectFunnel.php`
  - `app/Services/ProjectFunnel/UpdateProjectFunnel.php`
  - `routes/applications/management.php`
  - `tests/Feature/FunnelStatus/FunnelStatusCrudTest.php`
  - `tests/Feature/FunnelStepBlocking/FunnelStepBlockingCrudTest.php`
  - … 17 more
- `olie-fronts` (front, changed, 13 path(s))
  - `packages/management/src/interfaces/IStepAssistant.ts`
  - `packages/management/src/locales/content/pt-br.json`
  - `packages/management/src/modules/funnel/services/FunnelService.ts`
  - `packages/management/src/modules/funnel/services/FunnelServices.js`
  - `packages/management/src/modules/funnel/services/StepAssistantService.ts`
  - `packages/management/src/modules/funnel/services/funnelAttachmentsRest.ts`
  - `packages/management/src/modules/funnel/services/funnelSaveRest.ts`
  - `packages/management/src/modules/funnel/services/stepAssistantRest.ts`
  - `packages/management/src/modules/funnel/views/project_funnel/components/StepAssistantModal.vue`
  - `packages/management/src/modules/funnel/views/project_funnel/forms/ProjectFunnelForm.vue`
  - `packages/management/src/modules/funnel/views/project_funnel/forms/components/FunnelAttachmentsModal.vue`
  - `packages/ui/src/utils/helper.js`
  - `packages/ui/src/utils/utilities.js`
- `backoffice` (front, clean, 0 path(s))
- `landing` (front, clean, 0 path(s))
- `websocket` (front, clean, 0 path(s))
- `olie-front-tests` (e2e, changed, 23 path(s))
  - `.cursor/rules/e2e-tiers.mdc`
  - `.cursor/rules/host-card-e2e-path.mdc`
  - `README.md`
  - `playwright.config.ts`
  - `tests/features/favorite-funnels.spec.ts`
  - `tests/features/funnel-configuration-rest-gaps.spec.ts`
  - `tests/features/funnel-configuration-screen.baseline.spec.ts`
  - `tests/features/funnel-list-improvements.spec.ts`
  - `tests/features/funnel-list.baseline.spec.ts`
  - `tests/features/link-another-funnel.baseline.spec.ts`
  - `tests/features/mobile-controls.spec.ts`
  - `tests/helpers/funnel-configuration.ts`
  - `tests/helpers/funnel-rest-stub.ts`
  - `unit/mocks/sweetalert2.ts`
  - `unit/modules/funnel/funnelAttachmentsRest.test.ts`
  - `unit/modules/funnel/funnelSaveRest.test.ts`
  - `unit/modules/funnel/funnelServiceConsumers.test.ts`
  - `unit/modules/funnel/funnelServicesConsumers.test.ts`
  - `unit/modules/funnel/sharedConsumerContracts.test.ts`
  - `unit/modules/funnel/stepAssistantRest.test.ts`
  - `unit/modules/funnel/stepAssistantServiceConsumers.test.ts`
  - `unit/utils/objectLimitsAlertConsumers.test.ts`
  - `unit/vitest.config.ts`

## App files (api-main change-set)

- `app/Http/Controllers/FunnelController.php`
- `app/Http/Controllers/FunnelsControllers/FunnelStatusController.php`
- `app/Http/Controllers/FunnelsControllers/FunnelTagController.php`
- `app/Http/Controllers/ProjectFunnelController.php`
- `app/Http/Controllers/ProjectFunnelStepController.php`
- `app/Http/Requests/ProjectFunnel/ReorderProjectFunnelsRequest.php`
- `app/Http/Resources/ProjectFunnelResource.php`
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
- `app/Services/ProjectFunnel/Steps/FunnelStepSortConfigRules.php`
- `app/Services/ProjectFunnel/Steps/LinkFunnelStepAttachments.php`
- `app/Services/ProjectFunnel/Steps/ReorderFunnelSteps.php`
- `app/Services/ProjectFunnel/Steps/StoreFunnelStep.php`
- `app/Services/ProjectFunnel/Steps/StoreStepChecklist.php`
- `app/Services/ProjectFunnel/Steps/UpdateFunnelStep.php`
- `app/Services/ProjectFunnel/StoreProjectFunnel.php`
- `app/Services/ProjectFunnel/UpdateProjectFunnel.php`

## Tests (change-set, every repo)

### `api-main` / `tests/Feature/FunnelStatus/FunnelStatusCrudTest.php` (pest)
- **it:** keeps mutation scoped production classes imported
- **it:** creates lists shows updates soft-deletes and restores a funnel status
- **it:** rejects a name and color that match a soft-deleted status and points to restoring it
- **it:** rejects an update that collides with a soft-deleted status
- **it:** returns 404 and leaves the status untouched when a write targets another funnel or frame
- **it:** rejects invalid color and duplicate name+color
- **it:** updates color and rejects colliding name+color on update
- **it:** blocks delete when a project assignment still uses the status
- **it:** keeps a deleted status step blocking without holding up a step move
- **it:** returns 404 for a status from another funnel
- **it:** returns 404 for a funnel of another frame
- **it:** denies create without project_funnels.edit permission
- **it:** denies update delete and restore without project_funnels.edit while view remains
- **it:** blocks delete when an automation component references the status
- **it:** blocks delete while a step restriction targets the status
- **it:** includes funnel_step_blockings on status show and index resources
- **it:** rejects store and update payloads that break form request rules
- **it:** defaults is_conclusive to false when omitted on store
- **it:** rejects invalid service input for every funnel status rule
- **it:** rejects a missing required service input for every funnel status rule
- **it:** names the uuid rule when frame_id is not a uuid
- **it:** denies index and show without view permission and mutate without edit
- **it:** validates funnel status services when invoked directly
- **it:** namespaces funnel status routes away from a bare statuses.* name
- **it:** force-deletes a live status and a trashed status when force is requested
- **it:** keeps the default status delete as a soft-delete and still 404s a trashed status without force

### `api-main` / `tests/Feature/FunnelStepBlocking/FunnelStepBlockingCrudTest.php` (pest)
- **it:** keeps mutation scoped production classes imported
- **it:** treats a null automation_bypass as false over HTTP
- **it:** keeps an existing automation_bypass when a later save omits it or sends null over HTTP
- **it:** rejects invalid service input for every step blocking rule
- **it:** rejects a missing required service input for every step blocking rule
- **it:** accepts an explicit null on the other of tag or status
- **it:** keeps separate step blockings for different tags and statuses on the same step
- **it:** reports a non-integer funnel step id as an integer error
- **it:** accepts a funnel step from another funnel of the same frame
- **it:** rejects a funnel step from another frame
- **it:** returns the deleted step blocking in the destroy response for a tag and a status
- **it:** names the uuid rule when frame_id is not a uuid
- **it:** lists only the step blockings of the requested tag or status
- **it:** does not create or delete step blockings through a funnel of another frame or another funnel
- **it:** creates lists and deletes step blockings for a funnel tag
- **it:** creates lists and deletes step blockings for a funnel status
- **it:** creates a blocking for a step of another funnel in the same frame
- **it:** rejects an HTTP blocking whose step belongs to another frame
- **it:** returns 404 when the parent tag belongs to another funnel
- **it:** returns 404 when the parent status belongs to another funnel
- **it:** returns 404 for step-blockings on a funnel of another frame
- **it:** returns 404 when deleting a blocking that belongs to another parent
- **it:** denies store without project_funnels.edit permission
- **it:** denies destroy without project_funnels.edit while view remains
- **it:** rejects store payloads that break form request rules
- **it:** denies index without view and destroy without edit
- **it:** validates step blocking services when invoked directly

### `api-main` / `tests/Feature/FunnelTag/FunnelTagCrudTest.php` (pest)
- **it:** keeps mutation scoped production classes imported
- **it:** creates lists shows updates soft-deletes and restores a funnel tag
- **it:** keeps a deleted tag step blocking without holding up a step move
- **it:** rejects a name and color that match a soft-deleted tag and points to restoring it
- **it:** rejects an update that collides with a soft-deleted tag
- **it:** returns 404 and leaves the tag untouched when a write targets another funnel or frame
- **it:** rejects invalid color and duplicate name+color
- **it:** updates color and rejects colliding name+color on update
- **it:** blocks delete when the tag is attached to a project
- **it:** returns 404 for a tag from another funnel
- **it:** returns 404 for a funnel of another frame
- **it:** denies create without project_funnels.edit permission
- **it:** denies update delete and restore without project_funnels.edit while view remains
- **it:** blocks delete when an automation component references the tag
- **it:** still soft-deletes when only a step restriction is cleared first
- **it:** includes funnel_step_blockings on tag show and index resources
- **it:** rejects store and update payloads that break form request rules
- **it:** rejects invalid service input for every funnel tag rule
- **it:** rejects a missing required service input for every funnel tag rule
- **it:** names the uuid rule when frame_id is not a uuid
- **it:** denies index and show without view permission and mutate without edit
- **it:** validates funnel tag services when invoked directly
- **it:** does not steal the global tags.index route name from TagController
- **it:** force-deletes a live tag and a trashed tag when force is requested
- **it:** keeps the default delete as a soft-delete and still 404s a trashed tag without force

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

### `api-main` / `tests/Feature/ProjectFunnel/FunnelStepCrudTest.php` (pest)
- **describe:** GET /project-funnels/{funnel}/steps
- **it:** lists steps of the funnel in order via FunnelStepResource
- **it:** returns 404 for a funnel of another frame
- **it:** denies list when user only has edit of another funnel (neighbor permission)
- **describe:** GET /project-funnels/{funnel}/steps/{step}
- **it:** returns one step wrapped as funnel_step
- **it:** returns 404 when the step belongs to another funnel in the same frame
- **it:** returns 404 when showing a step of a funnel from another frame
- **it:** denies show when user lacks view on the funnel (neighbor edit does not authorize)
- **describe:** POST /project-funnels/{funnel}/steps
- **it:** creates a step at the given order and pushes later steps
- **it:** appends when order is omitted
- **it:** normalizes append order to 1 when max(order) on the funnel is negative
- **it:** lets assertUniqueName on store ignore the step id that is being excepted
- **it:** validateForNewFunnel accepts a minimal payload before the funnel row exists
- **it:** validateForNewFunnel rejects an unusable sort_config
- **it:** persists form links, sibling refs, sort_config and flags on create
- **it:** rejects a duplicate name in the same funnel ignoring case
- **it:** rejects step_forward_id from another funnel
- **it:** rejects step_backward_id from another funnel
- **it:** rejects form_id from another frame
- **it:** rejects wrong types on create inputs
- **it:** rejects sort_config without arguments on create
- **it:** rejects sort_config with non-array arguments on create
- **it:** rejects empty sort_config array on create
- **it:** rejects sort_config with an unknown field on create
- **it:** rejects sort_config fields that need arguments when arguments are empty on create
- **it:** rejects sort_config whose funnel argument belongs to another frame on create
- **it:** rejects malformed sort_config argument elements on create instead of failing with 500
- **it:** rejects malformed sort_config argument elements on update and keeps the previous value
- **it:** accepts sort_config fields that need arguments when the arguments are valid on create
- **it:** rejects sort_config with missing or invalid direction on create
- **it:** rejects order below 1 on create
- **it:** denies create when user has view but not edit (neighbor permission)
- **it:** returns 404 when creating on a funnel of another frame
- **it:** treats allow_execution null as omitted and keeps the default true
- **it:** persists allow_execution false when explicitly sent
- **describe:** PATCH /project-funnels/{funnel}/steps/{step}
- **it:** updates only the fields sent
- **it:** clears nullable fields when null is sent
- **it:** updates scalar fields including sensation_amount and form flags
- **it:** persists a non-null sort_config and invokes ProjectStepOrderUpdate
- **it:** does not invoke ProjectStepOrderUpdate when sort_config is cleared
- **it:** rejects sort_config without arguments on update and keeps the previous value
- **it:** rejects sort_config fields that need arguments when arguments are empty on update and keeps the previous value
- **it:** rejects sort_config with non-array arguments on update and keeps the previous value
- **it:** rejects empty sort_config array on update and keeps the previous value
- **it:** rejects sort_config with an unknown field on update and keeps the previous value
- **it:** rejects sort_config with missing or invalid direction on update and keeps the previous value
- **it:** rejects duplicate name on update
- **it:** allows keeping the current name on update including case-only changes
- **it:** rejects wrong types on update inputs
- **it:** returns 404 for step of another funnel
- **it:** returns 404 when updating a funnel of another frame
- **it:** denies update when user has view but not edit (neighbor permission)
- **it:** rejects sensation_amount null because the column is NOT NULL
- **it:** rejects form_id from another frame on update
- **it:** rejects pointing step_forward_id or step_backward_id at itself
- **describe:** DELETE /project-funnels/{funnel}/steps/{step}
- **it:** blocks delete of the last step without force
- **it:** blocks delete of the last step even with force
- **it:** deletes the last step when the configuration save asks allow_last
- **it:** re-checks the last-step rule under the funnel lock after a concurrent sibling delete
- **it:** counts the funnel steps with a locking read so a stale snapshot cannot hide a concurrent delete
- **it:** soft-deletes a step with no impediments
- **it:** blocks delete when a project is on the step and lists the project in impediments
- **it:** blocks delete when another step references it as forward
- **it:** blocks delete when another step references it as backward
- **it:** blocks delete when a restriction targets the step
- **it:** blocks delete when an automation is linked to the step
- **it:** blocks delete when an assistant is linked to the step
- **it:** blocks delete when an active goal is linked to the step and lists the goal in impediments
- **it:** does not treat a completed goal as an impediment
- **it:** force-deletes despite an active goal and completes it via the observer
- **it:** force-deletes despite projects and unlinks the project from the funnel when it was the only linked step
- **it:** force-deletes one of two project steps without unlinking the project from the funnel
- **it:** force-deletes when a project_step row points at a project that no longer exists
- **it:** does not force-delete when force is the string false
- **it:** force does not clear forward references on other steps
- **it:** force does not cascade automations or assistants
- **it:** returns 404 when deleting from a funnel of another frame
- **it:** denies delete when user has view but not edit (neighbor permission)
- **describe:** PATCH /project-funnels/{funnel}/steps/reorder
- **it:** reorders all steps by the given id list
- **it:** rejects reorder when an id is missing
- **it:** rejects reorder when step_ids contains duplicates
- **it:** rejects reorder when an id belongs to another funnel
- **it:** returns 404 when reordering a funnel of another frame
- **it:** denies reorder when user has view but not edit (neighbor permission)
- **describe:** coverage via pointers for step request and sort trait
- **it:** keeps ReorderFunnelStepsRequest and SorterTrait FQCNs visible to the coverage Via mapper
- **it:** points funnel step hydrate params at the available-steps route
- **it:** boots AvailableModelParams end-to-end so the large-file ratchet can pass
- **it:** pins ReorderFunnelStepsRequest validation rule lists (mutation)
- **it:** pins FunnelStepResource keys including loaded relations (mutation)
- **describe:** StoreFunnelStep mutation contract
- **it:** kills StoreFunnelStep in-scope mutants via direct service asserts
- **describe:** AvailableModelParams hydrate routes for funnel config models
- **it:** points FunnelTag, FunnelStatus and FunnelStep hydrate at available-steps
- **it:** covers hydrate arms, execute paths and edge-type operators for file-raw ratchet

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

### `api-main` / `tests/Feature/ProjectFunnel/ProjectFunnelControllerTest.php` (pest)
- **describe:** REST project funnel controller
- **it:** lists the frame funnels filtered by search
- **it:** returns pagination meta the list adapter uses to merge pages
- **it:** honors the list filters for name, business area and archived funnels
- **it:** honors the list filter for funnel condition including active and inactive together
- **it:** shows the funnel with the same base representation as POST and PATCH
- **it:** returns the kanban graph with funnel view configs and trashed relations when asked
- **it:** does not show a funnel from another frame
- **it:** stores a funnel and returns it under project_funnel
- **it:** updates a funnel and returns the same representation
- **it:** archives and restores a funnel through the REST routes
- **it:** returns the funnel metrics for the requested period

### `api-main` / `tests/Feature/ProjectFunnel/ProjectFunnelRepresentationTest.php` (pest)
- **describe:** project funnel representation
- **it:** returns the same base representation on POST, PATCH and GET item
- **describe:** project funnel model helpers
- **it:** allows execution unless the flag is explicitly turned off
- **it:** exposes no extra related model pivots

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

### `api-main` / `tests/Feature/ProjectFunnel/ReorderProjectFunnelsRestTest.php` (pest)
- **describe:** REST reorder project funnels
- **it:** reorders funnels through PATCH /api/management/project-funnels/reorder
- **it:** does not treat reorder as a project funnel id on the REST update route
- **it:** rejects a missing or invalid project_funnel_ids payload
- **it:** does not change the order of a funnel from another frame
- **it:** requires authentication
- **it:** keeps the legacy POST reorder route working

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

### `api-main` / `tests/Feature/ProjectFunnel/SaveProjectFunnelConfigurationExecuteAlignTest.php` (pest)
- **it:** rejects duplicate tag name and color on save with execute validation envelope
- **it:** rejects omitting an in-use tag on save with funnel_tag_in_use
- **it:** rejects omitting an in-use status on save with funnel_status_in_use
- **it:** rejects unusable sort_config on save like StoreFunnelStep execute
- **it:** boots FunnelStepSortConfigRules assertShape for Via coverage
- **it:** rejects empty sort_config array on screen save like StoreFunnelStep execute
- **it:** rejects malformed sort_config missing arguments on screen save like StoreFunnelStep execute
- **it:** rejects a tag restriction whose target belongs to another funnel on the same frame
- **it:** persists configuration step defaults and rejects duplicate step names like execute
- **it:** keeps explicit allow_execution false on StoreFunnelStep execute coalesce default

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

### `olie-front-tests` / `tests/features/favorite-funnels.spec.ts` (playwright)
- **describe:** OS-551 favorite funnels
- **test:** star moves a funnel into Favoritos and persists the preference
- **test:** selecting a favorite bumps lastClickedAt so Favoritos stays by recency
- **test:** business-area filter narrows Favoritos and area groups
- **test:** Select filter finds a funnel across Favoritos and business-area groups

### `olie-front-tests` / `tests/features/funnel-configuration-rest-gaps.spec.ts` (playwright)
- **describe:** funnel configuration REST create gaps
- **test:** refuses to create a funnel with no steps and does not call REST
- **test:** queues a funnel attachment on create and uploads it after the REST create
- **test:** opens the edit screen of a funnel created before a nested save failure

### `olie-front-tests` / `tests/features/funnel-configuration-screen.baseline.spec.ts` (playwright)
- **describe:** funnel configuration screen baseline
- **test:** shows create screen with name, steps and create actions
- **test:** creates a funnel with one step and redirects after save
- **test:** creates a funnel with one step and a tag
- **test:** edits funnel name on the configuration screen and saves
- **test:** edits a funnel by removing a step
- **test:** rejects creating a funnel when the plan limit returns 402
- **test:** rejects two new identical tags on save with validation_errors
- **test:** rejects renaming an existing tag onto another tag name+color
- **test:** opens step restrictions modal from the edit screen

### `olie-front-tests` / `tests/features/funnel-list-improvements.spec.ts` (playwright)
- **describe:** OS-570 funnel list improvements
- **test:** non-favorites are grouped by business area instead of Geral
- **test:** clicking the star favorites without selecting the funnel

### `olie-front-tests` / `tests/features/funnel-list.baseline.spec.ts` (playwright)
- **describe:** funnel list archived filter
- **test:** hides archived funnels until the archived filter is on

### `olie-front-tests` / `tests/features/link-another-funnel.baseline.spec.ts` (playwright)
- **describe:** OS-561 link to another funnel / unlink current
- **test:** option off: save keeps project on source funnel
- **test:** option on: confirm then leave source funnel
- **test:** target === source: unlink-current control is hidden
- **test:** bulk select: option on unlinks source funnel for every selected card
- **test:** details dropdown: option on leaves source funnel for the open project only

### `olie-front-tests` / `tests/features/mobile-controls.spec.ts` (playwright)
- **describe:** DOP-1251 mobile controls
- **test:** kanban keeps funnel, Filtros and Mais ações on the phone toolbar
- **test:** project, customer and contact lists put search and Mais ações on the first row
- **test:** mobile search covers the page and the field stands off the top bar
- **test:** sidebar overlay uses the tighter padding
- **test:** settings keep space under the content and drop the Atividades shortcut
- **test:** the play control sits in the phone top bar
- **describe:** DOP-1251 desktop toolbars
- **test:** desktop kanban still shows Lista de projetos and hides the phone Filtros toggle

### `olie-front-tests` / `unit/modules/funnel/funnelAttachmentsRest.test.ts` (vitest)
- **describe:** funnel attachment REST paths
- **it:** builds the nested collection and item routes
- **it:** queues attachments only while the funnel has no id
- **it:** keeps only attachments that already have a server id for the current save payload
- **describe:** uploadQueuedFunnelAttachments
- **it:** posts each queued file and url to the nested collection after the funnel exists
- **it:** stops on the first upload failure and leaves later items unsent

### `olie-front-tests` / `unit/modules/funnel/funnelSaveRest.test.ts` (vitest)
- **it:** /
- **describe:** funnel save REST payloads
- **it:** maps nested form objects to REST header ids
- **it:** keeps only scalar step fields and maps step form_id
- **it:** builds access and template replace payloads from the form graph
- **it:** strips restriction pending flags before the nested write
- **describe:** FrameMaxLimit 402
- **it:** detects the REST limit refusal and maps it to the legacy alert keys
- **describe:** saveProjectFunnelRest
- **it:** creates the funnel on REST routes in the planned order and never posts the legacy save
- **it:** edits with explicit deletes, restore and omitted-step removal
- **it:** stops on the first failing nested request and keeps the funnel id for reload
- **it:** refuses to create a funnel with no steps before posting REST
- **it:** persists step automations, including delete_requested, through /automations
- **it:** force-deletes omitted tags and keeps archived tags that stay on the list
- **it:** persists a tag blocking that points at a step of another funnel
- **it:** stops on a 402 nested limit and keeps the funnel id

### `olie-front-tests` / `unit/modules/funnel/funnelServiceConsumers.test.ts` (vitest)
- **describe:** FunnelService — automation picker keeps the frame-wide linked list
- **it:** getLinkedAttachments still hits all_linked and returns attachments the picker groups
- **it:** getAttachments now lists one funnel, which no remaining picker calls

### `olie-front-tests` / `unit/modules/funnel/funnelServicesConsumers.test.ts` (vitest)
- **describe:** GetProjectFunnels — other screens still receive the full list
- **it:** keeps the unpaginated consumer contract for onboarding, kanban, store and term lookup
- **it:** forwards the funnel list filters the index already sends
- **it:** returns an empty project_funnels array so onboarding and kanban can count zero
- **it:** returns the failed first page so callers that check response.response still see the error
- **it:** does not hand a partial list to the store when a later page fails
- **describe:** GetProjectFunnel — kanban, edit and fast-link still read the old payload
- **it:** fast-link still gets project_funnel.steps from a single-id load
- **it:** kanban still asks for automations and still receives funnel_view_configs
- **it:** edit still asks for automations and trashed relations together
- **describe:** list archive, restore and reorder still match ProjectFunnelIndex
- **it:** archives with the id the confirm action still passes as the only argument
- **it:** restores with the same single id the list already uses
- **it:** reorders with the id array the row drag already builds
- **describe:** attachment helpers used by the funnel form still talk to nested routes
- **it:** uploads with the funnel id the modal now passes first
- **it:** edits a link without dropping name and url
- **it:** deletes with funnel id and attachment id
- **describe:** SaveProjectFunnel still returns the payload the form reads after save
- **it:** unwraps axios data and keeps project_funnel.id for queued attachments
- **describe:** unchanged FunnelServices exports keep the routes other modules already call
- **it:** GetAvailableSteps still serves automation, goals, restrictions and the assistant modal
- **it:** GetBusinessAreas still serves the frame funnel screens
- **it:** GetStepAttachments still serves the automation content picker
- **it:** CloneFunnel still posts the payload FunnelCloneModal already sends
- **it:** GetProjectsByForecastDates still posts the calendar payload

### `olie-front-tests` / `unit/modules/funnel/sharedConsumerContracts.test.ts` (vitest)
- **describe:** other consumers still call the shared funnel APIs the way they did
- **it:** onboarding still counts GetProjectFunnels().project_funnels
- **it:** kanban still loads the full list and the show payload with automations
- **it:** fast-link still reads project_funnel.steps from GetProjectFunnel(id)
- **it:** funnel edit still loads GetProjectFunnel(id, true, true) and reads project_funnel
- **it:** funnel index still lists, archives, restores and reorders through the shared helpers
- **it:** project store still commits the project_funnels array other screens read
- **it:** UPDATE_PROJECT_FUNNELS
- **it:** project tab and invites still load funnels through the store action
- **it:** SetProjectTerm still finds the funnel inside the full GetProjectFunnels list
- **describe:** attachment, assistant and limit consumers keep their call shapes
- **it:** automation content picker still loads linked funnel attachments in one call
- **it:** frame AI tab still lists assistants with all(query) and opens the shared modal
- **it:** logs modal and kanban manual execution keep the operational assistant calls
- **it:** shared assistant modal resolves the funnel for both the form step and the frame tab
- **it:** funnel attachments modal passes the funnel id the nested helpers now require
- **it:** automation modal still calls objectLimitsAlert with a single argument
- **it:** funnel form is the only caller that overrides the limit title

### `olie-front-tests` / `unit/modules/funnel/stepAssistantRest.test.ts` (vitest)
- **describe:** step assistant REST paths
- **it:** builds the nested collection and item routes
- **it:** keeps operational log and frame index routes
- **describe:** nestedStepAssistantConfigPayload
- **it:** sends only config fields and omits the immutable step id
- **describe:** resolveStepAssistantFunnelId
- **it:** prefers the funnel already loaded on the assistant step
- **it:** falls back to the selected funnel form step
- **it:** finds the funnel that owns the chosen step on the frame tab
- **it:** ignores the previous assistant step when the chosen step changed
- **it:** returns null when the funnel cannot be resolved
- **describe:** shouldRecreateAssistantOnStepChange
- **it:** recreates only when an existing assistant moves to another step
- **describe:** hasStepAssistantResultDestination
- **it:** requires media or a dynamic form destination

### `olie-front-tests` / `unit/modules/funnel/stepAssistantServiceConsumers.test.ts` (vitest)
- **describe:** StepAssistantService — operational consumers keep the old routes
- **it:** frame AI tab still lists with all(queryString) and reads response.data
- **it:** automation execute-manually action still loads with all() and all(query)
- **it:** logs modal still calls getExecutionLogs(stepId, query) and reads response.data
- **it:** kanban manual execution still posts project_id to the operational route
- **describe:** StepAssistantService — nested CRUD the shared modal uses on both screens
- **it:** creates on the nested collection and strips the immutable step id from the body
- **it:** updates and deletes on the nested item route the frame modal also resolves

### `olie-front-tests` / `unit/utils/objectLimitsAlertConsumers.test.ts` (vitest)
- **describe:** objectLimitsAlert — automation still uses the one-argument call
- **it:** keeps the default title and does not leak titleKey into Swal
- **it:** does nothing when the list is empty, same as before the funnel title option
- **it:** still spreads extra Swal options when the funnel form passes refused_title

## Notebook titles

- Caderno — index
- notebook_id: `01a20f25-24a6-71de-92e3-73aa34a5d63a`
- default_page_id: `11603`
- pages: **2**
- [Página principal](./11603-p-gina-principal.md) (`11603`)
- [Detalhes técnicos](./11604-detalhes-t-cnicos.md) (`11604`)

## project.md excerpt

```markdown
# DOP-1291 — [Config IA] 1.14 Front da configuração de funil passa a usar as rotas REST e as rotas antigas ficam obsoletas

_Dumped at 2026-12-19T13:32:48-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `01a20f24-f83d-71ff-8766-c76e2a7e3238`
- code: `DOP-1291`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Branch

- `feature/DOP-1291-funnel-config-rest-routes` (from [`media.md`](./media.md) timeline; do not fetch form 394)

## Description

Troca as chamadas antigas da tela de configuração de funil pelas novas rotas REST e marca as antigas como obsoletas.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Tags

_N:N project ↔ funnel tag. Branch `grupo` uses tags whose `project_funnel_id` is this dump's funnel (`286`)._

### This funnel (`286` Dev - Olie Principal)

- **Ref** (`id` 749, `project_funnel_id` 286)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): —
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): —

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

