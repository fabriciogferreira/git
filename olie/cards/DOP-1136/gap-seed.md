# Gap seed — DOP-1136

- status: `ready`
- measured_at: 2026-12-04T12:38:57
- tip: `9989ee326ea5559b3b52a5fe41e1a07cef342544`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1136/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1136/worktree/git/olie/cards/DOP-1136`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Exceptions/Services/ProjectFunnel/ArchiveProjectFunnelException.php`
- `app/Http/Controllers/FunnelController.php`
- `app/Http/Controllers/ProjectFunnelController.php`
- `app/Http/Requests/ProjectFunnelRequest.php`
- `app/Http/Requests/StoreProjectFunnelRequest.php`
- `app/Http/Resources/FormResource.php`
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
- `app/Mcp/Tools/CreateProjectFunnelTool.php`
- `app/Mcp/Tools/EditProjectFunnelTool.php`
- `app/Mcp/Tools/ReorderProjectFunnelsTool.php`
- `app/Mcp/Tools/RestoreProjectFunnelTool.php`
- `app/Models/ProjectFunnel.php`
- `app/Observers/ProjectFunnelUsageObserver.php`
- `app/Services/Frame/UsageService.php`
- `app/Services/ProjectFunnel/ArchiveProjectFunnel.php`
- `app/Services/ProjectFunnel/GenerateFunnelAcronym.php`
- `app/Services/ProjectFunnel/GetProjectFunnel.php`
- `app/Services/ProjectFunnel/GetProjectFunnelConfiguration.php`
- `app/Services/ProjectFunnel/ReorderProjectFunnels.php`
- `app/Services/ProjectFunnel/RestoreProjectFunnel.php`
- `app/Services/ProjectFunnel/StoreProjectFunnel.php`
- `app/Services/ProjectFunnel/UpdateProjectFunnel.php`
- `app/Services/System/AvailableModelParams.php`
- `app/Validators/ProjectFunnelProjectTermValidator.php`

## Tests (change-set)

### `tests/Feature/Mcp/Tools/ArchiveProjectFunnelHttpParityTest.php`
- **describe:** archive MCP ↔ HTTP parity
- **it:** mirrors the archive happy path on both the MCP tool and the REST route
- **it:** mirrors the archive-with-projects domain error on both the MCP tool and the REST route
- **describe:** archive MCP input and failure context
- **it:** rejects a missing or non-integer project_funnel_id
- **it:** exposes project_funnel_id in failureContext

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
- **it:** rejects a prefix longer than ten characters
- **it:** rejects invalid prefix, condition, and typed optional fields
- **it:** ignores hostile steps in the MCP payload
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
- **it:** rejects an explicit prefix already used by another funnel of the frame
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

### `tests/Feature/Mcp/Tools/ReorderProjectFunnelsToolTest.php`
- **describe:** reorder-project-funnels-tool
- **it:** reorders project funnels of the current frame
- **it:** keeps every order unique when a partial list is reordered
- **it:** ignores foreign-frame ids and still reorders local ones
- **it:** still reorders when the user lacks project_funnels.edit (same as HTTP reorder)
- **it:** rejects a missing project_funnel_ids payload
- **it:** rejects a non-array project_funnel_ids payload
- **it:** rejects non-integer entries in project_funnel_ids
- **it:** rejects a payload keyed by strings in project_funnel_ids
- **it:** rejects duplicate ids in project_funnel_ids
- **it:** returns project_funnel_ids as a zero-indexed list
- **it:** declares input schema for reorder
- **it:** validates frame_id and project_funnel_ids in ReorderProjectFunnels rules
- **it:** requires valid input when reordering via the service
- **it:** reorders soft-deleted funnels via the service
- **it:** casts list indexes to integers when persisting order
- **describe:** reorder-project-funnels-tool service rules and exact slots
- **it:** rejects a string-keyed payload when the service is called directly
- **it:** rejects duplicate ids when the service is called directly
- **it:** accepts numeric ids with a leading plus sign as the same funnel
- **it:** gives a colliding unlisted funnel the slot right after the highest listed position
- **it:** skips slots already held by unlisted funnels when resolving a collision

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
- **describe:** restore MCP input
- **it:** rejects a missing or non-integer project_funnel_id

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
- **it:** rejects archive when the user only has edit on a neighboring funnel
- **it:** rejects restore when the user only has edit on a neighboring funnel
- **it:** rejects a non-integer restore id with validation_errors instead of casting to zero
- **it:** returns 404 for a soft-deleted funnel from another frame and leaves it trashed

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

