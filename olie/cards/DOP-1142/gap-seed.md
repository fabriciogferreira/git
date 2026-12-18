# Gap seed — DOP-1142

- status: `ready`
- measured_at: 2026-12-18T10:15:31
- tip: `5390ef1bdc1c54a532d4babb70d9f3181de05e0c`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1142/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1142/worktree/git/olie/cards/DOP-1142`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Console/Commands/PurgeOrphanAutomationComponentConfigsCommand.php`
- `app/Exceptions/Services/Automate/AutomationPartsException.php`
- `app/Http/Controllers/AutomationComponentController.php`
- `app/Http/Controllers/AutomationController.php`
- `app/Http/Controllers/AutomationPartsController.php`
- `app/Http/Requests/Automation/StoreAutomationComponentRequest.php`
- `app/Http/Requests/Automation/StoreAutomationPartsRequest.php`
- `app/Http/Requests/Automation/UpdateAutomationComponentRequest.php`
- `app/Http/Requests/Automation/UpdateAutomationShellRequest.php`
- `app/Http/Resources/Collections/AutomationsCollection.php`
- `app/Mcp/Servers/ManagementServer.php`
- `app/Mcp/Tools/ActivateAutomationTool.php`
- `app/Mcp/Tools/CreateAutomationComponentTool.php`
- `app/Mcp/Tools/CreateAutomationTool.php`
- `app/Mcp/Tools/DeactivateAutomationTool.php`
- `app/Mcp/Tools/DeleteAutomationComponentTool.php`
- `app/Mcp/Tools/DeleteAutomationTool.php`
- `app/Mcp/Tools/EditAutomationComponentTool.php`
- `app/Mcp/Tools/EditAutomationShellTool.php`
- `app/Mcp/Tools/GetAutomationCatalogTool.php`
- `app/Mcp/Tools/GetAutomationDetailsTool.php`
- `app/Mcp/Tools/GetAutomationLogsTool.php`
- `app/Mcp/Tools/IndexAutomationsTool.php`
- `app/Services/AI/Providers/ToolProvider.php`
- `app/Services/Automation/ActivateAutomation.php`
- `app/Services/Automation/Catalog/ComponentDefinitionRegistry.php`
- `app/Services/Automation/Catalog/Contracts/ComponentDefinition.php`
- `app/Services/Automation/Catalog/Definitions/AbstractComponentDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/AssigneeUsersActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/CreateContactActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/CreateCustomerActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/CreateProjectActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/CreateProjectHierarchyActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/ProjectAddLooseFormActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/ProjectChangeStatusActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/ProjectChannelManageActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/ProjectContentAddActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/ProjectExecutionControlActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/ProjectFunnelLinkToggleActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/ProjectFunnelTagAddActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/ProjectFunnelTagRemoveActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/ProjectGroupLinkToggleActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/ProjectSaveFormHistoryActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/ProjectStepPutActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/SendAnEmailActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/StepAssistantExecuteManuallyActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/UnlinkProjectFromStepActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/UpdateDateFieldActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/UpdateDynamicFormActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/UpdateFormCounterActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/UpdateManualGoalProgressActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/UpdateProjectFunnelStatusActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Actions/WebhookDispatchActionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Conditions/ProjectChannelStateConditionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Conditions/ProjectContainsFunnelStatusConditionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Conditions/ProjectContainsTagConditionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Conditions/ProjectFilterCheckerConditionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Conditions/ProjectInStepConditionDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Triggers/ProjectChannelStateTriggerDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Triggers/ProjectContentAddedTriggerDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Triggers/ProjectDateReachedTriggerDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Triggers/ProjectDynamicFormEditedTriggerDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Triggers/ProjectExecutionTriggerDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Triggers/ProjectFieldChangeTriggerDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Triggers/ProjectIdleInStepTriggerDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Triggers/ProjectStepMovedTriggerDefinition.php`
- `app/Services/Automation/Catalog/Definitions/Triggers/ProjectTagLinkedTriggerDefinition.php`
- `app/Services/Automation/Catalog/GetAutomationCatalog.php`
- `app/Services/Automation/Catalog/Support/CatalogPayloadFactory.php`
- `app/Services/Automation/Catalog/Support/ConfigField.php`
- `app/Services/Automation/Catalog/Support/ConfigRuleHelpers.php`
- `app/Services/Automation/Catalog/Support/RelationSlot.php`
- `app/Services/Automation/Catalog/VariableCatalog.php`
- `app/Services/Automation/Component/DeleteAutomationComponent.php`
- `app/Services/Automation/Component/StoreAutomationComponent.php`
- `app/Services/Automation/Component/UpdateAutomationComponent.php`
- `app/Services/Automation/DeactivateAutomation.php`
- `app/Services/Automation/DeleteAutomation.php`
- `app/Services/Automation/GetAutomation.php`
- `app/Services/Automation/GetAutomationLogs.php`
- `app/Services/Automation/IndexAutomations.php`
- `app/Services/Automation/SetupAutomation.php`
- `app/Services/Automation/StoreAutomation.php`
- `app/Services/Automation/Support/ExpandConditionBranchComponents.php`
- `app/Services/Automation/Support/PersistAutomationComponentPayload.php`
- `app/Services/Automation/Support/UpsertAutomationComponents.php`
- `app/Services/Automation/UpdateAutomationShell.php`
- `app/Services/Automation/Validator/ComponentValidator.php`
- `app/Services/TemplateEngine/DataProviders/Base/AbstractDataProvider.php`
- `app/Services/TemplateEngine/DataProviders/DynamicForm/GetFormAnswersDataProvider.php`
- `app/Services/TemplateEngine/DataProviders/Project/ProjectDetailsDataProvider.php`
- `app/Services/TemplateEngine/DataProviders/Project/ProjectDynamicFormsDataProvider.php`
- `app/Services/TemplateEngine/DataProviders/Project/ProjectMediasDataProvider.php`
- `app/Services/TemplateEngine/DataProviders/User/UserDetailsDataProvider.php`
- `app/Services/TemplateEngine/DataProviders/User/UserEmailDataProvider.php`
- `app/Services/TemplateEngine/TemplateService.php`

