# Gap seed — DOP-1141

- status: `ready`
- measured_at: 2026-12-14T08:58:18
- tip: `e5a78320d9e433ef903ea7971547ad4577b560f8`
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

### `tests/Unit/Automation/Catalog/ConfigFieldTest.php`
- **it:** accepts a BackedEnum class-string and publishes its values
- **it:** still accepts an explicit value list
- **it:** rejects a non-BackedEnum class-string

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# DOP-1141 — [Config IA] 2.1 Catálogo de automações: gatilhos, condições, ações e variáveis

_Dumped at 2026-12-14T08:55:28-03:00_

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