### `tests/Feature/ProjectFunnel/FunnelControllerTest.php`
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
- **it:** returns complete step and form relations with missing attribute checks enabled
- **it:** prevents unauthorized users from viewing a funnel
- **it:** checks view permission before building the funnel configuration
- **describe:** GET project funnels index scoping (GET /api/management/project-funnels)
- **it:** lists only the funnels the user can view individually
- **it:** returns no funnels when the user has no per-funnel view grant in the frame
- **it:** resolves no viewable ids for a user without any relationship to the requested frame
- **it:** resolves no viewable ids when no permissions team is set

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
- **it:** lists every funnel of the frame when the user holds the general project_funnels.view grant
- **it:** lets a user with the general project_funnels.view grant open a funnel the list returns
- **it:** prevents unauthorized users from listing funnels
- **it:** gives the apiResource the canonical index name and keeps filter hydrate on the legacy list
- **it:** returns filter operators for every form edge type
- **it:** builds hydrate options pointing at the listing route of each filterable model
- **it:** lists filters and sorting for each queryable model
- **it:** rejects a model class that has no querying options

### `tests/Feature/ProjectFunnel/ProjectFunnelControllerTest.php`
- **describe:** REST project funnel controller
- **it:** lists the frame funnels filtered by search
- **it:** shows the funnel with the same base representation as POST and PATCH
- **it:** does not show a funnel from another frame
- **it:** stores a funnel and returns it under project_funnel
- **it:** updates a funnel and returns the same representation
- **it:** archives and restores a funnel through the REST routes
- **it:** returns the funnel metrics for the requested period

### `tests/Feature/ProjectFunnel/ProjectFunnelCorrectionsTest.php`
- **describe:** name length matches the varchar(255) column
- **it:** rejects a name longer than 255 characters on POST project-funnels
- **it:** rejects a name longer than 255 characters on PUT project-funnels/{id}
- **it:** returns an MCP error instead of a database error for a name longer than 255 characters on create
- **it:** returns an MCP error instead of a database error for a name longer than 255 characters on edit
- **describe:** usage counter follows committed rows
- **it:** does not consume usage when the insert fails on a duplicate prefix
- **describe:** explicit prefix already used in the frame
- **it:** rejects an explicit prefix on store instead of silently suffixing it
- **it:** rejects an explicit prefix on update instead of silently suffixing it
- **describe:** authorization runs before validation on store
- **it:** answers 403 instead of 422 for a user without create permission and an invalid payload
- **describe:** restore over REST respects the plan limit
- **it:** answers 402 and keeps the funnel archived when the frame is at its limit
- **describe:** legacy create order
- **it:** takes an order above the highest one, counting archived funnels
- **describe:** generated prefix from the name
- **it:** uses the initials of a multi-word name
- **it:** drops accents and non-letters before taking the initials
- **it:** truncates the initials of a long name to ten characters
- **it:** falls back to two random letters when the name has no letters

### `tests/Feature/ProjectFunnel/ProjectFunnelProjectTermValidatorTest.php`
- **describe:** ProjectFunnelProjectTermValidator
- **it:** accepts a payload without project_term
- **it:** accepts a known key and a locale with singular and plural labels
- **it:** accepts a null key
- **it:** rejects malformed project_term payloads