## Tests (change-set)

### `tests/Feature/Automation/CRUD/AutomationCRUDAuthorizationTest.php`
- **describe:** automation authorization tests
- **it:** forbids listing when the user only has neighboring automations.edit permission
- **it:** should forbid creation if missing permission
- **it:** should forbid editing if missing permission
- **it:** should forbid deletion if missing permission
- **it:** should forbid log listing if missing permission
- **it:** allows show when the user has automations.index
- **it:** forbids show when the user only has the neighboring automations.edit permission
- **it:** answers 404 when showing an automation from another frame
- **it:** allows show for the Property owner

### `tests/Feature/Automation/CRUD/AutomationIndexPaginationTest.php`
- **it:** paginates the automation index with the Olie page and perPage contract
- **it:** sorts every sortable automation column before paginating results
- **it:** caps perPage at 100 and coerces invalid page to 1
- **it:** never lists automations from another frame
- **it:** rejects a legacy create when an action nests under the trigger instead of a condition
- **it:** covers catalog show update destroy logs simulate and limit catch on the automations HTTP API
- **it:** keeps the automation inactive when activating hits FrameMaxLimitException

### `tests/Feature/Automation/CRUD/AutomationPartsComponentTest.php`
- **it:** adds an action component without removing existing ones
- **it:** refuses to delete the trigger
- **it:** rejects changing the component type after create
- **it:** rejects nested when_true on a non-condition component create
- **it:** stores null optional keys, project_scope, when_false and order update validation failures
- **it:** links a new action under an existing condition via parent_id (D11)
- **it:** cascades child actions when deleting a condition
- **it:** prunes omitted config keys on component update
- **it:** returns 404 for a component of another automation
- **it:** returns 404 for automation components of another frame
- **it:** forbids component create, update and delete with only the neighboring index permission
- **it:** forgets FrameHasAutomationFor cache for old and new trigger variants (D5)
- **it:** clears pending date schedules when leaving date_reached and reschedules when entering (D5)
- **it:** preserves project_scope when omitted and clears filter with an empty array (D4)
- **it:** prunes the filter SavedFilter when config omits the filter key (D3)
- **it:** rejects wrong types and treats null config and project_scope on HTTP patch as omitted
- **it:** keeps stored config when a later patch omits optional payload keys
- **it:** clears parent_id and conditional_case with null via HTTP
- **it:** rejects a variant-only patch when preserved state is invalid for the new variant
- **it:** validates omitted relations against a changed component variant
- **it:** preserves stored relations when a variant-only patch remains compatible (D15)
- **it:** returns 422 for unknown component variants and conditional cases without changing the component
- **it:** rejects wrong types for each component update request field without changing the component
- **it:** rejects a component create whose type does not match its catalog variant
- **it:** rejects a component update when its type does not match the catalog variant
- **it:** rejects wrong types for each component create request field without creating a component
- **it:** rejects unknown component enum values on HTTP create without persisting a component
- **it:** rejects component create and update relations from another frame over HTTP
- **it:** does not overwrite an existing component when create receives its id
- **it:** keeps an empty filter checker update valid when no SavedFilter relation exists
- **it:** persists project scope for a condition created via HTTP
- **it:** persists project scope updates for an existing condition via HTTP
- **it:** normalizes dynamic form answers when creating an action via HTTP
- **it:** links an existing action under a new condition without overwriting its configuration or relations
- **it:** rejects an empty filter while filtered scope remains and preserves the saved filter
- **it:** loads the automation row for update before validating a component deletion

