# Gap seed — DOP-1183

- status: `ready`
- measured_at: 2026-12-04T10:30:39
- tip: `e4ffbaff1c1848f4407fcca822fffc54aceadeca`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1183/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1183/worktree/git/olie/cards/DOP-1183`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Jobs/FireProjectStepMovedAutomation.php`
- `app/Jobs/ProjectIdleInStepProjectJob.php`
- `app/Listeners/ProjectFunnel/Steps/StepMovedListener.php`
- `app/Services/Automation/Instance/AutomationRunInstance.php`
- `app/Services/Automation/Repair/RepairInterruptedAutomationState.php`

## Tests (change-set)

### `tests/Feature/Automation/CRUD/AutomationCRUDTest.php`
- **describe:** automation CRUD tests
- **it:** should list all automations
- **it:** should create a new automation
- **it:** should create automation inactive if above limit
- **it:** should edit a automation
- **it:** should delete automation
- **it:** should list automation logs
- **it:** should list interrupted and running automation logs with their status
- **it:** keeps the most recent interrupted log within the history limit

### `tests/Feature/Automation/SimulateAutomationTest.php`
- **describe:** POST /automations/{automation}/simulate
- **it:** lists the cards in the trigger step and which actions would run for each branch of a condition
- **it:** stops the cards that fail a blocking condition
- **it:** treats a condition error like the engine: no branch runs and a blocking condition stops everyone
- **it:** counts only the cards the idle trigger would fire on in its next run
- **it:** evaluates the given project_ids instead of the trigger step
- **it:** evaluates in-step conditions with any and all semantics
- **it:** evaluates funnel status conditions
- **it:** evaluates filter checker conditions with their saved filter items
- **it:** reports a broken saved filter as a condition error instead of failing the request
- **it:** marks cards as undetermined when a condition cannot be simulated
- **it:** warns when the trigger has no step to take cards from and no project_ids were sent
- **it:** caps the sample with sample_size and keeps the totals
- **it:** runs nothing: no automation log, no execution count, no running instance left behind
- **describe:** POST /automations/{automation}/simulate guards
- **it:** validates project_ids and sample_size
- **it:** rejects cards from another frame
- **it:** answers 404 for an automation of another frame
- **it:** forbids users without automations.view
- **it:** only counts the cards the user is allowed to see
- **describe:** simulated conditions match the real condition handlers
- **it:** gives the same answer as the handler for every card
- **describe:** durable running logs and cross-hop cycle guard
- **it:** persists a RUNNING automation log when the instance registers
- **it:** skips persisting RUNNING when the cycle guard refuses registration
- **it:** honors blocked automation ids for isAutomationRunning and count
- **it:** resets cascade depth and casts blocked automation ids for the cycle guard
- **it:** includes cascade_event_id on ProjectStepMovedTrigger payloads only when present

### `tests/Feature/FunnelStep/ProjectStepMoveTest.php`
- **describe:** project step move
- **it:** should fail validation if the funnel is inactive
- **it:** should fail because there is a mandatory checklist that has not been checked
- **it:** should fail because a required form field was not answered
- **it:** should pass in the non-simultaneous link
- **it:** should pass when optional move options are omitted
- **it:** refuses the move when the project is not on the funnel and force link is omitted
- **it:** should pass in the simultaneous link
- **it:** should pass because there is a mandatory checklist checked
- **it:** should pass because a mandatory field of the form was answered
- **it:** should pass when creating a log when linking not simultaneously
- **it:** should pass when creating a log when linking simultaneously
- **it:** should fail because validation
- **it:** should fire the link and unlink events
- **it:** shouldn't trigger the events
- **it:** should fire link events
- **it:** queues FireProjectStepMovedAutomation after a successful unlink move
- **it:** skips setCauser when FireProjectStepMovedAutomation receives an empty causer type
- **it:** applies the user causer when FireProjectStepMovedAutomation handle runs
- **test:** created_at
- **it:** should fail because there is a step blocking for funnel status
- **it:** should fail because there is a step blocking for funnel tag
- **it:** should fail when trying to link a step from a different frame

