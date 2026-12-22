# Gap seed — DL-235

- status: `ready`
- measured_at: 2026-12-22T13:22:32
- tip: `16f846cd846ec4cc95fb078670ca644cf4531f94`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-dl-235/worktree/LocavApi`
- worktree: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-dl-235/worktree`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-dl-235/worktree/git/locav/cards/DL-235`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[] from every changed repo (Pest, Vitest, Playwright, Cypress, other suite files). Report exactly one exit: **No tests to add** or **Tests to add** (title + description + repo/layer each). Missing front tests are gaps even when Pest is complete. Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## Repos (change-set)

- `LocavApi` (pest, changed, 10 path(s))
  - `app/Http/Controllers/MonthlyPaymentsReportController.php`
  - `app/Http/Requests/Report/MonthlyPaymentsReportRequest.php`
  - `app/Policies/MonthlyPaymentsReportPolicy.php`
  - `app/Providers/AppServiceProvider.php`
  - `app/Services/FinancialLedgerService.php`
  - `app/Services/MonthlyPaymentsReportService.php`
  - `database/migrations/2026_12_21_130000_add_monthly_payments_report.php`
  - `database/seeders/FeatureSeeder.php`
  - `routes/api.php`
  - `tests/Feature/Reports/MonthlyPaymentsReportTest.php`
- `locav-front` (front, changed, 7 path(s))
  - `cypress/e2e/reports/monthly-payments.cy.ts`
  - `cypress/fixtures/monthly-payments.json`
  - `src/app/(private)/dashboard/reports/payments-monthly/page.tsx`
  - `src/components/breadcrumb/dictionary.ts`
  - `src/hooks/query/reports/use-monthly-payments-report.ts`
  - `src/utils/query-client.ts`
  - `tests/reports/monthly-payments.test.ts`

## App files (api-main change-set)

- `app/Http/Controllers/MonthlyPaymentsReportController.php`
- `app/Http/Requests/Report/MonthlyPaymentsReportRequest.php`
- `app/Policies/MonthlyPaymentsReportPolicy.php`
- `app/Providers/AppServiceProvider.php`
- `app/Services/FinancialLedgerService.php`
- `app/Services/MonthlyPaymentsReportService.php`

## Tests (change-set, every repo)

### `LocavApi` / `tests/Feature/Reports/MonthlyPaymentsReportTest.php` (pest)
- _(no it/test/describe titles found)_

### `locav-front` / `cypress/e2e/reports/monthly-payments.cy.ts` (cypress)
- **it:** @session
- **describe:** Monthly receivable and received payments
- **it:** defaults to the full current month and shows both tables with summary totals for all pages
- **it:** @monthly
- **it:** paginates the two tables independently and resets both when the month changes
- **it:** does not expose or request the report for a non-admin
- **it:** does not apply an invalid year or request data while filters are being edited
- **it:** shows a recoverable error and works on a phone
- **it:** @retry

### `locav-front` / `tests/reports/monthly-payments.test.ts` (unit)
- **describe:** Monthly payment report
- **it:** sends the selected month and independent page numbers and preserves global totals
- **it:** accepts receipts without identified customer details
- **it:** invalidates the month report after financial mutations

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# DL-235 — Relatório: Pagamentos a receber e pagamentos recebidos em um determinado período

_Dumped at 2026-12-22T13:16:37-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `019bfa69-ceb5-72ed-920b-84c22b8a256a`
- code: `DL-235`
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