### `tests/Feature/Automation/CRUD/AutomationPartsCreateTest.php`
- **it:** creates an automation by parts with trigger and action
- **it:** creates with trigger and condition only (no root action)
- **it:** rejects create without action and without condition
- **it:** raises FrameMaxLimitException when the plan limit is reached
- **it:** does not create for another frame id smuggled in the body
- **it:** keeps the legacy SetupAutomation create route working
- **it:** does not increment automation usage when component validation fails before save
- **it:** rejects null and wrong types for each automation parts create field
- **it:** returns trigger_component_required when a parts create has no trigger
- **it:** rejects unknown component enum values before creating an automation
- **it:** forbids parts create when the user only has neighboring automations.index permission

### `tests/Feature/Automation/CRUD/AutomationPartsServicesCoverageTest.php`
- **it:** deletes an automation via HTTP
- **it:** forbids delete when the user only has automations.edit
- **it:** reads logs via HTTP
- **it:** returns 404 when showing an automation from another frame
- **it:** forbids activate when the user only has automations.index
- **it:** forbids deactivate when the user only has automations.index

### `tests/Feature/Automation/CRUD/AutomationPartsShellTest.php`
- **it:** patches only the shell title without touching components
- **it:** activates and deactivates via dedicated routes
- **it:** returns 404 when activating an automation from another frame
- **it:** returns 404 when deactivating an automation from another frame
- **it:** returns 404 when patching the shell of an automation from another frame
- **it:** forbids shell edit when the user only has automations.index
- **it:** null title on shell patch does not wipe the stored title
- **it:** rejects null and wrong types for each shell update request field without changing the shell

### `tests/Feature/Automation/Catalog/AutomationCatalogAgreementTest.php`
- **it:** matches the frozen catalog snapshot for relation-owned component variants
- **it:** memoizes registry definitions so get does not rebuild the same variant
- **it:** rejects legacy project_scope and undeclared relations on triggers and actions
- **it:** builds minimal configs from required catalog examples without inventing empty placeholders
- **it:** fills example values for integer boolean array uuid url and date fields
- **it:** publishes the relation model types the validator checks for create/update project date actions
- **it:** accepts a minimal config built from the catalog for every variant that declares required config
- **it:** rejects a payload that omits a required config key declared in the catalog
- **it:** rejects unknown config keys that the catalog does not declare
- **it:** requires a filter payload when an action uses filtered project scope
- **it:** memoizes definitions resolved through the registry get()
- **it:** builds minimal config from required, required_if, and enum catalog fields
- **it:** keeps catalog required_if / required_without / enum aligned with configRules
- **it:** declares configRules covering every catalog config field key for every variant
- **it:** rejects arbitrary config when a definition exposes no config fields
- **it:** publishes required_if and enums for project channel manage that the save path enforces
- **it:** rejects channel manage create without audience that the catalog marks required_if
- **it:** publishes required_if for update date field offset and trigger_date_fallback
- **it:** rejects update date field when required_if offset or trigger_date_fallback is missing
- **it:** publishes required_if for execution control advanced_syntax_message
- **it:** rejects execution control advanced_syntax without advanced_syntax_message
- **it:** publishes create project name as required_without project, not always required
- **it:** publishes any_step for idle trigger and unlink action and accepts it on save
- **it:** publishes nested required properties for create customer and create contact
- **it:** rejects create customer or contact when a nested required key is omitted on save
- **it:** rejects non-boolean any_step on idle trigger and unlink action
- **it:** allows empty relations when any_step is true for idle trigger and unlink action
- **it:** requires relations when any_step is false for idle trigger and unlink action
- **it:** rejects relations when any_step is true for idle trigger and unlink action
- **it:** registers every catalog definition class on the coverage Via map

### `tests/Feature/Automation/Catalog/AutomationCatalogEndpointTest.php`
- **it:** returns the automation catalog with every variant and variables
- **it:** forbids the catalog when the user only has the neighboring automations.edit permission
- **it:** does not collide with the automation show route
- **it:** uses an empty keys list when a catalog provider has no describe method
- **it:** covers AbstractDataProvider validateParams, canHandle and default describe
- **it:** covers project/user catalog data-provider branches
- **it:** covers project medias when frame id is unresolved
- **it:** covers get_form_answers catalog provider format and edge branches