### `tests/Feature/Jobs/FireProjectStepMovedAutomationTest.php`
- **it:** queues FireProjectStepMovedAutomation from StepMovedListener with parent skip ids
- **it:** stores null transition user ids when the authenticated principal is not a User
- **test:** id
- **test:** id
- **it:** does not dispatch unlink events when previous funnel steps are empty
- **it:** runs step-moved automations under the system account when handled
- **it:** does not fire automations when the project belongs to another frame
- **it:** does not fire automations when the frame is read-only
- **it:** blocks skip automation ids during handle and clears them after
- **it:** rejects registering the same automation while it is already running
- **it:** unregisters an automation run from the execution manager
- **it:** skips blocked parent automation ids via the cycle guard
- **it:** propagates blocked and live ids when queuing the next cascade hop
- **it:** assigns the mover via advanced syntax using the preserved user causer under the system account
- **test:** created_at
- **it:** queues FireProjectStepMovedAutomation with the authenticated user causer from StepMovedListener
- **it:** propagates the parent automation causer when Auth is not a User
- **it:** keeps the parent automation causer when Auth is the worker system account
- **it:** queues no causer when the system account runs a move with no automation in progress
- **it:** assigns the original mover in a real second cascade hop run by the worker
- **test:** created_at
- **it:** falls back to Auth user context when the preserved causer id no longer exists
- **it:** binds Auth::user in setUserContext when the causer id no longer resolves
- **it:** does not treat an Application Auth guard as a user causer fallback in setUserContext
- **it:** throws when a cascade run leaves no durable status so Horizon can retry
- **it:** queues FireProjectStepMovedAutomation with cascade depth 0 when no automation is running
- **it:** allows a fifth cascade hop at depth 4 and rejects the sixth at depth 5
- **test:** created_at
- **it:** does not count blocked automation ids toward the nested run depth limit
- **it:** counts the propagated cascade depth toward the nested run depth limit
- **it:** runs every automation on a step with more siblings than the nested run limit
- **it:** applies the propagated cascade depth while handling the job
- **test:** created_at
- **it:** marks only step-moved candidate logs interrupted from failed()
- **it:** does not interrupt skipAutomationIds parent logs from failed()
- **it:** accepts a null exception in failed() without throwing
- **it:** skips handle when the cascade completion cache is already set for the same event
- **it:** writes the cascade completion cache keyed by event after a successful handle
- **it:** records the cascade event id on the automation log so retries and repair match the same move
- **it:** still fires when the project re-enters the same step under a new cascade event
- **it:** does not re-run automations already completed for the same cascade event on retry
- **it:** skips an automation when per-event completion appears after the block list is built
- **it:** keeps a FAILED sibling from re-running or blocking the cascade
- **it:** skips an automation whose log already FAILED for the same cascade event
- **it:** retries an automation that was interrupted during the same cascade event
- **it:** queues at most one delayed recovery replay after tries are exhausted
- **it:** queues recovery replay for MaxAttemptsExceededException but not for unrelated errors
- **it:** normalizes string skip ids and duplicate skip entries when interrupting candidates
- **it:** does not queue recovery replay when the completion cache is already set
- **it:** stops A→B→A ping-pong across sequential cascade jobs via propagated skip ids
- **it:** preserves previous_step from the cascade trigger through interrupt into missed-cascade repair
- **it:** skips setCauser when causerType is an empty string
- **it:** string-casts Auth and parent causer ids when queuing the next hop
- **it:** exposes cascade_event_id on ProjectStepMovedTrigger toArray only when non-empty
- **it:** resets cascade depth and clamps negative depth to zero

