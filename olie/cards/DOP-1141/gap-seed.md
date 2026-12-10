# Gap seed — DOP-1141

- status: `ready`
- measured_at: 2026-12-10T15:44:56
- tip: `7438f47e8182c480b459837610746c3a52298bab`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1141/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1141/worktree/git/olie/cards/DOP-1141`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Http/Controllers/AutomationController.php`
- `app/Mcp/Servers/ManagementServer.php`
- `app/Mcp/Tools/GetAutomationCatalogTool.php`
- `app/Services/AI/Providers/ToolProvider.php`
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
- `app/Services/Automation/SetupAutomation.php`
- `app/Services/Automation/Validator/ComponentValidator.php`
- `app/Services/TemplateEngine/DataProviders/Base/AbstractDataProvider.php`
- `app/Services/TemplateEngine/DataProviders/DynamicForm/GetFormAnswersDataProvider.php`
- `app/Services/TemplateEngine/DataProviders/Project/ProjectDetailsDataProvider.php`
- `app/Services/TemplateEngine/DataProviders/Project/ProjectDynamicFormsDataProvider.php`
- `app/Services/TemplateEngine/DataProviders/Project/ProjectMediasDataProvider.php`
- `app/Services/TemplateEngine/DataProviders/User/UserDetailsDataProvider.php`
- `app/Services/TemplateEngine/DataProviders/User/UserEmailDataProvider.php`

## Tests (change-set)

### `tests/Feature/Automation/Catalog/AutomationCatalogAgreementTest.php`
- **it:** publishes the relation model types the validator checks for create/update project date actions
- **it:** accepts a minimal config built from the catalog for every variant that declares required config
- **it:** rejects a payload that omits a required config key declared in the catalog
- **it:** rejects unknown config keys that the catalog does not declare
- **it:** declares configRules covering every catalog config field key for every variant
- **it:** rejects arbitrary config when a definition exposes no config fields

### `tests/Feature/Automation/Catalog/AutomationCatalogEndpointTest.php`
- **it:** returns the automation catalog with every variant and variables
- **it:** forbids the catalog when the user only has the neighboring automations.edit permission
- **it:** does not collide with the automation show route

### `tests/Feature/Automation/Catalog/ComponentDefinitionRegistryTest.php`
- **it:** registers a definition for every component variant
- **it:** maps each registered definition class through its static variant once
- **it:** lists exactly one definition class per enum case in DEFINITIONS
- **it:** fails loudly when a variant has no definition instead of accepting any config

### `tests/Feature/Automation/Validations/ActionRelationsCrossFrameValidationTest.php`
- **describe:** UPDATE_PROJECT_FUNNEL_STATUS_ACTION relations cross-frame validation
- **it:** accepts a funnel status from the current frame when not unlinking
- **it:** rejects a funnel status from another frame when not unlinking
- **it:** accepts a project funnel from the current frame when unlinking without affect
- **it:** rejects a project funnel from another frame when unlinking without affect
- **it:** rejects an empty relations list when not unlinking
- **describe:** UPDATE_FORM_COUNTER_ACTION relations cross-frame validation
- **it:** accepts a form edge from the current frame
- **it:** rejects a form edge from another frame
- **it:** rejects an empty relations list
- **describe:** ASSIGNEE_USERS_ACTION relations cross-frame validation
- **it:** accepts a user with a relationship to the current frame
- **it:** rejects a user with no relationship to the current frame
- **it:** rejects an empty relations list without advanced syntax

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

### `tests/Feature/Automation/Validations/AutomationComponentsGraphValidationTest.php`
- **it:** accepts root and condition-branched actions for when_true and when_false
- **it:** rejects invalid graph placements
- **it:** refuses SetupAutomation when the graph is invalid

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

### `tests/Feature/Mcp/Tools/GetAutomationCatalogToolTest.php`
- **it:** is registered on ToolProvider and ManagementServer
- **it:** returns the same catalog shape as the HTTP endpoint
- **it:** declares an outputSchema for components and variables
- **it:** forbids the tool when the user only has automations.edit

### `tests/Feature/Mcp/Tools/ToolAnnotationsTest.php`
- **describe:** mcp tool contract
- **it:** builds every registered tool on the shared BaseTool
- **describe:** mcp tool annotations
- **it:** declares every behavior hint explicitly on all management server tools
- **it:** annotates each tool consistently with its actual behavior

