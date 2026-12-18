# Gap seed — LCV-39

- status: `ready`
- measured_at: 2026-12-17T21:39:23
- tip: `68c214713f2725fc370f6fed63ce2c17e3a7c67e`
- api_main: `/home/fabricio/git/locav/LocavApi`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-lcv-39/worktree/git/locav/cards/LCV-39`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Enums/PaymentMethodEnum.php`
- `app/Http/Controllers/UserController.php`
- `app/Http/Resources/User/UserFull.php`
- `app/Http/Resources/User/UserSimple.php`
- `app/Models/Customer.php`

## Tests (change-set)

### `tests/Feature/Order/OrderShowItemsByConstructionTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/User/UserPaymentMethodsTest.php`
- **it:** stores preferred payment methods on customer create
- **it:** rejects invalid payment methods on customer create
- **it:** rejects non-array payment methods on customer create
- **it:** rejects duplicate payment methods on customer create
- **it:** updates preferred payment methods on customer edit
- **it:** rejects invalid payment methods on customer update
- **it:** rejects non-array payment methods on customer update
- **it:** rejects duplicate payment methods on customer update
- **it:** returns payment methods on customer show
- **it:** returns empty payment methods when none are set
- **it:** loads charge address helpers on the customer model
- **it:** builds permission features on user full resource
- **it:** includes seller payload on user simple resource

## Notebook titles

- Caderno — index
- notebook_id: `01a21ce3-dc24-7201-a3c3-8d350eb505e6`
- default_page_id: `11774`
- pages: **2**
- [Página principal](./11774-p-gina-principal.md) (`11774`)
- [Como validar em produção](./12435-como-validar-em-produ-o.md) (`12435`)

## project.md excerpt

```markdown
# LCV-39 — Perfil do cliente - Adicionar forma de pagamento

_Dumped at 2026-12-17T21:24:01-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `01a21ce3-db41-7150-bdaa-99fb43ab0bf5`
- code: `LCV-39`
- parent_id: `None`
- funnel: `333` Dev - Locav

## Description

[MELHORIA] Card referente a uma `melhoria` do projeto.

Exemplo para título:
- Checkout - Simplificar fluxo de pagamento.
- Dashboard - Melhorar visualização dos indicadores.

## Current funnel step

- `1730` Em andamento (catalog: **Em andamento**)

## Tags

_N:N project ↔ funnel tag. Branch `grupo` uses tags whose `project_funnel_id` is this dump's funnel (`333`)._

### This funnel (`333` Dev - Locav)

- **Web** (`id` 2518, `project_funnel_id` 333)
- **Melhoria** (`id` 1639, `project_funnel_id` 333)

## Docs form (Finalize)

_No docs form on Dev - Locav (Finalize does not require pre-qa-docs.json)._

## Children

- Card Spec also dumps each direct child when `--with-children` (default).

- `LCV-38` — Relatório de vencimento - Saber o vencimentos que vão ocorrer dentro de um período de tempo (id `01a21cdc-5dd7-7013-9b56-a4e53578dd8b`)
```

