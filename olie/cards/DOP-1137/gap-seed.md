# Gap seed — DOP-1137

- status: `ready`
- measured_at: 2026-12-01T16:47:01
- tip: `94df3daa72f05138a63c8bd918333517446bf0ad`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1137/worktree/api-main`
- spec_dir: `/home/fabricio/git/olie/cards/DOP-1137`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Exceptions/Services/ProjectFunnel/ArchiveProjectFunnelException.php`
- `app/Exceptions/Services/ProjectFunnel/FunnelSteps/DeleteFunnelStepException.php`
- `app/Http/Controllers/FunnelController.php`
- `app/Http/Controllers/ProjectFunnelController.php`
- `app/Http/Controllers/ProjectFunnelStepController.php`
- `app/Http/Requests/ProjectFunnel/ReorderFunnelStepsRequest.php`
- `app/Http/Requests/ProjectFunnel/StoreFunnelStepRequest.php`
- `app/Http/Requests/ProjectFunnel/UpdateFunnelStepRequest.php`
- `app/Http/Requests/ProjectFunnelRequest.php`
- `app/Http/Requests/StoreProjectFunnelRequest.php`
- `app/Http/Resources/Collections/FunnelStepsCollection.php`
- `app/Http/Resources/FunnelStepResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelAccessResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelAttachmentResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelStatusResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelStepBlockingResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelTagResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelViewConfigResource.php`
- `app/Http/Resources/ProjectFunnel/StepAssistantResource.php`
- `app/Http/Resources/ProjectFunnel/StepAttachmentResource.php`
- `app/Http/Resources/ProjectFunnel/StepChecklistResource.php`
- `app/Http/Resources/ProjectFunnel/StepRestrictionResource.php`
- `app/Http/Resources/ProjectFunnel/TemplateProjectResource.php`
- `app/Http/Resources/ProjectFunnelResource.php`
- `app/Mcp/Servers/ManagementServer.php`
- `app/Mcp/Tools/ArchiveProjectFunnelTool.php`
- `app/Mcp/Tools/Concerns/HasFunnelStepOutputSchema.php`
- `app/Mcp/Tools/Concerns/HasFunnelStepWriteSchema.php`
- `app/Mcp/Tools/CreateFunnelStepTool.php`
- `app/Mcp/Tools/CreateProjectFunnelTool.php`
- `app/Mcp/Tools/DeleteFunnelStepTool.php`
- `app/Mcp/Tools/EditFunnelStepTool.php`
- `app/Mcp/Tools/EditProjectFunnelTool.php`
- `app/Mcp/Tools/GetFunnelStepTool.php`
- `app/Mcp/Tools/IndexFunnelStepsTool.php`
- `app/Mcp/Tools/ReorderFunnelStepsTool.php`
- `app/Mcp/Tools/ReorderProjectFunnelsTool.php`
- `app/Mcp/Tools/RestoreProjectFunnelTool.php`
- `app/Models/FunnelStep.php`
- `app/Services/AI/Providers/ToolProvider.php`
- `app/Services/ProjectFunnel/ArchiveProjectFunnel.php`
- `app/Services/ProjectFunnel/GetProjectFunnel.php`
- `app/Services/ProjectFunnel/GetProjectFunnelConfiguration.php`
- `app/Services/ProjectFunnel/ReorderProjectFunnels.php`
- `app/Services/ProjectFunnel/RestoreProjectFunnel.php`
- `app/Services/ProjectFunnel/Steps/DeleteFunnelStep.php`
- `app/Services/ProjectFunnel/Steps/FunnelStepSortConfigRules.php`
- `app/Services/ProjectFunnel/Steps/GetFunnelStep.php`
- `app/Services/ProjectFunnel/Steps/GetFunnelSteps.php`
- `app/Services/ProjectFunnel/Steps/ReorderFunnelSteps.php`
- `app/Services/ProjectFunnel/Steps/StoreFunnelStep.php`
- `app/Services/ProjectFunnel/Steps/UpdateFunnelStep.php`
- `app/Services/ProjectFunnel/StoreProjectFunnel.php`
- `app/Services/ProjectFunnel/UpdateProjectFunnel.php`
- `app/Services/ProjectStep/ProjectStepOrderUpdate.php`
- `app/Services/System/AvailableModelParams.php`
- `app/Utils/QueryingModels/QueryingClasses/Traits/SorterTrait.php`

## Tests (change-set)