### `tests/Feature/Automation/Catalog/AutomationCatalogRelationCoverageTest.php`
- **it:** publishes exact ConfigField and RelationSlot catalog rows including null filtering
- **it:** publishes toCatalogEntry graph metadata for trigger, condition and action
- **it:** covers AbstractComponentDefinition default configRules branches
- **it:** rejects legacy project_scope SavedFilter relations on non-trigger components
- **it:** exercises create-project and hierarchy relation existence checks
- **it:** requires and validates Form relations for loose-form and save-history actions
- **it:** validates funnel / group / tag / step / status relation actions and conditions
- **it:** covers contains-funnel-status condition relation validation
- **it:** covers idle/unlink/execution trigger step existence when relations are present
- **it:** covers project step moved trigger relation rules
- **it:** covers date-reached trigger relation branches for funnel and form edge
- **it:** rejects a date-reached relative_time that is not a carbon interval
- **it:** wraps an invalid date-reached relation as a component validation error
- **it:** covers dynamic-form-edited trigger form and edge existence checks
- **it:** covers field-change trigger funnel relation and prohibited relations
- **it:** covers update-date-field relation requirements across relative date types
- **it:** covers update-dynamic-form relation delegation
- **it:** covers manual goal progress relation validation
- **it:** covers step-assistant execute-manually relation validation
- **it:** covers project execution control relation branches for play and pause
- **it:** publishes frozen catalog rows for relation-owned definitions
- **it:** rejects a missing form edge on the date-reached trigger
- **it:** rejects a missing form on the dynamic-form-edited trigger
- **it:** rejects relations when project execution any_step is true and allows an empty list
- **it:** rejects more than one funnel relation on a forecast-date field change
- **it:** rejects a step assistant relation that has a discriminator
- **it:** rejects the wrong relation count for a project form location and a missing funnel step
- **it:** keeps abstract definition on the coverage Via map

### `tests/Feature/Automation/Catalog/ComponentDefinitionExerciseTest.php`
- **it:** materializes catalog entries, rules, and relation validators for every definition

### `tests/Feature/Automation/Catalog/ComponentDefinitionRegistryTest.php`
- **it:** registers a definition for every component variant
- **it:** memoizes resolved definitions so get does not rebuild the same variant
- **it:** maps each registered definition class through its static variant once
- **it:** lists exactly one definition class per enum case in DEFINITIONS
- **it:** fails loudly when a variant has no definition instead of accepting any config
- **it:** resolves a registered variant by value through getByValue
- **it:** throws when no registered definition class matches the variant

### `tests/Feature/Automation/Catalog/UpdateDateFieldCatalogParityTest.php`
- **it:** publishes the discriminators the update_date_field handler looks up
- **it:** saves and executes update_date_field when relations follow the catalog discriminators
- **it:** rejects FormEdge from another frame on update_date_field

### `tests/Feature/Automation/Coverage/AutomationWritePathViaTest.php`
- **it:** writes an automation through the parts, shell and component http paths
- **it:** deletes an action component that belongs to the automation
- **it:** returns 404 when the component belongs to another automation
- **it:** unsets null component keys and copies a project scope on create
- **it:** links an existing action into condition branches and rejects illegal branch ids
- **it:** updates parent, conditional case, and rethrows component validation with the component key
- **it:** treats null config, relations and project scope as omitted and rejects a type change
- **it:** omits a null active flag on create and a null shell field while setting active
- **it:** does not expand branches for a non-condition or a condition without an id
- **it:** skips id-less rows, wraps component validation, and defaults missing config and relations
- **it:** refuses to persist a component payload before a frame is bound
- **it:** persists, updates and prunes a filter-checker saved filter
- **it:** normalizes dynamic form answers when storing an action
- **it:** updates, shares and clears an action project scope filter
- **it:** clears a condition project scope and prunes an orphan scope filter
- **it:** persists and prunes a filter relation that uses a discriminator
- **it:** returns before deleting a saved filter when the relation model id is null
- **it:** clears pending date schedules when leaving date reached and reschedules when entering

### `tests/Feature/Automation/GetAutomationsTest.php`
- **describe:** get automations route
- **it:** all automations
- **it:** returns the default page size when perPage is omitted
- **it:** contains test_automation in title and is active
- **it:** contains test_automation in title and is not active
- **it:** contains test_automation in title
- **it:** is active
- **it:** is not active
- **it:** filters by trigger_event

### `tests/Feature/Automation/SetupAutomationProjectScopeFilterTest.php`
- **describe:** SetupAutomation project_scope filter persistence
- **it:** rejects a project_scope filter relation on a FilterChecker condition
- **it:** still saves the FilterChecker predicate filter without a project_scope relation
- **it:** re-saves FilterChecker when the UI round-trips the SavedFilter relation
- **it:** accepts FilterChecker update when UI sends SavedFilter relation with config.filter
- **it:** rejects a project_scope filter on a condition payload
- **it:** persists a project_scope filter sent on an action
- **it:** includes project_scope_saved_filter_items on the automation show response
- **it:** updates the existing project_scope SavedFilter when filter is sent again
- **it:** ignores an echoed project_scope_saved_filter_id and keeps the stored SavedFilter
- **it:** keeps the project_scope SavedFilter when filter is omitted on a plural scope
- **it:** clears the project_scope SavedFilter when filter is sent as an empty array
- **it:** keeps the project_scope SavedFilter when filter is omitted on a filtered scope
- **it:** rejects omitted filter when scope is filtered
- **it:** rejects an empty filter while filtered scope remains and rolls back the legacy save
- **it:** validates legacy project scope before creating the automation row
- **it:** keeps project_scope unchanged when the key is omitted on update
- **it:** skips a falsy component id and links a nested action to its condition
- **it:** rejects project_scope on a trigger

