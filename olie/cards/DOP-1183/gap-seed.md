# Gap seed — DOP-1183

- status: `ready`
- measured_at: 2026-12-01T10:02:27
- tip: `d00a44475b25affb00b009957bee94cb023d4582`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1183/worktree/api-main`
- spec_dir: `/home/fabricio/git/olie/cards/DOP-1183`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Console/Commands/RepairInterruptedAutomationStateCommand.php`
- `app/Enums/Automation/AutomationExecutionStatusEnum.php`
- `app/Events/ProjectFunnel/Steps/FunnelStepMovedEvent.php`
- `app/Jobs/CheckAutomationDateSchedulesJob.php`
- `app/Jobs/FireProjectStepMovedAutomation.php`
- `app/Jobs/ProjectIdleInStepAutomationJob.php`
- `app/Jobs/ProjectIdleInStepProjectJob.php`
- `app/Jobs/TriggerAutomationDateJob.php`
- `app/Listeners/ProjectFunnel/Steps/StepMovedListener.php`
- `app/Models/Automate/AutomationDateSchedule.php`
- `app/Models/Automate/AutomationLog.php`
- `app/Services/Automation/ComponentsHandler/Trigger/ProjectStepMovedTrigger.php`
- `app/Services/Automation/Instance/AutomationExecutionManager.php`
- `app/Services/Automation/Instance/AutomationRunInstance.php`
- `app/Services/Automation/Logging/AutomationExecutionLogger.php`
- `app/Services/Automation/Logging/MarkInterruptedAutomationExecutionLogs.php`
- `app/Services/Automation/Repair/RepairInterruptedAutomationState.php`
- `app/Services/ProjectFunnel/LinkProjectToFunnelStep.php`
- `app/Traits/UsesSystemAccount.php`

## Tests (change-set)

### `tests/Feature/Auth/SystemAccountTest.php`
- **describe:** System Account Trait Tests
- **it:** should activate system account and restore original user
- **it:** should have system account attribute set to true when activated
- **it:** should restore original user even when an exception occurs
- **it:** should log system account activation and deactivation
- **it:** does not log or mutate auth on deactivate after a completed cycle
- **it:** should handle manual activation and deactivation
- **it:** should maintain original user when deactivating without previous activation
- **it:** restores an Application subject after system account activation
- **it:** forgets auth when no user was active before system account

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
- **it:** should fail because there is a step blocking for funnel status
- **it:** should fail because there is a step blocking for funnel tag
- **it:** should fail when trying to link a step from a different frame

### `tests/Feature/Jobs/CheckAutomationDateSchedulesJobTest.php`
- **it:** dispatches TriggerAutomationDateJob for a schedule whose project still exists
- **it:** does not crash and removes the orphaned schedule when its project was soft-deleted
- **it:** processes valid schedules and cleans orphans in the same run without dropping the valid one
- **it:** ignores schedules that are not due yet or already triggered
- **it:** dispatches every due schedule across multiple chunks
- **it:** logs and continues when forcing the frame throws for a due schedule
- **it:** logs context from failed() including a null exception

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

### `tests/Feature/Jobs/ProjectIdleInStepAutomationJobTest.php`
- **it:** dispatches one ProjectIdleInStepProjectJob per eligible project step
- **it:** does not dispatch idle jobs when the frame is read-only
- **it:** dispatches an eligible idle project once the frame is active again
- **it:** does not dispatch job for project steps created too recently
- **it:** does not dispatch job when ProjectStepIdle already exists and repeat is false
- **it:** dispatches job when repeat is true and ProjectStepIdle is old enough
- **it:** does not dispatch job when repeat is true but ProjectStepIdle was updated recently
- **it:** skips automation when no funnel step is configured
- **it:** skips automation when time config is missing
- **it:** does not dispatch job for project steps belonging to deleted projects
- **it:** does not dispatch job for project steps belonging to template projects
- **it:** exposes a stable uniqueId for the automation
- **it:** logs context from failed() including a null exception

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
- **it:** runs on the automation queue with a 30s timeout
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

### `tests/Feature/Service/Automation/RepairInterruptedAutomationStateTest.php`
- **it:** repairs dual-step links by keeping the newest pivot and dispatching FunnelStepMovedEvent
- **it:** dry-runs dual-step findings without mutating pivots or dispatching events
- **it:** dry-runs multiple dual-step groups without stopping after the first
- **it:** does not treat multi-step funnels as dual-step defects
- **it:** detaches dual-steps without events when dispatch_events is false
- **it:** skips dual-step groups for soft-deleted or template projects and still repairs valid ones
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
- **it:** allows move when an incoming DESCENDANTS FILTER has no projects in scope
- **it:** evaluates an incoming DESCENDANTS FILTER against child projects

### `tests/Service/ProjectFunnel/LinkProjectToFunnelStepInterruptibilityTest.php`
- **it:** rolls back an interrupted attach so the project does not stay on two steps
- **it:** converges a dual-step project already on the target instead of failing forever
- **it:** runs ProjectStepOrderUpdate when converging a dual-step link onto a sorted step
- **it:** still rejects already-linked when the project is only on the target step
- **it:** keeps skip_if_already_linked as a no-op even when dual-step
- **it:** does not converge already-linked when multi-step allows both links
- **it:** skips incoming restriction checks when the project is on multiple steps at once
- **it:** dispatches BOTH_MOVED when multi-step keeps sibling links
- **it:** still unlinks siblings when multi-step is off even if unlink_others is false
- **it:** implements ShouldDispatchAfterCommit so cascade waits for a durable pivot
- **it:** exposes broadcast channels, slim payload, webhook slug, and funnel webhook context
- **it:** discards FunnelStepMovedEvent when the surrounding transaction rolls back
- **it:** delivers FunnelStepMovedEvent only after the surrounding transaction commits

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# DOP-1183 — Automação interrompida no meio deixa o projeto em estado inconsistente

_Dumped at 2026-12-01T09:45:22-03:00_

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

## Docs form (Pre-QA)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Não
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): —
```