### `tests/Feature/ProjectFunnel/ProjectFunnelRepresentationTest.php`
- **describe:** project funnel representation
- **it:** returns the same base representation on POST, PATCH and GET item
- **describe:** project funnel model helpers
- **it:** allows execution unless the flag is explicitly turned off
- **it:** exposes no extra related model pivots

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

### `tests/Feature/ProjectFunnel/ProjectFunnelUsageCounterTest.php`
- **describe:** restore usage
- **it:** does not consume usage when restoring a funnel that is already active
- **it:** answers 200 without consuming usage when the endpoint restores an active funnel at the limit
- **it:** still blocks restoring an archived funnel when the frame is at its limit
- **describe:** observer
- **it:** does not consume usage when creating an inactive funnel
- **it:** consumes usage when creating an active funnel and blocks at the limit
- **it:** creates inactive funnels freely even at the limit
- **it:** does not decrement when deleting or restoring an inactive funnel
- **it:** decrements and increments when deleting and restoring an active funnel
- **it:** refuses to restore an active funnel when the limit is reached
- **it:** decrements once when force deleting an active funnel
- **it:** does not decrement again when force deleting an already trashed funnel
- **it:** does not consume usage when cloning an inactive funnel
- **it:** consumes usage when cloning an active funnel
- **it:** adjusts usage when toggling the condition
- **it:** does not double count when saving an active funnel without changing the condition
- **it:** aborts activation at the limit and keeps the funnel inactive
- **it:** does not decrement below zero nor leak usage across frames
- **it:** matches the real recount of active funnels after a mix of operations
- **describe:** save endpoint
- **it:** keeps an inactive funnel inactive when saving without condition
- **it:** does not let an explicit activation exceed the limit
- **it:** counts an explicit activation below the limit
- **it:** rejects an invalid condition
- **it:** keeps an active funnel active and uncounted twice when saving without condition
- **it:** creates a new funnel inactive when the limit is reached
- **describe:** usage persistence
- **it:** persists a zero count so a stale value is not read back
- **describe:** usage sync job key discovery
- **it:** discovers usage keys in the array store
- **it:** ignores unrelated cache keys
- **describe:** usage screen recount
- **it:** returns the real active funnel count when the stored counter is wrong
- **it:** heals a counter that is below the real count
- **it:** does not count funnels of another frame
- **describe:** observer with partial select
- **it:** does not decrement when deleting an inactive funnel loaded without condition
- **it:** decrements when deleting an active funnel loaded without condition
- **describe:** usage service branches
- **it:** refuses to check and increment a funnel usage once the limit is reached
- **it:** updates the seat cap of a role type through the audited limit path
- **it:** forgets cached role type limits without changing the stored caps
- **it:** rejects an object type that is not a known usage object

### `tests/Feature/ProjectFunnel/ReorderFunnelsTest.php`
- **describe:** reorder project funnels
- **it:** should reorder project funnels based on the given IDs
- **it:** should fail validation if project_funnel_ids is missing or invalid
- **it:** rejects an empty project_funnel_ids array
- **it:** rejects duplicate ids in the reorder payload instead of letting the last one win
- **it:** only updates funnels present in the payload and leaves others untouched
- **it:** keeps every order unique after a partial reorder
- **it:** rejects a payload keyed by strings instead of collapsing every position to the same order
- **it:** treats a numeric-string id as the same funnel and keeps every order unique
- **it:** keeps the whole frame unique after a partial reorder, seeded funnels included
- **it:** keeps an archived funnel order unique when a partial reorder collides with it
- **it:** moves every unlisted funnel that collides with the list to a free slot
- **it:** creates a new funnel above every order after a partial reorder
- **it:** does not change the order of a funnel from another frame
- **it:** reorders soft-deleted funnels in the same frame
- **it:** ignores unknown funnel ids and still reorders known ones
- **it:** still reorders when the user lacks project_funnels.edit (legacy index semantics)
- **it:** requires authentication
- **it:** rejects invalid ReorderProjectFunnels execute payloads before reordering
- **it:** validates frame_id and project_funnel_ids in ReorderProjectFunnels rules
- **describe:** ReorderProjectFunnels exact order slots
- **it:** gives a colliding unlisted funnel the slot right after the highest listed position
- **it:** skips slots already held by unlisted funnels when resolving a collision