### `tests/Feature/Mcp/Tools/ArchiveProjectFunnelHttpParityTest.php`
- **describe:** archive MCP ↔ HTTP parity
- **it:** mirrors the archive happy path on both the MCP tool and the REST route
- **it:** mirrors the archive-with-projects domain error on both the MCP tool and the REST route

### `tests/Feature/Mcp/Tools/ArchiveProjectFunnelToolTest.php`
- **describe:** archive-project-funnel-tool
- **it:** archives an empty project funnel of the current frame
- **it:** rejects archive when the funnel still has linked projects
- **it:** defines hasLinkedProjects with slug and HTTP 422
- **it:** does not archive a funnel from another frame
- **it:** denies archive without project_funnels.edit on the funnel
- **it:** denies archive when the user only has edit on a neighboring funnel
- **it:** rejects a missing project_funnel_id payload
- **it:** rejects a non-integer project_funnel_id payload
- **it:** exposes project_funnel_id in failureContext
- **it:** declares input schema for archive
- **it:** validates frame_id and project_funnel_id in ArchiveProjectFunnel rules
- **it:** requires valid input when archiving via the service
- **it:** archives via ArchiveProjectFunnel service directly

### `tests/Feature/Mcp/Tools/CreateProjectFunnelToolTest.php`
- **describe:** create-project-funnel-tool
- **it:** applies default boolean flags when optional booleans are omitted
- **it:** generates a unique prefix from the name when prefix is omitted
- **it:** suffixes the generated prefix when the same name already exists in the frame
- **it:** persists an explicit prefix that differs from the acronym generated from the name
- **it:** appends the funnel at the end of the frame order list
- **it:** creates a scalar funnel in the current frame
- **it:** creates with optional scalar flags and frame-scoped foreign keys
- **it:** still creates an inactive funnel when the active usage limit is full
- **it:** returns usage limit error when active create exceeds quota
- **it:** denies create without project_funnels.create
- **it:** denies create when the user only has edit on an existing funnel
- **it:** rejects foreign-frame form_id and business_area_id
- **it:** rejects a missing name payload
- **it:** requires at least one step
- **it:** rejects an empty steps array
- **it:** rolls back when StoreFunnelStep rejects sort_config after the funnel is saved
- **it:** rolls back prior steps when a later step_forward_id is invalid
- **it:** rejects duplicate step names in the create payload
- **it:** mirrors HTTP create with steps in the same frame
- **it:** rejects a prefix longer than ten characters
- **it:** rejects invalid prefix, condition, and typed optional fields
- **it:** persists required steps from the MCP payload
- **it:** exposes name in failureContext
- **it:** accepts null for optional scalar fields
- **it:** declares input schema properties for create

### `tests/Feature/Mcp/Tools/EditProjectFunnelToolTest.php`
- **describe:** edit-project-funnel-tool
- **it:** partially updates scalars on a funnel in the current frame
- **it:** clears nullable scalars when null is sent
- **it:** accepts null for boolean flags and keeps current values
- **it:** accepts null for name and condition and keeps current NOT NULL values
- **it:** clears funnel_config_template_id when null is sent
- **it:** clears project_term when null is sent
- **it:** updates prefix and echoes it in the structured response
- **it:** updates boolean flags and project term in the current frame
- **it:** deactivates the funnel when condition is set to inactive
- **it:** keeps the edited funnel own prefix when re-saving the same acronym
- **it:** uniquifies prefix when another funnel already uses the same acronym
- **it:** updates funnel_config_template_id belonging to the funnel
- **it:** rejects funnel_config_template_id that belongs to another funnel
- **it:** returns usage limit error when activating exceeds quota
- **it:** denies edit without project_funnels.edit.{id}
- **it:** denies edit when the user only has edit on a neighboring funnel
- **it:** returns not found for a funnel from another frame
- **it:** rejects foreign-frame form_id and business_area_id
- **it:** rejects a missing project_funnel_id
- **it:** rejects a non-integer project_funnel_id payload
- **it:** rejects an empty name when name is present
- **it:** rejects invalid prefix, condition, and typed optional fields
- **it:** exposes project_funnel_id in failureContext
- **it:** declares input schema properties for edit