### `tests/Feature/Studio/StudioAccessControlTest.php`
- **describe:** studio access permission registry
- **it:** registers studio.access as a global permission owned by the Property role
- **it:** creates the permission through the migration, idempotently
- **it:** builds a frame-qualified app permission name
- **describe:** GET studio access
- **it:** lists the users and frame roles that hold studio.access
- **it:** never lists the global Property role nor holders of another frame
- **it:** requires frame_settings.view
- **it:** rejects application tokens
- **describe:** PUT studio access
- **it:** grants studio.access to the given users and roles
- **it:** revokes whoever left the lists (sync)
- **it:** empties the holders with empty lists but keeps the owner wildcard
- **it:** does not touch the holders of another frame
- **it:** rejects a user of another frame
- **it:** rejects a role of another frame
- **it:** rejects the global Property role
- **it:** rejects a missing list, garbage ids and duplicates
- **it:** requires frame_settings.edit.permissions
- **it:** lets a member with frame_settings.edit.permissions manage it
- **describe:** app access
- **it:** grants the app permission, created in the current frame
- **it:** lists the holders of the app
- **it:** answers empty lists for an app nobody was granted
- **it:** revokes whoever left the lists (sync)
- **it:** deletes the app permission when both lists are empty
- **it:** DELETE removes the app permission and every grant
- **it:** DELETE of an app never shared is a no-op
- **it:** keeps the same app key of another frame untouched
- **it:** rejects a user or a role of another frame and the Property role
- **it:** rejects an invalid app key
- **it:** requires studio.access
- **it:** lets a member with studio.access share an app
- **describe:** get-auth-user access keys
- **it:** gives the owner (wildcard) studio access and every app
- **it:** gives nothing to a member without grants
- **it:** reflects direct grants
- **it:** reflects grants through a role
- **it:** drops the app key once the access is revoked or the app deleted
- **it:** ignores app permissions named after another frame
- **describe:** frame scoping of each layer
- **it:** the request rules reject users and roles outside the frame on their own
- **it:** the sync service rejects users and roles outside the frame on its own
- **describe:** roles screen and app permissions
- **it:** setup-role keeps the app permissions the payload does not send
- **it:** setup-role never attaches the app permission of another frame
- **it:** hides the app permissions from the roles screen listing
- **describe:** app tokens
- **it:** keeps the tokens of generated apps out of the access endpoints
- **it:** lets the Studio own token (app:studio) reach the access endpoints
- **it:** still applies the permissions to the Studio token
- **it:** never lets a generated app mint the Studio token
- **it:** still reads get-auth-user with an app token
- **describe:** studio signature on the app endpoints
- **it:** passes a call signed for the authenticated user, frame, app and method
- **it:** rejects a call without the signature header
- **it:** rejects a malformed or wrong signature
- **it:** rejects a signature made with another secret
- **it:** accepts a timestamp inside the 300 s window
- **it:** rejects an expired signature or one from beyond the window ahead
- **it:** rejects a signature bound to another user, frame, app or method
- **it:** rejects every call while the secret is not configured (fails closed)
- **it:** keeps the studio access endpoint free of the signature
- **describe:** manage all apps permission
- **it:** registers studio.apps.manage as a global permission
- **it:** creates the permission through the migration, idempotently
- **it:** gives the owner (wildcard) studio_manage_apps in get-auth-user
- **it:** denies studio_manage_apps to a member without the grant, even with studio.access
- **it:** reflects a direct grant or a grant through a role
- **it:** does not count a grant made in another frame
- **describe:** app ownership transfer
- **it:** answers the new owner of the app
- **it:** accepts a target that holds studio.access through a role or the owner wildcard
- **it:** lets any member with studio.access call it (the Worker checks owner or manager)
- **it:** requires studio.access from the caller
- **it:** rejects a call without signature or with a wrong one
- **it:** rejects a missing or malformed user_id
- **it:** rejects a user that does not exist
- **it:** rejects a user of another frame only
- **it:** rejects a member that is not active
- **it:** rejects a member without studio.access, with a clear message
- **it:** ignores studio.access the target holds only in another frame
- **it:** takes the frame from the token, never from the body or the query
- **it:** validates the new owner in the frame of the token even when the body names another
- **it:** rejects an invalid app key
- **it:** keeps generated app tokens out of the endpoint
- **it:** persists nothing in the database
- **it:** the request rules reject users outside the frame or inactive on their own
- **it:** the service rejects users outside the frame or without studio.access on its own
- **describe:** signed app endpoints for managers
- **it:** accepts a caller holding studio.access or studio.apps.manage
- **it:** refuses a caller holding neither permission
- **it:** lets a manager share an app for real
- **it:** still refuses a manager grant made in another frame
- **describe:** transfer target message
- **it:** explains in the app locale that the new owner needs studio.access

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# DOP-1141 — [Config IA] 2.1 Catálogo de automações: gatilhos, condições, ações e variáveis

_Dumped at 2026-12-10T15:10:17-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a0a6a3-0e6a-73b1-b304-09f0d3be43a5`
- code: `DOP-1141`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Disponibiliza a lista de gatilhos, condições, ações e variáveis das automações, com o que cada opção exige.

## Current funnel step

- `1452` QA/CR (catalog: **QA/CR**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): Adicionar a rota nova na docs

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