### `tests/Feature/Automation/Validations/ActionRelationsCrossFrameValidationTest.php`
- **describe:** UPDATE_PROJECT_FUNNEL_STATUS_ACTION relations cross-frame validation
- **it:** accepts a funnel status from the current frame when not unlinking
- **it:** rejects a funnel status from another frame when not unlinking
- **it:** accepts a project funnel from the current frame when unlinking without affect
- **it:** rejects a project funnel from another frame when unlinking without affect
- **it:** rejects relations when unlink is combined with affect
- **it:** rejects an empty relations list when not unlinking
- **describe:** UPDATE_FORM_COUNTER_ACTION relations cross-frame validation
- **it:** accepts a form edge from the current frame
- **it:** rejects a form edge from another frame
- **it:** rejects an empty relations list
- **describe:** ASSIGNEE_USERS_ACTION relations cross-frame validation
- **it:** accepts a user with a relationship to the current frame
- **it:** rejects a user with no relationship to the current frame
- **it:** rejects an empty relations list without advanced syntax
- **it:** rejects too few relations when use_random_user needs more users
- **it:** accepts enough relations when use_random_user matches the count
- **it:** keeps catalog definition FQCNs on the coverage Via map

### `tests/Feature/Automation/Validations/ActionRequiredConfigValidationTest.php`
- **describe:** PROJECT_STEP_PUT_ACTION config validation
- **it:** accepts a valid config
- **it:** rejects a config missing a required key
- **describe:** PROJECT_CHANGE_STATUS_ACTION config validation
- **it:** accepts each valid status
- **it:** rejects a config missing status
- **it:** rejects an unknown status
- **describe:** SEND_AN_EMAIL_ACTION config validation
- **it:** accepts a valid config
- **it:** accepts emails as an array
- **it:** rejects a config missing a required key
- **describe:** UPDATE_PROJECT_FUNNEL_STATUS_ACTION config validation
- **it:** accepts a valid config
- **it:** rejects a config missing a required key
- **it:** rejects an unknown affect value
- **it:** accepts each valid affect value
- **describe:** PROJECT_ADD_LOOSE_FORM_ACTION config validation
- **it:** accepts a valid config
- **it:** rejects a config missing ignore_if_has_forms
- **it:** rejects a non-boolean ignore_if_has_forms
- **describe:** UPDATE_FORM_COUNTER_ACTION config validation
- **it:** accepts a valid config
- **it:** rejects a config missing a required key
- **it:** rejects a value below the minimum
- **it:** rejects an unknown action
- **describe:** PROJECT_SAVE_FORM_HISTORY_ACTION config validation
- **it:** accepts a valid config
- **it:** rejects a config missing clean_edges
- **it:** rejects a non-boolean clean_edges
- **describe:** UNLINK_PROJECT_FROM_STEP_ACTION config validation
- **it:** accepts a valid config
- **it:** rejects a config missing unlink_from_project_funnel
- **it:** rejects a non-boolean unlink_from_project_funnel
- **describe:** WEBHOOK_DISPATCH_ACTION config validation
- **it:** accepts a valid config
- **it:** rejects a config missing url
- **it:** rejects a url that is not a valid url
- **describe:** ASSIGNEE_USERS_ACTION config validation
- **it:** accepts a valid config
- **it:** rejects a config missing a required key
- **it:** rejects an unknown action_type
- **it:** rejects use_advanced_syntax true without an advanced_syntax_message
- **it:** accepts use_advanced_syntax true with an advanced_syntax_message
- **it:** rejects unknown config keys with the none_options_available message

### `tests/Feature/Automation/Validations/AutomationComponentsGraphValidationTest.php`
- **it:** accepts root and condition-branched actions for when_true and when_false
- **it:** rejects invalid graph placements
- **it:** refuses SetupAutomation when the graph is invalid
- **it:** accepts ComponentTypeEnum instances in validateMinimumGraph
- **it:** rejects validateMinimumGraph when the trigger is missing
- **it:** covers ComponentValidator project scope and structure edge branches

### `tests/Feature/Automation/Validations/ComponentTypeVariantValidationTest.php`
- **it:** rejects a component whose type does not match the variant definition
- **it:** accepts a component whose type matches the variant definition
- **it:** refuses SetupAutomation when type and variant disagree