### `tests/Feature/Jobs/ProjectIdleInStepProjectJobTest.php`
- **it:** fires AutomationTriggerReleaseEvent for the project
- **it:** creates a ProjectStepIdle record after firing the event
- **it:** updates existing ProjectStepIdle updated_at on re-fire
- **it:** skips and does not fire event for deleted project
- **it:** skips and does not fire event for template project
- **it:** exposes a stable uniqueId for automation and project step
- **it:** returns early when its batch was cancelled
- **it:** skips when the project step no longer exists
- **it:** does not create ProjectStepIdle when event dispatch throws
- **it:** skips idle record when ProjectStep disappears after trigger dispatch
- **it:** runs on the automation queue with a 60s timeout
- **it:** marks running automation logs interrupted from failed() and logs context
- **it:** accepts a null exception in failed() when the project step is gone

### `tests/Feature/Jobs/TriggerAutomationDateJobTest.php`
- **it:** marks the schedule as triggered and releases the trigger event for a live project
- **it:** does not crash and removes the orphaned schedule when its project was soft-deleted
- **it:** is a no-op when the schedule no longer exists
- **it:** leaves the schedule untriggered when the frame is read-only
- **it:** fires a schedule that stayed untriggered once the frame is active again
- **it:** is a no-op when the schedule was already triggered
- **it:** is still queued when a lock was left behind for the schedule
- **it:** runs on the automation queue with the critical timeout
- **it:** fires only once when another worker claims the schedule first
- **it:** keeps triggered false while the trigger event listeners run
- **it:** leaves the schedule retryable when the trigger throws after claiming
- **it:** reclaims a stale processing lease so the backup path can retry
- **it:** does not steal a fresh processing lease from another worker
- **it:** seals triggered when failed() finds a RUNNING log so backup cannot double-fire
- **it:** releases the lease from failed() when no RUNNING log existed yet
- **it:** releases the lease from failed() when the schedule row has no automation id
- **it:** accepts a null exception in failed() and skips interrupt when the schedule is gone
- **describe:** MarkInterruptedAutomationExecutionLogs coverage for date-job mutation gate
- **it:** marks running logs and asserts full interrupt log context
- **it:** marks running logs with null-exception fallbacks and keeps project scope optional
- **it:** creates a synthetic interrupted log for timeout with full payload keys
- **it:** creates a synthetic interrupted log for MaxAttemptsExceededException
- **it:** does not invent a synthetic log for a generic exception without a running row
- **it:** passes an integer automation id into MarkInterrupted from failed()

