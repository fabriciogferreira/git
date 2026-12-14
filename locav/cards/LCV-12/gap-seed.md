# Gap seed — LCV-12

- status: `ready`
- measured_at: 2026-12-14T18:07:14
- tip: `cb68f2ee38f305e207814455bae737a4eb168737`
- api_main: `/home/fabricio/git/locav/LocavApi`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-lcv-12/worktree/git/locav/cards/LCV-12`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Http/Controllers/AuthController.php`
- `app/Models/User.php`

## Tests (change-set)

### `tests/Feature/Auth/AuthLoginTest.php`
- **test:** auth controller login action is wired for sanctum tokens
- **test:** user model helpers used around auth cover role and relation methods
- **test:** login returns accessToken string and user for admin
- **test:** login token authenticates a private admin request
- **test:** login rejects invalid password
- **test:** login rejects unknown email
- **test:** login rejects seller users
- **test:** login rejects customer users
- **test:** login validates required fields
- **test:** first sign-in returns sanctum accessToken string
- **test:** reset password returns sanctum accessToken string

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# LCV-12 — Trocar autenticação do projeto - tirar Passport e usar Sanctum

_Dumped at 2026-12-14T17:20:44-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, tags, docs form).

## Meta

- id: `019ddf6b-214b-737a-9459-9c523d04850d`
- code: `LCV-12`
- parent_id: `None`
- funnel: `333` Dev - Locav

## Description

Criação rápida

## Current funnel step

- `1730` Em andamento (catalog: **Em andamento**)

## Tags

_N:N project ↔ funnel tag. Branch `grupo` uses tags whose `project_funnel_id` is this dump's funnel (`333`)._

### This funnel (`333` Dev - Locav)

- **Manutenção** (`id` 1001, `project_funnel_id` 333)

## Docs form (Finalize)

_No docs form on Dev - Locav (Finalize does not require pre-qa-docs.json)._
```