### `tests/Feature/Automation/Validations/CreateCustomerActionConfigValidationTest.php`
- **it:** accepts a parent_id that belongs to the current frame
- **it:** accepts advanced syntax for customer parent_id
- **it:** rejects a parent_id from another frame

### `tests/Feature/Automation/Validations/CreateProjectActionConfigValidationTest.php`
- **it:** accepts project ids that belong to the current frame
- **it:** accepts advanced syntax for project relation ids
- **it:** rejects a customer_id from another frame
- **it:** rejects a contact_id from another frame
- **it:** rejects a parent_id from another frame

### `tests/Feature/Automation/Validations/ProjectChannelManageActionConfigValidationTest.php`
- **it:** accepts a channel manage config
- **it:** rejects a channel manage config
- **it:** accepts the integration as a relation when creating a client channel
- **it:** rejects a client channel without the integration relation
- **it:** rejects an integration from another frame
- **it:** rejects a relation that is not an integration
- **it:** rejects relations when the action is not creating a client channel
- **it:** keeps catalog definition FQCNs on the coverage Via map

### `tests/Feature/Automation/Validations/ProjectChannelStateConditionConfigValidationTest.php`
- **it:** accepts a project channel state condition config
- **it:** accepts each conversation state as the check
- **it:** rejects a project channel state condition without a valid check
- **it:** rejects a non-boolean block_flow
- **it:** rejects an unknown config key
- **it:** rejects relations on a project channel state condition
- **it:** accepts an empty relations list
- **it:** wraps prohibited relations that the parent slot loop does not see
- **it:** keeps catalog definition FQCNs on the coverage Via map

### `tests/Feature/Automation/Validations/ProjectChannelStateTriggerConfigValidationTest.php`
- **it:** accepts each channel state event
- **it:** rejects a channel state trigger without a valid event
- **it:** rejects an unknown config key
- **it:** rejects relations on a channel state trigger
- **it:** accepts an empty relations list
- **it:** wraps prohibited relations that the parent slot loop does not see
- **it:** keeps catalog definition FQCNs on the coverage Via map

### `tests/Feature/Automation/Validations/ProjectContentAddConfigValidationTest.php`
- **it:** accepts an optional channel_name config on project content add action
- **it:** still rejects an unknown config key on project content add action
- **it:** rejects destination_mode external without an integration_id
- **it:** accepts destination_mode external without a counterpart_expression
- **it:** accepts destination_mode external with both integration_id and counterpart_expression
- **it:** rejects an integration_id from another frame on project content add action
- **it:** rejects an integration_id that does not exist on project content add action
- **it:** rejects an invalid destination_mode enum value
- **it:** rejects a non-boolean force_reopen
- **it:** rejects a non-string close_reason
- **it:** still accepts the legacy shape (message + channel_name, no destination_mode)
- **it:** accepts empty relations on project content add action
- **it:** accepts step and funnel file attachment relations on project content add action
- **it:** rejects a step attachment link relation on project content add action
- **it:** rejects a funnel attachment url relation on project content add action
- **it:** rejects an attachment relation from another frame on project content add action
- **it:** rejects a funnel attachment relation from another frame on project content add action
- **it:** rejects an unsupported model_type on project content add action relations
- **it:** rejects a relation missing model_type on project content add action
- **it:** rejects a non-string model_type on project content add action relations
- **it:** rejects a relation missing model_id on project content add action
- **it:** rejects a non-integer model_id on project content add action relations
- **it:** rejects an invalid discriminator on project content add action relations
- **it:** rejects a step file that is not linked to any step
- **it:** rejects a funnel file that is not assigned to a funnel
- **it:** rejects a funnel file whose funnel was soft-deleted
- **it:** rejects a form attachment field when form_location is absent
- **it:** rejects a form field that is not an attachment
- **it:** rejects a form field from another frame
- **it:** rejects an attachment field of a customer form
- **it:** accepts a form attachment field scoped to a step form location
- **it:** rejects a step form location without the step relation
- **it:** rejects a form attachment field that does not belong to the step form location
- **it:** accepts a form attachment field scoped to the project form
- **it:** rejects a project form location that also carries a location relation
- **it:** rejects a project form location when the field belongs to another form
- **it:** accepts a form attachment field scoped to a funnel form location
- **it:** rejects a funnel form location without the funnel relation
- **it:** rejects a funnel form location when the field belongs to another form
- **it:** accepts a form attachment field scoped to a loose form location
- **it:** rejects a loose form location without the form relation
- **it:** rejects project content add when there is neither a message nor a file
- **it:** accepts project content add with a file and no message
- **it:** rejects an unknown form_location on project content add action
- **it:** keeps catalog definition FQCNs on the coverage Via map
- **it:** publishes the frozen content-add config rules (owns ContentAdd mutate)
- **it:** rejects unknown config keys with the none_options_available message
- **it:** enforces the components graph rules this test owns on ComponentValidator