### `tests/Feature/Service/Automation/MarkInterruptedAutomationExecutionLogsTest.php`
- **it:** persists a running log and finalizes it as completed on the same run id
- **it:** resolves project_id from the top-level initialize payload
- **it:** finalizes as completed when the error key is absent
- **it:** saves a final log without a prior running row
- **it:** marks a running automation log as interrupted
- **it:** creates a synthetic interrupted log on timeout when no running row exists
- **it:** marks a running log interrupted with null exception fallbacks
- **it:** does not invent an interrupted log for a generic exception without a running row
- **it:** marks interrupted logs from ProjectIdleInStepProjectJob::failed
- **it:** accepts a missing project step and null exception in ProjectIdleInStepProjectJob::failed
- **it:** marks interrupted logs from TriggerAutomationDateJob::failed
- **it:** releases the processing lease from TriggerAutomationDateJob::failed when no running log exists
- **it:** releases the processing lease from TriggerAutomationDateJob::failed when automation_id cannot be resolved
- **it:** accepts a missing schedule and null exception in TriggerAutomationDateJob::failed
- **it:** finalizes a running log as failed when the logger recorded an error
- **it:** only interrupts running logs for the matching project
- **it:** does not rewrite completed logs when marking interrupted
- **it:** creates a synthetic interrupted log for MaxAttemptsExceededException
- **it:** records debug lines on the execution logger
- **it:** records condition component errors on the execution logger
- **it:** skips component execution when the cycle guard blocks the run
- **it:** writes a durable running log through AutomationRunInstance and completes it
- **it:** skips an empty project-universe action without failing the run
- **it:** interrupts the root flow when a blocking condition fails
- **it:** isolates a broken project-scope resolution to the failing action
- **it:** runs WHEN_TRUE children after a passing condition
- **it:** aggregates an empty project universe for a scoped condition
- **it:** records truncation metadata when the project universe exceeds the max
- **it:** fail-closes an ALL condition when the scoped universe is truncated
- **it:** isolates broken project-scope resolution on a condition component
- **it:** maps authorization failures from a component execute into a soft error result
- **it:** maps permission failures from a component execute into a soft error result
- **it:** keeps a scoped condition run alive when one project iteration throws
- **it:** falls back to Auth::user when the causer id no longer resolves
- **it:** skips user context when the causer is not a user
- **it:** runs WHEN_FALSE children after a failing condition
- **it:** keeps a scoped action run alive when one project iteration throws
- **it:** fail-closes a NONE condition when the scoped universe is truncated
- **it:** soft-fails the run when the concurrent automation limit is exceeded
- **it:** swallows lock-wait failures while incrementing automation executions
- **it:** rethrows non-lock failures while incrementing automation executions
- **it:** swallows deadlock failures while incrementing automation executions
- **it:** retries lock-wait failures then increments automation executions
- **it:** keeps truncated metadata on an ANY condition without fail-closed policy
- **it:** preserves truncated metadata when a scoped condition already errored
- **it:** uses the generic iteration slug when a non-domain exception escapes execute
- **it:** throws LogicException when a condition result has the wrong type
- **it:** does not interrupt flow for non-condition components
- **it:** does not interrupt flow when the condition passed
- **it:** does not interrupt flow when block_flow is explicitly false
- **it:** binds a null user when the causer is missing and Auth has no user
- **it:** returns aggregated conditions unchanged when universe meta is null
- **it:** skips universe meta merge when the result is not an action component result
- **it:** initializes missing universe_metadata when storing a unified component context
- **it:** resets cascade depth to zero and counts live runs plus depth
- **it:** prefers the resolved causer user over Auth when both are present
- **it:** does not treat an Application Auth guard as a user causer fallback
- **it:** logs condition error message context on the execution logger
- **it:** saves total_time as zero when finalize never set a duration
- **it:** treats truthy non-boolean has_error as a failed automation log
- **it:** deletes older automation logs beyond the retention window
- **it:** logs flow interruption with component variant context

### `tests/Feature/Service/Automation/RepairInterruptedAutomationStateTest.php`
- **it:** repairs dual-step links by keeping the newest pivot and dispatching FunnelStepMovedEvent
- **it:** dry-runs dual-step findings without mutating pivots or dispatching events
- **it:** dry-runs multiple dual-step groups without stopping after the first
- **it:** does not treat multi-step funnels as dual-step defects
- **it:** detaches dual-steps without events when dispatch_events is false
- **it:** skips dual-step groups for soft-deleted or template projects and still repairs valid ones
- **it:** continues dual-step repair after skipping invalid projects in the same scan
- **it:** skips a dual-step group when pivots drop below two before repair
- **it:** scopes dual-step scan by frame_id and ignores other frames
- **it:** runs every repair group when only is omitted
- **it:** keeps only-filter from repairing other groups that have findings
- **it:** marks stale RUNNING automation logs as interrupted
- **it:** dry-runs incomplete logs without writing and respects custom stale_minutes
- **it:** floors stale_minutes at 1 so zero does not treat brand-new RUNNING logs as stale
- **it:** accepts string stale_minutes via integer cast
- **it:** truncates float stale_minutes through integer cast
- **it:** clears stale date-schedule processing leases
- **it:** uses max of stale_minutes and PROCESSING_LEASE_MINUTES for lease age
- **it:** does not log lease repairs when nothing was repaired
- **it:** defaults artisan repair to dry-run unless --force is passed
- **it:** scopes incomplete-logs and stale-leases by --frame
- **it:** exposes the repair via artisan with dry-run and invalid --only
- **it:** passes frame and stale-minutes options through the artisan command
- **it:** re-queues missed step-moved cascades for interrupted logs without a later completed run
- **it:** scopes missed-cascade scan by project_id and keeps scanning after ineligible logs
- **it:** does not re-queue missed cascades when a completed run already followed the interrupt
- **it:** dry-runs missed cascades without dispatching FireProjectStepMovedAutomation
- **it:** filters missed-cascade repair by frame_id while scanning every eligible project
- **it:** ignores interrupted logs when the automation has no trigger component
- **it:** dedupes missed-cascade findings per project and funnel step pair
- **it:** skips missed-cascade candidates that fail eligibility guards
- **it:** renders missed-cascade findings via the artisan command
- **it:** passes previous_step from the interrupted log into the missed-cascade job
- **it:** skips sibling automations that already completed after the interrupt when re-queuing missed cascades
- **it:** skips siblings COMPLETED before the interrupt when they share cascade_event_id, and reuses that id on dispatch
- **it:** does not re-queue missed cascades for a project|step already covered by dual-steps events in the same run
- **it:** coerces non-array previous_step payload to an empty array when re-queuing missed cascades
- **it:** returns no skip automation ids when frame-scoped siblings no longer match the project frame