### `tests/Feature/Mcp/Tools/FunnelStepToolsTest.php`
- **describe:** index and get funnel step tools
- **it:** lists steps in the same order as the HTTP index
- **it:** returns the same step payload as HTTP show
- **it:** does not find a funnel from another frame
- **it:** does not get a step when the funnel belongs to another frame
- **it:** denies index when user only has edit of another funnel (neighbor permission)
- **it:** denies get when user only has edit of another funnel (neighbor permission)
- **it:** does not get a step that belongs to another funnel in the same frame
- **describe:** create funnel step tool
- **it:** denies create when the user only has view (neighbor permission does not authorize)
- **it:** creates a step matching HTTP create including order push
- **it:** appends when order is omitted
- **it:** persists allow_execution false when explicitly sent
- **it:** treats allow_execution null as omitted and keeps the default true
- **it:** persists form links, sibling refs, sort_config and flags on create
- **it:** rejects step_backward_id from another funnel
- **it:** rejects wrong type for sort_config
- **it:** rejects sort_config without arguments on create
- **it:** rejects sort_config with non-array arguments on create
- **it:** rejects empty sort_config array on create
- **it:** rejects sort_config with an unknown field on create
- **it:** rejects sort_config with missing or invalid direction on create
- **it:** does not create on a funnel from another frame
- **it:** rejects form_id from another frame
- **it:** rejects null name without changing the funnel
- **it:** rejects wrong type for order
- **it:** rejects order below 1 on create
- **it:** rejects a duplicate name in the same funnel ignoring case
- **it:** rejects step_forward_id from another funnel
- **describe:** edit funnel step tool
- **it:** patches the same fields as HTTP and keeps omitted values
- **it:** persists a non-null sort_config and invokes ProjectStepOrderUpdate
- **it:** rejects sort_config without arguments on edit and keeps the previous value
- **it:** rejects wrong type for sort_config on edit without mutating the step
- **it:** rejects sort_config with non-array arguments on edit and keeps the previous value
- **it:** rejects empty sort_config array on edit and keeps the previous value
- **it:** rejects sort_config with an unknown field on edit and keeps the previous value
- **it:** rejects sort_config with missing or invalid direction on edit and keeps the previous value
- **it:** ignores null on name and does not change the stored name
- **it:** clears help_text when null is sent
- **it:** rejects wrong type for form_id without mutating the step
- **it:** ignores null on sensation_amount and boolean flags without mutating them
- **it:** clears each announced nullable field when null is sent
- **it:** denies edit when user only has view (neighbor permission)
- **it:** does not find a step when the funnel belongs to another frame
- **it:** does not edit a step that belongs to another funnel in the same frame
- **it:** rejects a duplicate name on edit ignoring case
- **it:** allows keeping the current name on edit including case-only changes
- **it:** rejects step_forward_id from another funnel on edit
- **it:** rejects step_backward_id from another funnel on edit
- **it:** rejects form_id from another frame on edit
- **it:** rejects pointing step_forward_id or step_backward_id at itself on edit
- **describe:** delete funnel step tool
- **it:** blocks delete of the last step without force
- **it:** blocks delete of the last step even with force and mirrors HTTP
- **it:** soft-deletes a step with no impediments when force is omitted
- **it:** keeps the step when force is omitted and a project is linked
- **it:** mirrors HTTP blocked delete slug and impediments
- **it:** force-deletes matching HTTP force behavior
- **it:** force-deletes one of two project steps without unlinking the project from the funnel
- **it:** force does not clear forward references on other steps
- **it:** force does not cascade automations or assistants
- **it:** does not force-delete when force is the string 0
- **it:** blocks delete for each announced impediment type
- **it:** does not treat a completed goal as an impediment
- **it:** force-deletes despite an active goal and completes it via the observer
- **it:** denies delete when user only has view (neighbor permission)
- **it:** does not delete a step from another frame
- **it:** does not delete a step that belongs to another funnel in the same frame
- **describe:** reorder funnel steps tool
- **it:** reorders with the same result as HTTP
- **it:** rejects incomplete step_ids the same way as HTTP
- **it:** rejects reorder when step_ids contains duplicates
- **it:** rejects wrong type for step_ids without reordering
- **it:** rejects reorder when an id belongs to another funnel
- **it:** denies reorder when user only has view (neighbor permission)
- **it:** does not reorder a funnel from another frame
- **it:** publishes only read funnel step tools in the agent ToolProvider catalogue
- **it:** registers funnel step write tools on the management mcp server
- **describe:** funnel step tool output schemas
- **it:** happy-path structured payload keys match outputSchema

