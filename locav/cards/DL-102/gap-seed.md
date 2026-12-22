# Gap seed — DL-102

- status: `ready`
- measured_at: 2026-12-22T13:47:47
- tip: `f33a881192f9935b1c4a9c20af966441027ac85a`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-dl-102/worktree/LocavApi`
- worktree: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-dl-102/worktree`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-dl-102/worktree/git/locav/cards/DL-102`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[] from every changed repo (Pest, Vitest, Playwright, Cypress, other suite files). Report exactly one exit: **No tests to add** or **Tests to add** (title + description + repo/layer each). Missing front tests are gaps even when Pest is complete. Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## Repos (change-set)

- `LocavApi` (pest, changed, 9 path(s))
  - `app/Http/Controllers/MonthlyAccountingReportController.php`
  - `app/Http/Requests/Report/MonthlyAccountingReportRequest.php`
  - `app/Policies/MonthlyAccountingReportPolicy.php`
  - `app/Providers/AppServiceProvider.php`
  - `app/Services/MonthlyAccountingReportService.php`
  - `database/migrations/2026_12_21_120000_add_monthly_accounting_report.php`
  - `database/seeders/FeatureSeeder.php`
  - `routes/api.php`
  - `tests/Feature/Reports/MonthlyAccountingReportTest.php`
- `locav-front` (front, changed, 10 path(s))
  - `cypress/e2e/reports/monthly-accounting.cy.ts`
  - `cypress/fixtures/accounting-order.json`
  - `cypress/fixtures/monthly-accounting.json`
  - `src/app/(private)/dashboard/reports/accounting-monthly/page.tsx`
  - `src/components/breadcrumb/dictionary.ts`
  - `src/components/compensation/see-compensation-button.tsx`
  - `src/hooks/query/compensations/use-compensation-by-id.ts`
  - `src/hooks/query/reports/use-monthly-accounting-report.ts`
  - `src/utils/query-client.ts`
  - `tests/reports/monthly-accounting.test.ts`

## App files (api-main change-set)

- `app/Http/Controllers/MonthlyAccountingReportController.php`
- `app/Http/Requests/Report/MonthlyAccountingReportRequest.php`
- `app/Policies/MonthlyAccountingReportPolicy.php`
- `app/Providers/AppServiceProvider.php`
- `app/Services/MonthlyAccountingReportService.php`

## Tests (change-set, every repo)

### `LocavApi` / `tests/Feature/Reports/MonthlyAccountingReportTest.php` (pest)
- _(no it/test/describe titles found)_

### `locav-front` / `cypress/e2e/reports/monthly-accounting.cy.ts` (cypress)
- **it:** @session
- **describe:** Monthly accounting report
- **it:** defaults to the current month and displays four process types, their allocations and global totals
- **it:** @accounting
- **it:** paginates with global totals, validates the year and applies the selected month from page one
- **it:** opens the existing detail dialog for each of the four process types only when requested
- **it:** rejects non-admin access without loading financial data
- **it:** allows retrying after a request error
- **it:** @retry

### `locav-front` / `tests/reports/monthly-accounting.test.ts` (unit)
- **describe:** Monthly accounting report
- **it:** requests the selected year, month and page while preserving the accounting allocation
- **it:** rejects invalid allocation periods in an API response
- **it:** refreshes cached accounting totals after financial mutations

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# DL-102 — Relatório contabil mensal

_Dumped at 2026-12-22T13:40:12-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `9e3e3667-ab63-4a09-8790-e1e474471020`
- code: `DL-102`
- parent_id: `None`
- funnel: `333` Dev - Locav

## Description

Criação rápida

## Current funnel step

- `1732` QA/CR (catalog: **QA/CR**)

## Tags

_N:N project ↔ funnel tag. Branch `grupo` uses tags whose `project_funnel_id` is this dump's funnel (`333`)._

### This funnel (`333` Dev - Locav)

- **Feature** (`id` 1638, `project_funnel_id` 333)
- **Web** (`id` 2518, `project_funnel_id` 333)

## Docs form (Finalize)

_No docs form on Dev - Locav (Finalize does not require pre-qa-docs.json)._
```

