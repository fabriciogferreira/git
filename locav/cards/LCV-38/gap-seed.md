# Gap seed — LCV-38

- status: `ready`
- measured_at: 2026-12-22T13:27:58
- tip: `bf8b3f1461ad4665fb5b52944248341a7b0cb68a`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-lcv-38/worktree/LocavApi`
- worktree: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-lcv-38/worktree`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-lcv-38/worktree/git/locav/cards/LCV-38`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[] from every changed repo (Pest, Vitest, Playwright, Cypress, other suite files). Report exactly one exit: **No tests to add** or **Tests to add** (title + description + repo/layer each). Missing front tests are gaps even when Pest is complete. Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## Repos (change-set)

- `LocavApi` (pest, changed, 12 path(s))
  - `app/Enums/PaymentMethodEnum.php`
  - `app/Http/Controllers/ContractDueReportController.php`
  - `app/Http/Requests/Report/ContractDueReportRequest.php`
  - `app/Policies/FinancialReportPolicy.php`
  - `app/Providers/AppServiceProvider.php`
  - `app/Services/ContractDueReportExportService.php`
  - `app/Services/ContractDueReportService.php`
  - `app/Services/FinancialLedgerService.php`
  - `database/migrations/2026_12_21_150000_add_contract_due_dates_report.php`
  - `database/seeders/FeatureSeeder.php`
  - `routes/api.php`
  - `tests/Feature/Reports/ContractDueReportTest.php`
- `locav-front` (front, changed, 7 path(s))
  - `cypress/e2e/reports/contract-due-dates.cy.ts`
  - `cypress/fixtures/contract-due-report.json`
  - `src/app/(private)/dashboard/reports/contract-due-dates/page.tsx`
  - `src/components/breadcrumb/dictionary.ts`
  - `src/hooks/query/reports/use-contract-due-report.ts`
  - `src/utils/contract-due-report.ts`
  - `src/utils/query-client.ts`

## App files (api-main change-set)

- `app/Enums/PaymentMethodEnum.php`
- `app/Http/Controllers/ContractDueReportController.php`
- `app/Http/Requests/Report/ContractDueReportRequest.php`
- `app/Policies/FinancialReportPolicy.php`
- `app/Providers/AppServiceProvider.php`
- `app/Services/ContractDueReportExportService.php`
- `app/Services/ContractDueReportService.php`
- `app/Services/FinancialLedgerService.php`

## Tests (change-set, every repo)

### `LocavApi` / `tests/Feature/Reports/ContractDueReportTest.php` (pest)
- _(no it/test/describe titles found)_

### `locav-front` / `cypress/e2e/reports/contract-due-dates.cy.ts` (cypress)
- **describe:** Contract due dates
- **it:** /dashboard/reports/contract-due-dates
- **it:** @session
- **it:** @report
- **it:** shows totals for all contracts, preferences and links to the financial history
- **it:** applies drafts only on submission, resets pagination and validates dates
- **it:** exports every page using applied filters and the session token
- **it:** @export

## Notebook titles

- Caderno — index
- notebook_id: `01a21cdc-5f2c-7182-a0e6-f465de366cc0`
- default_page_id: `11771`
- pages: **1**
- [Página principal](./11771-p-gina-principal.md) (`11771`)

## project.md excerpt

```markdown
# LCV-38 — Relatório de vencimento - Saber o vencimentos que vão ocorrer dentro de um período de tempo

_Dumped at 2026-12-22T13:15:05-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `01a21cdc-5dd7-7013-9b56-a4e53578dd8b`
- code: `LCV-38`
- parent_id: `01a21ce3-db41-7150-bdaa-99fb43ab0bf5`
- funnel: `333` Dev - Locav

## Description

[FEATURE] Card referente a uma `feature` do projeto.

Exemplo para título:
- Recuperação de senha - Permitir redefinir senha por e-mail
- Produtos - Cadastro de variações

## Current funnel step

- `1732` QA/CR (catalog: **QA/CR**)

## Tags

_N:N project ↔ funnel tag. Branch `grupo` uses tags whose `project_funnel_id` is this dump's funnel (`333`)._

### This funnel (`333` Dev - Locav)

- **Feature** (`id` 1638, `project_funnel_id` 333)
- **Web** (`id` 2518, `project_funnel_id` 333)

## Docs form (Finalize)

_No docs form on Dev - Locav (Finalize does not require pre-qa-docs.json)._

## Parent

- parent_id: `01a21ce3-db41-7150-bdaa-99fb43ab0bf5`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

