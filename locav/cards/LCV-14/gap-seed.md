# Gap seed — LCV-14

- status: `ready`
- measured_at: 2026-12-22T13:51:01
- tip: `183e23a875c81c5818f66bf832d6dfbd741a081b`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-lcv-14/worktree/LocavApi`
- worktree: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-lcv-14/worktree`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-lcv-14/worktree/git/locav/cards/LCV-14`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[] from every changed repo (Pest, Vitest, Playwright, Cypress, other suite files). Report exactly one exit: **No tests to add** or **Tests to add** (title + description + repo/layer each). Missing front tests are gaps even when Pest is complete. Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## Repos (change-set)

- `LocavApi` (pest, changed, 87 path(s))
  - `app/Enums/FinancialProcessTypeEnum.php`
  - `app/Enums/PaymentMethodEnum.php`
  - `app/Enums/StockReplacementActionEnum.php`
  - `app/Enums/StockReplacementReasonEnum.php`
  - `app/Enums/StockReplacementStatusEnum.php`
  - `app/Http/Controllers/ChargeController.php`
  - `app/Http/Controllers/CompensationController.php`
  - `app/Http/Controllers/ContractDueReportController.php`
  - `app/Http/Controllers/CustomerOrderHistoryController.php`
  - `app/Http/Controllers/CustomerPaymentProfileController.php`
  - `app/Http/Controllers/DevolutionController.php`
  - `app/Http/Controllers/MonthlyAccountingReportController.php`
  - `app/Http/Controllers/MonthlyPaymentsReportController.php`
  - `app/Http/Controllers/OrderController.php`
  - `app/Http/Controllers/PaymentController.php`
  - `app/Http/Controllers/ReportsController.php`
  - `app/Http/Controllers/StockController.php`
  - `app/Http/Controllers/StockReplacementController.php`
  - `app/Http/Controllers/UserController.php`
  - `app/Http/Requests/Charge/ChargeStoreRequest.php`
  - `app/Http/Requests/Customer/CustomerFinancialDueDateRequest.php`
  - `app/Http/Requests/Customer/CustomerOrderHistoryRequest.php`
  - `app/Http/Requests/Customer/CustomerPaymentMethodRequest.php`
  - `app/Http/Requests/Customer/CustomerPaymentProfileRequest.php`
  - `app/Http/Requests/Payment/PaymentStoreRequest.php`
  - `app/Http/Requests/Report/ContractDueReportRequest.php`
  - `app/Http/Requests/Report/MonthlyAccountingReportRequest.php`
  - `app/Http/Requests/Report/MonthlyPaymentsReportRequest.php`
  - `app/Http/Requests/Stock/StockMaterialAmountRequest.php`
  - `app/Http/Requests/Stock/StockReplacementIndexRequest.php`
  - `app/Http/Requests/Stock/StockReplacementReviewRequest.php`
  - `app/Http/Resources/Financial/PaymentFull.php`
  - `app/Http/Resources/Order/CustomerOrderHistory.php`
  - `app/Http/Resources/Order/OrderSimple.php`
  - `app/Http/Resources/Report/ReportFinancial.php`
  - `app/Http/Resources/Report/ReportOrdersBySeller.php`
  - `app/Http/Resources/User/UserFull.php`
  - `app/Http/Resources/User/UserSimple.php`
  - `app/Jobs/ChargeMontlyJob.php`
  - `app/Models/Customer.php`
  - … 47 more
- `locav-front` (front, changed, 108 path(s))
  - `.gitignore`
  - `bunfig.toml`
  - `cypress/e2e/customers/payment-methods.cy.ts`
  - `cypress/e2e/financial/compensation-on-site.cy.ts`
  - `cypress/e2e/isolated/customer-methods.cy.ts`
  - `cypress/e2e/isolated/customer-order-history.cy.ts`
  - `cypress/e2e/isolated/devolution-create.cy.ts`
  - `cypress/e2e/isolated/financial-pendings-compensation.cy.ts`
  - `cypress/e2e/isolated/financial-reports.cy.ts`
  - `cypress/e2e/isolated/monthly-accounting.cy.ts`
  - `cypress/e2e/isolated/monthly-payments.cy.ts`
  - `cypress/e2e/isolated/pdf.cy.ts`
  - `cypress/e2e/order/construction-site-pagination.cy.ts`
  - `cypress/e2e/pdf/print-pdf.cy.ts`
  - `cypress/e2e/reports/customer-monthly-report.cy.ts`
  - `cypress/fixtures/contract-due-report.json`
  - `cypress/fixtures/customer-order-history-page-2.json`
  - `cypress/fixtures/customer-order-history.json`
  - `cypress/fixtures/customer.json`
  - `cypress/fixtures/financial-pending-detail-compensations.json`
  - `cypress/fixtures/financial-pendings-compensations.json`
  - `cypress/fixtures/monthly-accounting.json`
  - `cypress/fixtures/monthly-payments.json`
  - `cypress/fixtures/order.json`
  - `cypress/fixtures/orders.json`
  - `cypress/fixtures/payment-profile.json`
  - `cypress/fixtures/stock-replacements.json`
  - `cypress/support/isolated-session.ts`
  - `package.json`
  - `scripts/lint-changes.mjs`
  - `src/app/(private)/dashboard/_components/wrapper.tsx`
  - `src/app/(private)/dashboard/financial/customers/[userId]/construction/[constructionId]/payment/_components/new-payment-form.tsx`
  - `src/app/(private)/dashboard/financial/customers/[userId]/construction/_components/constructions-table.tsx`
  - `src/app/(private)/dashboard/financial/customers/[userId]/payment-profile/page.tsx`
  - `src/app/(private)/dashboard/financial/customers/_components/customer-payments-table-row.tsx`
  - `src/app/(private)/dashboard/order/new/_components/basic-order-data-form.tsx`
  - `src/app/(private)/dashboard/order/new/_components/order-form.tsx`
  - `src/app/(private)/dashboard/reports/accounting-monthly/page.tsx`
  - `src/app/(private)/dashboard/reports/contract-due-dates/page.tsx`
  - `src/app/(private)/dashboard/reports/customers-month/[id]/[year]/[month]/_components/customer-monthly-report.tsx`
  - … 68 more

## App files (api-main change-set)

- `app/Enums/FinancialProcessTypeEnum.php`
- `app/Enums/PaymentMethodEnum.php`
- `app/Enums/StockReplacementActionEnum.php`
- `app/Enums/StockReplacementReasonEnum.php`
- `app/Enums/StockReplacementStatusEnum.php`
- `app/Http/Controllers/ChargeController.php`
- `app/Http/Controllers/CompensationController.php`
- `app/Http/Controllers/ContractDueReportController.php`
- `app/Http/Controllers/CustomerOrderHistoryController.php`
- `app/Http/Controllers/CustomerPaymentProfileController.php`
- `app/Http/Controllers/DevolutionController.php`
- `app/Http/Controllers/MonthlyAccountingReportController.php`
- `app/Http/Controllers/MonthlyPaymentsReportController.php`
- `app/Http/Controllers/OrderController.php`
- `app/Http/Controllers/PaymentController.php`
- `app/Http/Controllers/ReportsController.php`
- `app/Http/Controllers/StockController.php`
- `app/Http/Controllers/StockReplacementController.php`
- `app/Http/Controllers/UserController.php`
- `app/Http/Requests/Charge/ChargeStoreRequest.php`
- `app/Http/Requests/Customer/CustomerFinancialDueDateRequest.php`
- `app/Http/Requests/Customer/CustomerOrderHistoryRequest.php`
- `app/Http/Requests/Customer/CustomerPaymentMethodRequest.php`
- `app/Http/Requests/Customer/CustomerPaymentProfileRequest.php`
- `app/Http/Requests/Payment/PaymentStoreRequest.php`
- `app/Http/Requests/Report/ContractDueReportRequest.php`
- `app/Http/Requests/Report/MonthlyAccountingReportRequest.php`
- `app/Http/Requests/Report/MonthlyPaymentsReportRequest.php`
- `app/Http/Requests/Stock/StockMaterialAmountRequest.php`
- `app/Http/Requests/Stock/StockReplacementIndexRequest.php`
- `app/Http/Requests/Stock/StockReplacementReviewRequest.php`
- `app/Http/Resources/Financial/PaymentFull.php`
- `app/Http/Resources/Order/CustomerOrderHistory.php`
- `app/Http/Resources/Order/OrderSimple.php`
- `app/Http/Resources/Report/ReportFinancial.php`
- `app/Http/Resources/Report/ReportOrdersBySeller.php`
- `app/Http/Resources/User/UserFull.php`
- `app/Http/Resources/User/UserSimple.php`
- `app/Jobs/ChargeMontlyJob.php`
- `app/Models/Customer.php`
- `app/Models/FinancialDueDate.php`
- `app/Models/Order.php`
- `app/Models/Payment.php`
- `app/Models/StockReplacement.php`
- `app/Policies/CustomerFinancialPolicy.php`
- `app/Policies/FinancialReportPolicy.php`
- `app/Policies/StockReplacementPolicy.php`
- `app/Providers/AppServiceProvider.php`
- `app/Services/ChargeService.php`
- `app/Services/CompensationService.php`
- `app/Services/ContractDueReportExportService.php`
- `app/Services/ContractDueReportService.php`
- `app/Services/CustomerMonthlyReportService.php`
- `app/Services/CustomerOrderHistoryService.php`
- `app/Services/CustomerPaymentProfileService.php`
- `app/Services/FinancialLedgerService.php`
- `app/Services/MonthlyAccountingReportService.php`
- `app/Services/MonthlyPaymentsReportService.php`
- `app/Services/PaymentService.php`
- `app/Services/StockMaterialAdjustmentService.php`
- `app/Services/StockReplacementService.php`

## Tests (change-set, every repo)

### `LocavApi` / `tests/Feature/Charge/ChargeStoreTest.php` (pest)
- _(no it/test/describe titles found)_

### `LocavApi` / `tests/Feature/Order/CustomerOrderHistoryTest.php` (pest)
- _(no it/test/describe titles found)_

### `LocavApi` / `tests/Feature/Payment/CustomerPaymentProfileTest.php` (pest)
- _(no it/test/describe titles found)_

### `LocavApi` / `tests/Feature/Payment/PaymentStoreTest.php` (pest)
- _(no it/test/describe titles found)_

### `LocavApi` / `tests/Feature/Reports/ContractDueReportTest.php` (pest)
- _(no it/test/describe titles found)_

### `LocavApi` / `tests/Feature/Reports/FinancialPendingsCompensationTest.php` (pest)
- _(no it/test/describe titles found)_

### `LocavApi` / `tests/Feature/Reports/MonthlyAccountingReportTest.php` (pest)
- _(no it/test/describe titles found)_

### `LocavApi` / `tests/Feature/Reports/MonthlyPaymentsReportTest.php` (pest)
- _(no it/test/describe titles found)_

### `LocavApi` / `tests/Feature/Reports/MonthlyUsageTest.php` (pest)
- **test:** id

### `LocavApi` / `tests/Feature/Reports/ReportsConsistencyTest.php` (pest)
- _(no it/test/describe titles found)_

### `LocavApi` / `tests/Feature/Stock/StockReplacementAuthorizationTest.php` (pest)
- _(no it/test/describe titles found)_

### `LocavApi` / `tests/Feature/Stock/StockReplacementTest.php` (pest)
- **it:** INACTIVE
- **it:** AVAILABLE

### `LocavApi` / `tests/Feature/User/CustomerPaymentMethodsTest.php` (pest)
- _(no it/test/describe titles found)_

### `LocavApi` / `tests/Feature/User/UserPaymentMethodsTest.php` (pest)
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

### `LocavApi` / `tests/Regression/ReportsConsistencyTest.php` (pest)
- _(no it/test/describe titles found)_

### `LocavApi` / `tests/Service/Charge/AutomaticChargeTest.php` (pest)
- _(no it/test/describe titles found)_

### `locav-front` / `cypress/e2e/customers/payment-methods.cy.ts` (cypress)
- **it:** @showCustomer
- **describe:** Customer preferred payment methods
- **it:** allows selecting multiple payment methods on customer create
- **it:** /dashboard/users/customers/new
- **it:** @createCustomer
- **it:** shows preferred payment method badges in the see-customer dialog
- **it:** @createCustomerWithMethods
- **it:** shows empty state when the customer has no preferred payment methods
- **it:** @createCustomerWithoutMethods

### `locav-front` / `cypress/e2e/financial/compensation-on-site.cy.ts` (cypress)
- **describe:** Compensation from material on the construction site
- **it:** creates a compensation for rented material that is still on the construction site
- **it:** /dashboard/financial/compensations/new

### `locav-front` / `cypress/e2e/isolated/customer-methods.cy.ts` (cypress)
- **describe:** Customer payment preferences
- **it:** selects all five methods without submitting the customer form

### `locav-front` / `cypress/e2e/isolated/customer-order-history.cy.ts` (cypress)
- **describe:** Previous customer orders during order creation
- **it:** loads only after opening, shows five historical orders and paginates without changing the draft
- **it:** @history
- **it:** resets the page when reopening or changing customer and never shows another customer's orders
- **it:** @emptyHistory
- **it:** allows retrying a failed request without submitting the order
- **it:** does not expose or request history for a non-admin
- **it:** keeps the history and pagination usable on a phone

### `locav-front` / `cypress/e2e/isolated/devolution-create.cy.ts` (cypress)
- **describe:** Create devolution
- **it:** @customers
- **it:** @constructions
- **it:** @materials
- **it:** sums rentals from all orders and creates a full return only once per material
- **it:** @create
- **it:** lets the user edit and submit a partial return
- **it:** does not submit an empty return when all quantities are zero

### `locav-front` / `cypress/e2e/isolated/financial-pendings-compensation.cy.ts` (cypress)
- **describe:** Compensations in payments receivable
- **it:** @summary
- **it:** shows compensation balances, including a work with only compensation debt
- **it:** @detail
- **it:** exports compensation balances in the complete summary PDF
- **it:** prints the same compensation, payments and pending values in the work PDF

### `locav-front` / `cypress/e2e/isolated/financial-reports.cy.ts` (cypress)
- **describe:** Contract due dates
- **it:** @report
- **it:** shows totals for all contracts, preferences and links to the financial history
- **it:** applies drafts only on submission, resets pagination and validates dates
- **it:** exports every page using applied filters and the session token
- **it:** @export
- **describe:** Customer payment profile
- **it:** @profile
- **it:** starts with the full history and updates only the payment period filter
- **it:** saves the method actually used by a specific payment and refetches the profile
- **it:** @method
- **it:** saves an explicit due date against the correct financial process
- **it:** @dueDate
- **describe:** Financial access restrictions
- **it:** does not request or show financial data to a non-admin
- **describe:** Stock replacement review
- **it:** @stock
- **it:** validates review quantities and sends the selected action and stock
- **it:** @review
- **it:** retains material and status filters in the request

### `locav-front` / `cypress/e2e/isolated/monthly-accounting.cy.ts` (cypress)
- **describe:** Monthly accounting report
- **it:** defaults to the current month and displays four process types, their allocations and global totals
- **it:** @accounting
- **it:** paginates without changing totals and returns to the first page on a different month
- **it:** opens the existing detail dialog for each of the four process types only when requested
- **it:** rejects non-admin access without loading financial data
- **it:** allows retrying after a request error
- **it:** @retry

### `locav-front` / `cypress/e2e/isolated/monthly-payments.cy.ts` (cypress)
- **describe:** Monthly receivable and received payments
- **it:** defaults to the full current month and shows both tables with summary totals for all pages
- **it:** @monthly
- **it:** paginates the two tables independently and resets both when the month changes
- **it:** does not expose or request the report for a non-admin
- **it:** shows a recoverable error and works on a phone
- **it:** @retry

### `locav-front` / `cypress/e2e/isolated/pdf.cy.ts` (cypress)
- **describe:** Order PDF
- **it:** @orders
- **it:** @order
- **it:** offers print beside download and records a print request only after native printing
- **it:** keeps the preview available when the popup is blocked

### `locav-front` / `cypress/e2e/order/construction-site-pagination.cy.ts` (cypress)
- **describe:** Order create — construction site pagination
- **it:** loads later construction sites when changing page in the obra select
- **it:** /dashboard/order/new
- **it:** @constructions

### `locav-front` / `cypress/e2e/pdf/print-pdf.cy.ts` (cypress)
- **describe:** PDF print
- **it:** places print beside download and warns when the PDF was printed
- **it:** /dashboard/order

### `locav-front` / `cypress/e2e/reports/customer-monthly-report.cy.ts` (cypress)
- **describe:** Relatório Mensal de Clientes
- **it:** mostra os valores por item com precisão suficiente para conferência

### `locav-front` / `cypress/support/isolated-session.ts` (cypress)
- **it:** @session

### `locav-front` / `src/lib/Spellbinder/tests/get.test.ts` (unit)
- **describe:** Spellbinder get
- **it:** sends the method, selected filters, headers and JSON body to the route
- **it:** rejects a response outside the expected schema
- **it:** preserves validation errors returned by the API
- **it:** calls the authentication handler on HTTP 401

### `locav-front` / `src/lib/Spellbinder/tests/patch.test.ts` (unit)
- **describe:** Spellbinder patch
- **it:** sends the method, selected filters, headers and JSON body to the route
- **it:** rejects a response outside the expected schema
- **it:** preserves validation errors returned by the API
- **it:** calls the authentication handler on HTTP 401
- **it:** preserves multipart fields and attachments

### `locav-front` / `src/lib/Spellbinder/tests/post.test.ts` (unit)
- **describe:** Spellbinder post
- **it:** sends the method, selected filters, headers and JSON body to the route
- **it:** rejects a response outside the expected schema
- **it:** preserves validation errors returned by the API
- **it:** calls the authentication handler on HTTP 401
- **it:** preserves multipart fields and attachments

### `locav-front` / `src/lib/Spellbinder/tests/put.test.ts` (unit)
- **describe:** Spellbinder put
- **it:** sends the method, selected filters, headers and JSON body to the route
- **it:** rejects a response outside the expected schema
- **it:** preserves validation errors returned by the API
- **it:** calls the authentication handler on HTTP 401
- **it:** preserves multipart fields and attachments

### `locav-front` / `src/lib/Spellbinder/tests/url.test.ts` (unit)
- **describe:** Url Params functions test
- **it:** omits optional dates and preserves false and zero filters
- **it:** should create the right url with url params
- **it:** should create the right url when there are no params
- **it:** should create the right url with array params
- **it:** should create the right url with boolean params
- **it:** should create the right url with complex params
- **it:** should parse object params
- **it:** should parse array of object params
- **it:** should parse normal array params
- **it:** should create the right url with url params and base url

### `locav-front` / `tests/customer-order-history.test.ts` (unit)
- **describe:** Customer order history
- **it:** requests the selected customer and page with authentication and validates the response
- **it:** rejects malformed prices rather than presenting an invalid amount
- **it:** refreshes cached history after payments or orders change

### `locav-front` / `tests/customer-payment-methods.test.ts` (unit)
- **describe:** Customer payment methods
- **it:** accepts all five methods together, individually and an empty selection
- **it:** rejects duplicates and invalid values on create and edit
- **it:** accepts legacy responses with no methods without changing form input types

### `locav-front` / `tests/material-selection.test.ts` (unit)
- **describe:** Material ordering
- **it:** uses Portuguese alphabetical and numeric order without changing original field indexes
- **describe:** Devolution quantities
- **it:** groups the same material across orders without changing cached rows or duplicating available stock

### `locav-front` / `tests/payment-form-data.test.ts` (unit)
- **describe:** Receipt form data
- **it:** sends the actual method and preserves each allocation

### `locav-front` / `tests/print-pdf.test.ts` (unit)
- **describe:** PDF printing
- **it:** opens the document and prints only once even when load and fallback both fire
- **it:** prints via fallback when the native viewer emits no load event
- **it:** does not record printing when the popup is blocked, closed or print fails
- **it:** isolates print history by document and ignores reports without a document identifier

### `locav-front` / `tests/report-contracts.test.ts` (unit)
- **describe:** Report response contracts
- **it:** accepts the due report, financial profile and stock replacement responses
- **it:** rejects invalid amounts and unsupported payment methods
- **it:** exports all pages with the same applied filters and preserves the API base path
- **it:** invalidates financial reports, replacements and stock after successful mutations

### `locav-front` / `tests/reports/consistency.test.ts` (unit)
- **describe:** Complete report exports
- **it:** fetches all Laravel pages and retains the complete metadata
- **it:** fetches all flat pages without mutating cached results
- **describe:** Seller commission
- **it:** includes fully paid charges once and excludes cancelled processes

### `locav-front` / `tests/reports/financial-pendings-compensation.test.ts` (unit)
- **describe:** Compensations in financial pending reports
- **it:** preserves the compensation balance without adding it again to the outstanding total
- **it:** keeps negative compensation balances as credit
- **it:** rejects a response that omits the compensation balance

### `locav-front` / `tests/reports/monthly-accounting.test.ts` (unit)
- **describe:** Monthly accounting report
- **it:** requests the selected year, month and page while preserving the accounting allocation
- **it:** rejects invalid allocation periods in an API response
- **it:** refreshes cached accounting totals after financial mutations

### `locav-front` / `tests/reports/monthly-payments.test.ts` (unit)
- **describe:** Monthly payment report
- **it:** sends the selected month and independent page numbers and preserves global totals
- **it:** accepts legacy receipts without an identified customer or payment method
- **it:** invalidates the month report after financial mutations

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# LCV-14 — Adicionar 'indenização' no relatŕoio de 'pagamentos a receber'

_Dumped at 2026-12-22T13:50:22-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `019edabc-32d9-72ef-b83b-6ee90d9a814e`
- code: `LCV-14`
- parent_id: `None`
- funnel: `333` Dev - Locav

## Description

Criação rápida

## Current funnel step

- `1732` QA/CR (catalog: **QA/CR**)

## Tags

_N:N project ↔ funnel tag. Branch `grupo` uses tags whose `project_funnel_id` is this dump's funnel (`333`)._

### This funnel (`333` Dev - Locav)

- **Web** (`id` 2518, `project_funnel_id` 333)

## Docs form (Finalize)

_No docs form on Dev - Locav (Finalize does not require pre-qa-docs.json)._
```