### `tests/Feature/Automation/Validations/ProjectContentAddedTriggerConfigValidationTest.php`
- **it:** accepts an empty config, matching anything by default
- **it:** accepts an integration_id from the current frame
- **it:** rejects an integration_id from another frame
- **it:** rejects an integration_id that does not exist
- **it:** rejects an integration_id that is not a uuid
- **it:** accepts each valid channel_scope
- **it:** rejects an unknown channel_scope
- **it:** accepts each valid author
- **it:** rejects an unknown author
- **it:** rejects an unknown config key

### `tests/Feature/Automation/Validations/TriggerConfigValidationTest.php`
- **describe:** PROJECT_IDLE_IN_STEP_TRIGGER config validation
- **it:** accepts a valid config
- **it:** rejects a config missing a required key
- **it:** rejects a value below the minimum
- **it:** rejects an unknown unit
- **it:** rejects a non-boolean repeat
- **describe:** PROJECT_DYNAMIC_FORM_EDITED_TRIGGER config validation
- **it:** accepts a valid config
- **it:** rejects a config missing one_edge_is_enough
- **it:** rejects a non-boolean one_edge_is_enough
- **describe:** PROJECT_EXECUTION_TRIGGER config validation
- **it:** accepts each valid event_type
- **it:** rejects a config missing event_type
- **it:** rejects an unknown event_type
- **it:** rejects a non-boolean any_step
- **describe:** PROJECT_DATE_REACHED_TRIGGER config validation
- **it:** accepts a valid funnel_forecast_date config
- **it:** accepts a form_edge config with a relative_time
- **it:** rejects a config missing field_type
- **it:** rejects an unknown field_type
- **it:** rejects an unparsable relative_time
- **it:** rejects relative_time custom without a custom_relative_time
- **it:** accepts relative_time custom with a valid custom_relative_time
- **it:** rejects an invalid custom_relative_time expression

### `tests/Feature/Automation/Validations/UndeclaredRelationValidationTest.php`
- **it:** rejects relations on variants that declare no slots
- **it:** rejects undeclared model_type on filter checker while allowing SavedFilter slot
- **it:** publishes a SavedFilter slot with min 0 and max 1 on filter checker
- **it:** accepts a SavedFilter relation from the current frame on filter checker
- **it:** rejects a non-uuid SavedFilter model_id on filter checker
- **it:** rejects a SavedFilter from another frame on filter checker
- **it:** rejects SavedFilter without project_scope as undeclared, not as legacy project_scope
- **it:** rejects an undeclared model_type when the variant has other slots
- **it:** rejects FormEdge without the target_field discriminator on update_date_field

### `tests/Feature/Console/PurgeOrphanAutomationComponentConfigsCommandTest.php`
- **it:** deletes configs on variants with an empty catalog schema and keeps others
- **it:** does not delete on dry-run
- **it:** limits deletion to the given frame
- **it:** reports success when no variant has an empty config catalog
- **it:** reports success when empty-catalog variants have no config rows