### `tests/Service/LinkProjectToFunnelStepTest.php`
- **it:** should call the service 
- **it:** test allow multi step with allow multi step config, unlink others config and if expect project in single step
- **it:** throws when the project funnel is inactive
- **it:** throws when the project is not linked to the funnel and force_funnel_link is false
- **it:** skips step restrictions when ignore_restrictions is true
- **it:** skips step blockings when ignore_step_blockings is true
- **it:** throws when an incoming TAG restriction is not satisfied
- **it:** throws when a funnel-tag step blocking is present
- **it:** treats a concurrent duplicate attach as already linked
- **it:** returns the project on concurrent duplicate attach when skip_if_already_linked is set
- **it:** evaluates an incoming ANCESTORS FILTER against parent projects
- **it:** allows move when an incoming DESCENDANTS FILTER has no projects in scope
- **it:** evaluates an incoming DESCENDANTS FILTER against child projects
- **it:** throws when required step checklist items are not filled
- **it:** throws when an incoming STEP restriction is not satisfied
- **it:** throws when an incoming STATUS restriction is not satisfied
- **it:** throws when an outgoing STEP restriction blocks leaving the current step
- **it:** treats a FILTER restriction without saved filter as not passing
- **it:** throws when a CURRENT FILTER restriction does not match the project
- **it:** evaluates DESCENDANTS FILTER with unlimited depth
- **it:** evaluates ANCESTORS FILTER with unlimited depth
- **it:** throws when a funnel-status step blocking is present
- **it:** skips step requirements when ignore_requirements is true
- **it:** fails closed when a FILTER restriction uses an illegal operator field
- **it:** allows move when an incoming ANCESTORS FILTER has no projects in scope
- **it:** allows move when an incoming TAG restriction is satisfied
- **it:** allows move when an incoming STATUS restriction is satisfied
- **it:** allows move when an incoming STEP restriction is satisfied
- **it:** evaluates DESCENDANTS FILTER depth past the available hierarchy
- **it:** fails a FILTER restriction when GetProjects cannot build the basis query
- **it:** evaluates ANCESTORS FILTER depth past the available hierarchy
- **it:** skips soft-deleted parents while walking ANCESTORS FILTER depth
- **it:** throws when an outgoing TAG restriction is not satisfied
- **it:** allows move when a CURRENT FILTER restriction matches the project
- **it:** skips requirement checks for funnel steps without an id
- **it:** rejects unknown restriction types as not passing
- **it:** stops ANCESTORS depth walk when the parent row is missing

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# DOP-1183 — Automação interrompida no meio deixa o projeto em estado inconsistente

_Dumped at 2026-12-04T10:07:29-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a0f77c-7378-7189-8c8f-d061a3ded52f`
- code: `DOP-1183`
- parent_id: `None`
- funnel: `286` Dev - Olie Principal

## Description

Quando uma automação é interrompida no meio, o projeto fica pela metade e a automação para de funcionar sem avisar.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Não
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): —
```