### `tests/Feature/Mcp/Tools/ReorderProjectFunnelsToolTest.php`
- **describe:** reorder-project-funnels-tool
- **it:** reorders project funnels of the current frame
- **it:** ignores foreign-frame ids and still reorders local ones
- **it:** still reorders when the user lacks project_funnels.edit (same as HTTP reorder)
- **it:** rejects a missing project_funnel_ids payload
- **it:** rejects a non-array project_funnel_ids payload
- **it:** rejects non-integer entries in project_funnel_ids
- **it:** returns project_funnel_ids as a zero-indexed list
- **it:** declares input schema for reorder
- **it:** validates frame_id and project_funnel_ids in ReorderProjectFunnels rules
- **it:** requires valid input when reordering via the service
- **it:** reorders soft-deleted funnels via the service
- **it:** casts list indexes to integers when persisting order

### `tests/Feature/Mcp/Tools/RestoreProjectFunnelToolTest.php`
- **describe:** restore-project-funnel-tool
- **it:** restores a soft-deleted project funnel of the current frame
- **it:** does not restore a funnel from another frame
- **it:** denies restore without project_funnels.edit on the funnel
- **it:** denies restore when the user only has edit on a neighboring funnel
- **it:** returns usage limit error when restoring an active funnel at quota
- **it:** rejects a missing project_funnel_id payload
- **it:** rejects a non-integer project_funnel_id payload
- **it:** exposes project_funnel_id in failureContext
- **it:** declares input schema for restore
- **it:** validates frame_id and project_funnel_id in RestoreProjectFunnel rules
- **it:** requires valid input when restoring via the service
- **it:** restores via RestoreProjectFunnel service directly

### `tests/Feature/Mcp/Tools/ToolAnnotationsTest.php`
- **describe:** mcp tool contract
- **it:** builds every registered tool on the shared BaseTool
- **describe:** mcp tool annotations
- **it:** declares every behavior hint explicitly on all management server tools
- **it:** annotates each tool consistently with its actual behavior

### `tests/Feature/ProjectFunnel/ArchiveRestoreRestTest.php`
- **describe:** REST archive / restore project funnel
- **it:** archives a funnel through POST /api/management/project-funnels/{funnel}/archive
- **it:** rejects archive when the funnel still has linked projects
- **it:** returns 404 for a funnel from another frame and leaves it active
- **it:** restores a soft-deleted funnel through POST /api/management/project-funnels/{funnel}/restore
- **it:** returns 404 for a soft-deleted funnel from another frame and leaves it trashed
- **it:** rejects archive when the user only has edit on a neighboring funnel
- **it:** rejects restore when the user only has edit on a neighboring funnel
- **it:** rejects a non-integer restore id with validation_errors instead of casting to zero

### `tests/Feature/ProjectFunnel/CreateProjectFunnelCharacterizationTest.php`
- **describe:** create project funnel characterization (monolith POST /project-funnel)
- **it:** creates an active funnel in the current frame with the standard envelope
- **it:** creates an inactive funnel and reports objects_above_limit when the usage limit is reached
- **it:** rejects create when the user lacks project_funnels.create
- **it:** requires authentication
- **it:** fails validation when name or steps are missing

### `tests/Feature/ProjectFunnel/DeleteFunnelTest.php`
- **describe:** delete / archive project funnel
- **it:** soft-deletes an empty funnel and returns the project_funnel payload
- **it:** rejects archive when the funnel still has linked projects
- **it:** fails validation when project_funnel_id is missing or not an integer
- **it:** returns 404 for a funnel from another frame
- **it:** returns 404 for an unknown funnel id
- **it:** returns 404 when the funnel is already soft-deleted
- **it:** rejects archive when the user lacks project_funnels.edit on the funnel
- **it:** rejects archive when the user only has edit on a neighboring funnel
- **it:** requires authentication
- **it:** defines ArchiveProjectFunnel validation rules for frame and funnel id
- **it:** rejects invalid ArchiveProjectFunnel execute payloads before archiving

### `tests/Feature/ProjectFunnel/FunnelStepCrudTest.php`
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
- **it:** rejects step_forward_id from another funnel
- **it:** rejects step_backward_id from another funnel
- **it:** rejects pointing step_forward_id or step_backward_id at itself
- **describe:** DELETE /project-funnels/{funnel}/steps/{step}
- **it:** blocks delete of the last step without force
- **it:** blocks delete of the last step even with force
- **it:** re-checks the last-step rule under the funnel lock after a concurrent sibling delete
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
- **it:** does not force-delete when force is the string false
- **it:** force does not clear forward references on other steps
- **it:** force does not cascade automations or assistants
- **it:** returns 404 for step of another funnel
- **it:** returns 404 when deleting from a funnel of another frame
- **it:** denies delete when user has view but not edit (neighbor permission)
- **describe:** PATCH /project-funnels/{funnel}/steps/reorder
- **it:** reorders all steps by the given id list
- **it:** rejects reorder when an id is missing
- **it:** rejects reorder when step_ids contains duplicates
- **it:** rejects reorder when an id belongs to another funnel
- **it:** returns 404 when reordering a funnel of another frame
- **it:** denies reorder when user has view but not edit (neighbor permission)