### `tests/Feature/Mcp/Tools/AutomationPartsToolsTest.php`
- **it:** builds the minimum-graph and type-change part exceptions
- **it:** publishes only the read automation tools on ToolProvider and all parts tools on ManagementServer
- **it:** returns the declared success message for each automation mutation tool
- **it:** returns usage limit error on create-automation-tool when the plan quota is reached
- **it:** treats null optional arguments on create-automation-component as not informed
- **it:** rejects null and wrong types for each create-automation-component-tool argument
- **it:** creates via the tool with the same result as the HTTP parts route
- **it:** creates when_true and when_false actions via create-automation-tool
- **it:** rejects null and wrong types for each create-automation-tool argument
- **it:** rejects unknown component enum values through create-automation-tool without persistence
- **it:** rejects create via the tool without action and without condition
- **it:** reads details matching the HTTP show payload fields
- **it:** forbids create when the user only has automations.index
- **it:** forbids details and logs when the user only has automations.edit
- **it:** does not read details or logs of an automation from another frame via the tool
- **it:** lists automations via the tool with the same page as the HTTP index
- **it:** never lists automations from another frame via index-automations-tool
- **it:** forbids index when the user only has automations.edit
- **it:** activates via the tool with the same active flag as the HTTP route
- **it:** deactivates via the tool with the same active flag as the HTTP route
- **it:** does not activate an automation from another frame via the tool
- **it:** edits the shell via the tool without touching components, matching HTTP
- **it:** null optional shell fields via the tool leave stored values unchanged
- **it:** adds a component via the tool without removing existing ones, matching HTTP
- **it:** rejects a second trigger via create-automation-component-tool
- **it:** forbids create component when the user only has automations.index
- **it:** does not create a component on an automation from another frame via the tool
- **it:** deletes via the tool and forbids delete when the user only has automations.edit
- **it:** does not delete an automation from another frame via the tool
- **it:** reads logs via the tool matching the HTTP logs route
- **it:** refuses deleting the trigger via the tool with the same slug as HTTP
- **it:** links a new action under an existing condition via create-automation-component-tool (D11)
- **it:** deletes an action and cascades condition children via the tool matching HTTP
- **it:** forbids component deletion when the user only has neighboring index permission
- **it:** edits a component config via the tool matching the HTTP patch
- **it:** forbids activate when the user only has automations.index
- **it:** forbids deactivate when the user only has automations.index
- **it:** does not deactivate an automation from another frame via the tool
- **it:** forbids shell edit when the user only has automations.index
- **it:** does not edit the shell of an automation from another frame via the tool
- **it:** forbids edit component when the user only has automations.index
- **it:** does not edit a component of an automation from another frame via the tool
- **it:** does not delete a component of an automation from another frame via the tool
- **it:** rejects nested branches on a non-condition create via the tool with the same slug as HTTP
- **it:** does not increment automation usage when HTTP and MCP reject a cross-frame trigger relation
- **it:** links an existing action through a condition create tool without replacing its data
- **it:** rejects a root component id through the create tool without changing the existing component
- **it:** rejects an invalid component variant through the edit tool with the HTTP validation error
- **it:** validates the merged component state when the edit tool changes only the variant
- **it:** rejects a mismatched component variant over HTTP and MCP without changing persisted state
- **it:** rejects an undeclared trigger relation over HTTP and MCP without creating automations
- **it:** rejects unknown component enum values on the create component tool
- **it:** rejects create and edit component tool relations from another frame
- **it:** rejects a component tool create when its type disagrees with the catalog variant
- **it:** rejects clearing the filtered project scope through the edit tool and keeps the saved filter
- **it:** rejects linking an action from another automation and a non-action into a branch
- **it:** rejects null and wrong types for each automation and component id tool argument
- **it:** preserves nullable edit arguments and rejects wrong types for every edit component tool field

### `tests/Feature/Mcp/Tools/GetAutomationCatalogToolTest.php`
- **it:** is registered on ToolProvider and ManagementServer
- **it:** returns the same catalog shape as the HTTP endpoint
- **it:** refuses to read the catalog when the frame context is missing
- **it:** declares an outputSchema for components and variables
- **it:** forbids the tool when the user only has automations.edit
- **it:** runs catalog and today tools as an agent through ToolProvider
- **it:** resolves the frame before loading the catalog
- **it:** returns false from checkAuthorization when the user is null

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
- **it:** pins automation tool failureContext payloads (mutation)
- **it:** builds json schemas for automation mcp tools

### `tests/Feature/TemplateEngine/TemplateServiceTest.php`
- **describe:** TemplateService
- **it:** renders simple template with variables
- **it:** renders template with conditionals
- **it:** renders template with loops
- **it:** renders template with filters
- **it:** throws exception for syntax errors
- **it:** renders templates with ContextBuilder
- **it:** maintains security by not allowing dangerous tags and methods
- **it:** lists registered providers and the context builder
- **it:** rejects unknown providers and providers that cannot handle the parameters
- **it:** decodes json strings and leaves arrays untouched
- **it:** rethrows template failures and wraps other render errors

### `tests/Unit/Automation/Catalog/ConfigFieldTest.php`
- **it:** accepts a BackedEnum class-string and publishes its values
- **it:** still accepts an explicit value list
- **it:** omits null catalog keys and maps nested properties
- **it:** drops null relation-slot catalog keys via array_filter
- **it:** rejects a non-BackedEnum class-string
- **it:** derives validation rules with the catalog enum values and required_if literal
- **it:** boots RelationSlot used by catalog definitions
- **it:** covers ConfigRuleHelpers frame existence and channel/content helpers
- **it:** publishes only non-null catalog keys and maps nested properties
- **it:** maps catalog field types onto laravel rules

### `tests/Unit/Automation/Catalog/VariableCatalogTest.php`
- **it:** publishes the frozen runtime_context shape from the catalog snapshot
- **it:** refuses to list providers when the template engine is not TemplateService

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# DOP-1142 — [Config IA] 2.2 Automações configuráveis pelo MCP

_Dumped at 2026-12-18T10:11:21-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `01a0a6a3-7f5b-73af-9aef-7ecc9c2c9460`
- code: `DOP-1142`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite ao agente criar, editar, ativar, desativar e excluir automações e consultar as últimas execuções.

## Current funnel step

- `1452` QA/CR (catalog: **QA/CR**)

## Tags

_N:N project ↔ funnel tag. Branch `grupo` uses tags whose `project_funnel_id` is this dump's funnel (`286`)._

### This funnel (`286` Dev - Olie Principal)

- **História** (`id` 584, `project_funnel_id` 286)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): ver o que tem que alterar

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