### `tests/Feature/ProjectFunnel/RestoreFunnelTest.php`
- **describe:** restore project funnel
- **it:** restores a soft-deleted funnel and returns the project_funnel payload
- **it:** keeps funnel order unique when a new funnel is created after archiving and the archived one is restored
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
- **describe:** ProjectFunnelUsageObserver transitions
- **it:** takes a usage slot when an inactive funnel is reactivated
- **it:** fails closed when reactivating an inactive funnel would exceed the limit
- **it:** frees a usage slot when an active funnel is deactivated
- **it:** does not release a usage slot when a trashed funnel is force deleted

### `tests/Feature/ProjectFunnel/StoreProjectFunnelTest.php`
- **describe:** POST /api/management/project-funnels (StoreProjectFunnel)
- **it:** creates an active funnel with scalars only and a generated prefix
- **it:** returns the created funnel through the resource shape
- **it:** applies persisted defaults when optional booleans and project_term are omitted
- **it:** persists project_term when provided
- **it:** assigns order one above the highest existing order before insert
- **it:** assigns an order above every existing funnel even when orders have gaps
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
- **it:** rejects malformed project_term payloads
- **it:** accepts a valid project term key and locale payload
- **it:** rejects malformed project_term when the service is called directly
- **it:** rejects foreign-frame business_area_id and form_id
- **it:** ignores hostile children keys and still creates only scalars
- **it:** rejects an invalid prefix
- **describe:** monolith POST /project-funnel still silent-inactive on limit
- **it:** keeps CreateProjectFunnel catching the limit as INACTIVE
- **describe:** StoreProjectFunnel service contract
- **it:** rejects invalid input for every service rule
- **it:** rejects a payload that omits a required service field
- **it:** rejects a well-formed frame id that does not exist
- **it:** rejects numeric-looking ids that are not integers
- **it:** rejects a business area and a form from another frame
- **it:** accepts null for every optional field and applies the defaults
- **it:** starts the order at zero when the frame has no funnels yet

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

### `tests/Service/ProjectFunnel/GenerateFunnelAcronymTest.php`
- **describe:** GenerateFunnelAcronym service
- **it:** generates acronym from name when prefix is not provided
- **it:** uses the first and middle letters when the name is a single word
- **it:** uses custom prefix when provided and valid
- **it:** normalizes custom prefix to uppercase
- **it:** adds counter suffix when prefix already exists
- **it:** keeps acronym at max 10 chars when prefix is 10 chars and already exists
- **it:** replaces last N chars with sum when counter has multiple digits
- **it:** fails validation for invalid prefixes
- **it:** keeps same prefix when exclude_project_funnel_id is the only funnel with that prefix

## Notebook titles

- Caderno — index
- notebook_id: `01a20f24-a1bc-7045-8f79-6bdce73fd5ad`
- default_page_id: `11595`
- pages: **2**
- [Página principal](./11595-p-gina-principal.md) (`11595`)
- [Padrão REST (ajuste 24/11)](./11596-padr-o-rest-ajuste-24-11.md) (`11596`)

## project.md excerpt

```markdown
# DOP-1136 — [Config IA] 1.2 Funil: criar, editar, arquivar e reordenar

_Dumped at 2026-12-03T19:58:06-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a0a6a1-05d6-73b8-bf5d-30901df08f36`
- code: `DOP-1136`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite criar, editar, arquivar e reordenar funis individualmente, pela API e pelo MCP.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): Documentar no Postman/API docs: POST /management/project-funnels (criar funil); PATCH/update existente; endpoints/fluxos de arquivar, restaurar e reordenar; e as tools MCP Create/Edit/Archive/Restore/ReorderProjectFunnel (inputs, erros de frame, permissão e validação).

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