### `tests/Feature/ProjectFunnel/GetProjectFunnelTest.php`
- **describe:** GET project funnel (POST /api/management/get-project-funnels)
- **describe:** authorization and scoping
- **it:** returns the funnel configuration when the user can view it
- **it:** forbids users without view or view_all permission
- **it:** forbids users who only have a neighboring funnel edit permission
- **it:** answers 404 for a funnel of another frame
- **it:** answers 404 for a funnel id that does not exist
- **describe:** request validation (controller rules)
- **it:** rejects requests without project_funnel_id
- **it:** rejects a non-integer project_funnel_id
- **it:** rejects an invalid include_automations value
- **it:** rejects a non-integer offset
- **it:** rejects an invalid with_trashed_relations value
- **it:** returns validation errors before authorization when the payload is invalid
- **describe:** access field
- **it:** returns users who have the view permission with correct permission flags
- **it:** does not include users without the view permission in access
- **it:** returns multiple users in access when multiple have view permission
- **it:** returns role_based_view_all correctly for users with projects.index_all role permission
- **describe:** include_automations
- **it:** returns automations grouped by step when include_automations is true
- **it:** returns empty automation array for steps without automations
- **it:** returns empty automations for all steps when user lacks automations.index permission
- **it:** does not return automations when include_automations is false
- **describe:** restrictions, blockings and trashed relations
- **it:** returns step restrictions and tag funnel_step_blockings
- **it:** includes soft-deleted tags when with_trashed_relations is true
- **describe:** REST resource (GET /api/management/project-funnels/{funnel})
- **it:** returns the full funnel configuration for the funnel
- **it:** serializes the full funnel graph through API resources
- **it:** serializes automations through resources on the full read
- **it:** uses the same project_funnel representation on read and write
- **it:** returns 404 for a funnel from another frame
- **it:** prevents unauthorized users from viewing a funnel

### `tests/Feature/ProjectFunnel/GetProjectFunnelsTest.php`
- **describe:** get project funnels
- **it:** retrieves active project funnels
- **it:** filters by name
- **it:** filters by condition (active)
- **it:** filters by condition (inactive)
- **it:** filters by condition (active and inactive)
- **it:** filters by business_area.id
- **it:** includes trashed records when filtering
- **it:** filters only trashed records
- **it:** prevents unauthorized users from get project funnels
- **it:** filters by permissions for viewing specific funnel
- **describe:** REST resource (GET /api/management/project-funnels)
- **it:** retrieves the first paginated page of frame funnels through the api resource
- **it:** paginates the frame funnels with page and perPage
- **it:** counts only viewable funnels in meta after permission scoping
- **it:** prevents unauthorized users from listing funnels
- **it:** gives the apiResource the canonical index name and keeps filter hydrate on the legacy list

### `tests/Feature/ProjectFunnel/ReorderFunnelsTest.php`
- **describe:** reorder project funnels
- **it:** should reorder project funnels based on the given IDs
- **it:** should fail validation if project_funnel_ids is missing or invalid
- **it:** rejects an empty project_funnel_ids array
- **it:** only updates funnels present in the payload and leaves others untouched
- **it:** does not change the order of a funnel from another frame
- **it:** reorders soft-deleted funnels in the same frame
- **it:** ignores unknown funnel ids and still reorders known ones
- **it:** still reorders when the user lacks project_funnels.edit (legacy index semantics)
- **it:** requires authentication
- **it:** rejects invalid ReorderProjectFunnels execute payloads before reordering
- **it:** validates frame_id and project_funnel_ids in ReorderProjectFunnels rules

### `tests/Feature/ProjectFunnel/RestoreFunnelTest.php`
- **describe:** restore project funnel
- **it:** restores a soft-deleted funnel and returns the project_funnel payload
- **it:** still returns 200 when restoring an already active funnel
- **it:** fails validation when project_funnel_id is missing or not an integer
- **it:** returns 404 for a funnel from another frame
- **it:** returns 404 for an unknown funnel id
- **it:** rejects restore when the user lacks project_funnels.edit on the funnel
- **it:** rejects restore when the user only has edit on a neighboring funnel
- **it:** requires authentication
- **it:** returns 402 when restoring an active funnel would exceed the usage limit
- **it:** restores an inactive archived funnel even when the active usage limit is full
- **it:** defines RestoreProjectFunnel validation rules for frame and funnel id
- **it:** rejects invalid RestoreProjectFunnel execute payloads before restoring

