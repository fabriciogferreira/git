# Gap seed — DOP-1143

- status: `ready`
- measured_at: 2026-12-08T16:44:39
- tip: `f45007ce0f77773de75ac5366c7440fe0bc5b179`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1143/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1143/worktree/git/olie/cards/DOP-1143`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Policies/AutomationPolicy.php`

## Tests (change-set)

### `tests/Feature/Automation/CRUD/AutomationCRUDAuthorizationTest.php`
- **describe:** automation authorization tests
- **it:** should forbid listing if missing permission
- **it:** should forbid creation if missing permission
- **it:** should forbid editing if missing permission
- **it:** should forbid deletion if missing permission
- **it:** should forbid log listing if missing permission
- **it:** allows show when the user has automations.index
- **it:** forbids show when the user only has the neighboring automations.edit permission
- **it:** answers 404 when showing an automation from another frame
- **it:** allows show for the Property owner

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
- **it:** forbids users without automations.index
- **it:** only counts the cards the user is allowed to see
- **describe:** simulated conditions match the real condition handlers
- **it:** gives the same answer as the handler for every card
- **describe:** durable running logs and cross-hop cycle guard
- **it:** persists a RUNNING automation log when the instance registers
- **it:** skips persisting RUNNING when the cycle guard refuses registration
- **it:** honors blocked automation ids for isAutomationRunning and count

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# DOP-1143 — [Config IA] Corrigir permissão para abrir uma automação

_Dumped at 2026-12-08T16:40:57-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a0a6a3-f053-7076-aeae-5fb5a18307ae`
- code: `DOP-1143`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Corrige o erro que impede quem não é dono do ambiente de abrir uma automação.

## Current funnel step

- `1452` QA/CR (catalog: **QA/CR**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): Tem que ver

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