### `tests/Feature/ProjectFunnel/StoreProjectFunnelTest.php`
- **describe:** POST /api/management/project-funnels (StoreProjectFunnel)
- **it:** creates an active funnel with required steps and a generated prefix
- **it:** returns the created funnel through the resource shape
- **it:** applies persisted defaults when optional booleans and project_term are omitted
- **it:** persists project_term when provided
- **it:** assigns order to the frame funnel count before insert
- **it:** scopes auto prefix collision handling to the current frame
- **it:** accepts an explicit prefix and frame-scoped foreign keys
- **it:** returns 402 when an active create would exceed the usage limit
- **it:** still creates an inactive funnel when the active usage limit is full
- **it:** rejects create without project_funnels.create
- **it:** rejects create when the user only has edit on an existing funnel
- **it:** requires authentication
- **it:** fails validation when name is missing
- **it:** rejects html in the funnel name
- **it:** rejects invalid optional field types and condition values
- **it:** rejects foreign-frame business_area_id and form_id
- **it:** persists required steps and ignores hostile tags
- **it:** requires at least one step
- **it:** rejects an empty steps array
- **it:** creates multiple steps in array order in the same transaction
- **it:** rejects nested sort_config without arguments before creating the funnel
- **it:** rolls back the funnel and prior steps when a later step fails after the funnel is saved
- **it:** rejects duplicate step names in the create payload
- **it:** creates steps when the user has create but not edit on the new funnel
- **it:** rejects an invalid prefix
- **describe:** monolith POST /project-funnel still silent-inactive on limit
- **it:** keeps CreateProjectFunnel catching the limit as INACTIVE

### `tests/Feature/ProjectFunnel/UpdateProjectFunnelTest.php`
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
- **it:** ignores hostile steps and tags and only applies scalar changes
- **it:** accepts frame-scoped business_area_id and form_id
- **it:** rejects foreign-frame business_area_id and form_id
- **it:** returns 402 when activating a funnel would exceed the usage limit
- **it:** deactivates without hitting the usage limit
- **describe:** step
- **describe:** sort_config
- **it:** should update from x to y
- **it:** should call the service 
- **it:** shouldn't call the service 
- **it:** fails because validations
- **describe:** ProjectFunnelRequest funnel_config_template_id closure
- **it:** returns early when the custom rule receives null

### `tests/Service/ProjectStep/ProjectStepOrderUpdateTest.php`
- **it:** check the validation rule
- **it:** fails when funnel step has no sort configuration
- **it:** tolerates legacy sort_config without arguments when reordering
- **it:** updates project step order based on funnel step sort configuration
- **it:** persists automatic reorder with one batch UPDATE and never an INSERT
- **it:** skips the write when normalized order is already persisted
- **it:** writes project_step rows in ascending id order during automatic reorder
- **it:** chunks automatic reorder writes by 100 rows in globally ascending id order
- **it:** does not retry SQLSTATE 1213 when an outer transaction is already open
- **it:** reorders only the rows of its own step, never the same cards in other steps
- **it:** never re-inserts a row that was unlinked between the read and the write
- **it:** does not touch the order of a card in a step of another frame

## Notebook titles

- Caderno — index
- notebook_id: `01a20f24-a2ff-73bb-8fb0-da530107e023`
- default_page_id: `11597`
- pages: **2**
- [Página principal](./11597-p-gina-principal.md) (`11597`)
- [Padrão REST (ajuste 24/11)](./11598-padr-o-rest-ajuste-24-11.md) (`11598`)

## project.md excerpt

```markdown
# DOP-1137 — [Config IA] 1.3 Etapas: criar, editar, reordenar e excluir com segurança

_Dumped at 2026-12-01T16:36:28-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a0a6a1-707e-7003-9a46-3fa10245ad99`
- code: `DOP-1137`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite criar, editar, reordenar e excluir etapas uma a uma, sem reenviar o funil inteiro e sem apagar nada por acidente.

## Current funnel step

- `1451` Corrigir (catalog: **Corrigir**)

## Docs form (Pre-QA)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): Tem que ver os lugares e as rotas que precisaram ser adicionadas/alteradas

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

