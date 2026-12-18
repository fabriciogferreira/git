# Gap seed — DL-102

- status: `ready`
- measured_at: 2026-12-18T13:41:39
- tip: `41b1fab536a13e108b890a7ca10bb16d4bd7b8a8`
- api_main: `/home/fabricio/git/locav/LocavApi`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/locav/locav-dl-102/worktree/git/locav/cards/DL-102`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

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

## Tests (change-set)

### `tests/AuthenticableTest.php`
- _(no it/test/describe titles found)_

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

### `tests/Feature/Charge/ChargeDestroyTest.php`
- **test:** fails when charge not found
- **test:** fails when already paid
- **test:** check if order items was deleted
- **test:** charge was deleted
- **test:** response status
- **test:** response message

### `tests/Feature/Charge/ChargeIndexTest.php`
- **test:** sortable columns
- **test:** check response code
- **test:** check response data

### `tests/Feature/Charge/ChargeShowTest.php`
- **test:** fails when charge not found
- **test:** check response code

### `tests/Feature/Charge/ChargeStoreTest.php`
- **test:** check charge column values
- **test:** fails because the order is not late
- **test:** fails because the order is not in progress
- **test:** fails when there are no rented materials to be charged for
- **test:** check if order items was attached
- **test:** response status
- **test:** response message

### `tests/Feature/Charge/ChargeTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Compensation/CompensationDestroyTest.php`
- **test:** fails when compensation is not found
- **test:** fails when already paid
- **test:** puts the materials into maintenance
- **test:** compensation cannot be linked to any order items
- **test:** compensation was deleted
- **test:** response status
- **test:** response message

### `tests/Feature/Compensation/CompensationIndexTest.php`
- **test:** sortable columns
- **test:** check response code
- **test:** check response data

### `tests/Feature/Compensation/CompensationStoreTest.php`
- **test:** should call compensation service store method
- **test:** response status
- **test:** response message

### `tests/Feature/Compensation/CompensationTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Compensation/CompensationUpdateTest.php`
- **test:** fails when compensation is not found
- **test:** fails when already paid
- **test:** fails when material stock is insufficient
- **test:** updates order item when material quantity increases
- **test:** updates stock material status to inactive
- **test:** updates order item when material quantity decreases
- **test:** updates stock material status to rented
- **test:** update compensation value
- **test:** unlink order items with compensation
- **test:** updated compensation description
- **test:** updated compensation value
- **test:** response status
- **test:** response message

### `tests/Feature/ConstructionSite/ConstructionSiteIndexTest.php`
- **test:** sortable columns
- **test:** check response code
- **test:** check response data

### `tests/Feature/ConstructionSite/ConstructionSiteTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Devolution/DevolutionDestroyTest.php`
- **test:** successfully
- **test:** exception because it is on the picking list
- **test:** fails when the authenticated user is not an admin
- **test:** exception model not found

### `tests/Feature/Devolution/DevolutionIndexTest.php`
- **test:** sortable columns
- **test:** response code
- **test:** response data
- **test:** cancelled status includes soft deleted devolutions
- **test:** other statuses exclude soft deleted devolutions
- **test:** migration marks soft deleted devolutions as cancelled

### `tests/Feature/Devolution/DevolutionShowTest.php`
- **test:** exception model not found
- **test:** response status
- **test:** shows soft deleted devolution

### `tests/Feature/Devolution/DevolutionStoreTest.php`
- **test:** check devolution column values
- **test:** insufficient materials
- **test:** attach order item to devolution
- **test:** response code
- **test:** response message

### `tests/Feature/Devolution/DevolutionTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Devolution/DevolutionUpdateTest.php`
- **test:** exception model not found
- **test:** update validation
- **test:** exception because it is on the picking list
- **test:** fails when the authenticated user is not an admin
- **test:** check devolution column values
- **test:** remove order items from devolution when material is removed
- **test:** remove order items from devolution when material is decreased
- **test:** increase order items from devolution when material is increased
- **test:** links order items with devolution
- **test:** response code
- **test:** response message

### `tests/Feature/Kit/KitDestroyTest.php`
- **test:** destroy
- **test:** destroy exception model not found

### `tests/Feature/Kit/KitIndexTest.php`
- **test:** sortable columns
- **test:** index

### `tests/Feature/Kit/KitShowTest.php`
- **test:** show

### `tests/Feature/Kit/KitStoreTest.php`
- **test:** store
- **test:** store validation

### `tests/Feature/Kit/KitTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Kit/KitUpdateTest.php`
- **test:** update
- **test:** update validation

### `tests/Feature/Material/MaterialDestroyTest.php`
- **test:** fails when material not found
- **test:** fails when the material is in use
- **test:** check if kits was detached
- **test:** check if material image was deleted
- **test:** check if the material stock status has been updated to inactive
- **test:** check if material image was soft deleted
- **test:** check if material was deleted
- **test:** check response code
- **test:** check response data

### `tests/Feature/Material/MaterialIndexTest.php`
- **test:** sortable columns
- **test:** fails when unauthenticated
- **test:** check response code
- **test:** check response data

### `tests/Feature/Material/MaterialRestoreTest.php`
- **test:** fails when material not found
- **test:** fails when the material is not deleted
- **test:** check if material was restored
- **test:** check response code
- **test:** check response data

### `tests/Feature/Material/MaterialShowTest.php`
- **test:** fails when material not found
- **test:** check response code
- **test:** check response data

### `tests/Feature/Material/MaterialStoreTest.php`
- **test:** check material column values
- **test:** check if image was stored
- **test:** check response code
- **test:** check response data

### `tests/Feature/Material/MaterialTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Material/MaterialUpdateTest.php`
- **test:** fails when material not found
- **test:** check material column values
- **test:** check if image was stored
- **test:** check if old image was removed
- **test:** check response code
- **test:** check response data

### `tests/Feature/Occurrence/OccurrenceIndexTest.php`
- **test:** sortable columns
- **test:** index
- **test:** index validation

### `tests/Feature/Occurrence/OccurrenceShowTest.php`
- **test:** show
- **test:** show exception model not found

### `tests/Feature/Occurrence/OccurrenceStoreTest.php`
- **test:** store
- **test:** store validation
- **test:** store exception invalid client

### `tests/Feature/Occurrence/OccurrenceTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Occurrence/OccurrenceUpdateStatusTest.php`
- **test:** update status
- **test:** update status validation
- **test:** update status exception model not found

### `tests/Feature/Occurrence/OccurrenceUpdateTest.php`
- **test:** update
- **test:** update validation
- **test:** update exception model not found

### `tests/Feature/Order/CustomerOrderHistoryTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Order/OrderCancelTest.php`
- **test:** fails when order not found
- **test:** fails when the authenticated user is not an admin
- **test:** fails when the request is not pending
- **test:** check if stock materials was updated
- **test:** check if order was updated
- **test:** check response code
- **test:** check response data

### `tests/Feature/Order/OrderConfirmTest.php`
- **test:** fails when order not found
- **test:** check if occurrence was created
- **test:** fails when the order is confirmed
- **test:** fails when the order is not pending
- **test:** fails when the order is not on a picking list
- **test:** confirms order when all material quantities are zero
- **test:** confirms order when all materials are removed
- **test:** returns only the zeroed material and keeps the order in progress
- **test:** fails when delivered materials have zero total value
- **test:** confirms order with free shipping when nothing is delivered
- **test:** collaborator zero delivery requires final confirmation
- **test:** admin zero delivery is final confirmed
- **test:** fails when the amount of material is increased
- **test:** check if stock materials was updated
- **test:** check if stock material was updated when material is decreased
- **test:** check if order items was deleted when material is decreased
- **test:** check if stock materials was updated when material is removed
- **test:** check if order items was when material is removed
- **test:** check if order was updated when is signed
- **test:** check order column values
- **test:** check if order was updated when requires final confirmation
- **test:** check response code
- **test:** check response data

### `tests/Feature/Order/OrderFinalConfirmTest.php`
- **test:** fails when the authenticated user is not an admin
- **test:** fails when order not found
- **test:** check if order was updated
- **test:** check response code
- **test:** check response data

### `tests/Feature/Order/OrderFinishTest.php`
- **test:** fails when order not found
- **test:** fails when order is finalized
- **test:** fails when order is not returned
- **test:** fails when you have pending payments
- **test:** fails when the order has not been signed
- **test:** fails when there are pending compensation payments
- **test:** check if order was updated
- **test:** check response code
- **test:** check response data

### `tests/Feature/Order/OrderIndexTest.php`
- **test:** sortable columns
- **test:** check response code
- **test:** check response data

### `tests/Feature/Order/OrderItemsTest.php`
- **test:** fails when order not found
- **test:** check response code
- **test:** check response data

### `tests/Feature/Order/OrderReviewTest.php`
- **test:** fails when the authenticated user is not an admin
- **test:** fails when order not found
- **test:** check if order was updated
- **test:** check response code
- **test:** check response data

### `tests/Feature/Order/OrderShowItemsByConstructionAllTest.php`
- **test:** fails when order not found
- **test:** check response code
- **test:** check response data

### `tests/Feature/Order/OrderShowItemsByConstructionTest.php`
- **test:** fails when order not found
- **test:** check response code
- **test:** check response data
- **test:** lists materials alphabetically by name

### `tests/Feature/Order/OrderShowOrderUpdatesTest.php`
- **test:** fails when order not found
- **test:** check response code
- **test:** check response data

### `tests/Feature/Order/OrderShowTest.php`
- **test:** fails when order not found
- **test:** check response code
- **test:** lists materials alphabetically by name

### `tests/Feature/Order/OrderShowToDevolutionTest.php`
- **test:** fails when order not found
- **test:** check response code
- **test:** check response data

### `tests/Feature/Order/OrderSignTest.php`
- **test:** fails when the authenticated user is not an admin
- **test:** fails when order not found
- **test:** check if order was updated
- **test:** check response code
- **test:** check response data

### `tests/Feature/Order/OrderStoreTest.php`
- **test:** check order column values
- **test:** fails when the authenticated user is not an admin or seller
- **test:** fails when insufficient materials
- **test:** check if order items was created
- **test:** check if stock material was updated
- **test:** check if order was updated when needs revision
- **test:** check if order was updated when no needs revision
- **test:** check response code
- **test:** check response data

### `tests/Feature/Order/OrderTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Order/OrderUpdateTest.php`
- **test:** fails when order not found
- **test:** fails when the order is on a picking list
- **test:** check order column values
- **test:** fails when the authenticated user is not an admin or seller
- **test:** check if stock materials removed was updated
- **test:** check if order items removed
- **test:** fails when insufficient materials
- **test:** check if order items was created when increased
- **test:** check if stock material was updated when increased
- **test:** updates existing order items prices when material amount is unchanged
- **test:** check if stock material was updated when decreased
- **test:** check if order items was deleted when decreased
- **test:** fails when the authenticated user is not an admin
- **test:** check if order was updated when no needs revision
- **test:** check response code
- **test:** check response data

### `tests/Feature/Payment/CustomerPaymentProfileTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Payment/PaymentIndexTest.php`
- **test:** sortable columns
- **test:** check response code
- **test:** check response data

### `tests/Feature/Payment/PaymentShowTest.php`
- **test:** fails when payment not found
- **test:** check response code

### `tests/Feature/Payment/PaymentSignTest.php`
- **test:** fails when the authenticated user is not an admin
- **test:** fails when payment not found
- **test:** check if payment was updated
- **test:** check response code
- **test:** check response data

### `tests/Feature/Payment/PaymentStoreTest.php`
- **test:** check payment column values
- **test:** fails when charge type not found
- **test:** fails when the charge has already been paid
- **test:** fails when the order payment amount exceeds the customers outstanding balance
- **test:** check if order payment was created
- **test:** check if the order has been returned when the order items are returned and the compensation is finalized
- **test:** check if the order has been in progress when the order items are returned and the compensation is not paid
- **test:** check if the order has been in progress when the order items are not returned and the compensation is finalized
- **test:** check response code
- **test:** check response data

### `tests/Feature/Payment/PaymentTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Permission/PermissionUpdateTest.php`
- **test:** update
- **test:** update validation

### `tests/Feature/PickingList/PickingListDestroyTest.php`
- **test:** fails when picking list not found
- **test:** fails when the picking list has confirmed records
- **test:** checks if the relationships have been detached
- **test:** check if picking list was deleted
- **test:** check response code
- **test:** check response data

### `tests/Feature/PickingList/PickingListIndexTest.php`
- **test:** sortable columns
- **test:** check response code
- **test:** check response data

### `tests/Feature/PickingList/PickingListShowTest.php`
- **test:** fails when picking list not found
- **test:** check response code
- **test:** check response data

### `tests/Feature/PickingList/PickingListStoreTest.php`
- **test:** check picking list column values
- **test:** fails when order already in picking list
- **test:** check if orders was updated
- **test:** fails when devolution already in picking list
- **test:** check if devolutions was updated
- **test:** check response code
- **test:** check response data

### `tests/Feature/PickingList/PickingListTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/PickingList/PickingListUpdateTest.php`
- **test:** fails when picking list not found
- **test:** check if occurrence was created
- **test:** fails when the picking list has confirmed records
- **test:** check if orders have been detached
- **test:** fails when orders are already on picking list
- **test:** check columns values from orders to add
- **test:** check if devolutions have been detached
- **test:** check columns values from devolutions to add
- **test:** fails when devolutions are already on picking list
- **test:** check sequence from items
- **test:** check picking list column values
- **test:** check response code
- **test:** check response data

### `tests/Feature/Reports/ContractDueReportTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Reports/FinancialPendingsCompensationTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Reports/MonthlyAccountingReportTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Reports/MonthlyPaymentsReportTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Reports/MonthlyUsageTest.php`
- **test:** id

### `tests/Feature/Reports/ReportsConsistencyTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Stock/StockReplacementAuthorizationTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Stock/StockReplacementTest.php`
- **it:** INACTIVE
- **it:** INACTIVE
- **it:** AVAILABLE
- **it:** INACTIVE
- **it:** AVAILABLE
- **it:** INACTIVE

### `tests/Feature/User/CustomerPaymentMethodsTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/User/UserDestroyTest.php`
- **test:** fails when try delete itself
- **test:** fails when user not found
- **test:** check if the user has been restored
- **test:** check response data when the user is restored
- **test:** check response code when the user is restored
- **test:** check if user was soft deleted
- **test:** check if user was deleted
- **test:** check response code
- **test:** check response data

### `tests/Feature/User/UserIndexTest.php`
- **test:** check response code
- **test:** check response data

### `tests/Feature/User/UserItselfTest.php`
- **test:** check response code
- **test:** check response data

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

### `tests/Feature/User/UserShowByIdTest.php`
- **test:** fails when user not found
- **test:** check response code
- **test:** check response data

### `tests/Feature/User/UserShowTest.php`
- **test:** fails when user not found
- **test:** check response code
- **test:** check response data

### `tests/Feature/User/UserStoreTest.php`
- **test:** when role is customer then email is not required
- **test:** when role is not customer then email is required
- **test:** when email is null then generate random email
- **test:** when role is not customer then email must be unique
- **test:** when role is customer then email not must be unique
- **test:** should create respective row for role
- **test:** should send creation mail to respective role
- **test:** should throw when send creation mail fails
- **test:** check response data

### `tests/Feature/User/UserUpdateTest.php`
- **test:** when role is customer then email is not required
- **test:** when role is not customer then email is required
- **test:** when email is null then generate random email
- **test:** when role is not customer then email must be unique
- **test:** when role is customer then email not must be unique
- **test:** should update respective row for role
- **test:** check response data

### `tests/Feature/Vehicle/VehicleDestroyTest.php`
- **test:** destroy
- **test:** destroy exception model not found

### `tests/Feature/Vehicle/VehicleIndexTest.php`
- **test:** sortable columns
- **test:** index
- **test:** index validation

### `tests/Feature/Vehicle/VehicleShowTest.php`
- **test:** show

### `tests/Feature/Vehicle/VehicleStoreTest.php`
- **test:** store
- **test:** store validation

### `tests/Feature/Vehicle/VehicleTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/Vehicle/VehicleUpdateTest.php`
- **test:** update
- **test:** update validation
- **test:** update exception model not found

### `tests/Feature/VehicleBrand/VehicleBrandDestroyTest.php`
- **test:** destroy
- **test:** destroy exception model not found

### `tests/Feature/VehicleBrand/VehicleBrandIndexTest.php`
- **test:** sortable columns
- **test:** index
- **test:** index validation

### `tests/Feature/VehicleBrand/VehicleBrandShowTest.php`
- **test:** show
- **test:** show exception model not found

### `tests/Feature/VehicleBrand/VehicleBrandStoreTest.php`
- **test:** store
- **test:** store validation

### `tests/Feature/VehicleBrand/VehicleBrandTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/VehicleBrand/VehicleBrandUpdateTest.php`
- **test:** update
- **test:** update validation
- **test:** update exception model not found

### `tests/Feature/VehicleModel/VehicleModelDestroyTest.php`
- **test:** destroy
- **test:** destroy exception model not found

### `tests/Feature/VehicleModel/VehicleModelIndexTest.php`
- **test:** sortable columns
- **test:** index
- **test:** index validation

### `tests/Feature/VehicleModel/VehicleModelShowTest.php`
- **test:** show
- **test:** show exception model not found

### `tests/Feature/VehicleModel/VehicleModelStoreTest.php`
- **test:** store
- **test:** store validation

### `tests/Feature/VehicleModel/VehicleModelTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/VehicleModel/VehicleModelUpdateTest.php`
- **test:** update
- **test:** update validation
- **test:** update exception model not found

### `tests/Feature/VehicleType/VehicleTypeDestroyTest.php`
- **test:** destroy
- **test:** destroy exception model not found

### `tests/Feature/VehicleType/VehicleTypeIndexTest.php`
- **test:** sortable columns
- **test:** index

### `tests/Feature/VehicleType/VehicleTypeShowTest.php`
- **test:** show
- **test:** show exception model not found

### `tests/Feature/VehicleType/VehicleTypeStoreTest.php`
- **test:** store
- **test:** store validation

### `tests/Feature/VehicleType/VehicleTypeTest.php`
- _(no it/test/describe titles found)_

### `tests/Feature/VehicleType/VehicleTypeUpdateTest.php`
- **test:** update
- **test:** update validation
- **test:** update exception model not found

### `tests/Observe/Compensation/CompensationCreatedPaymentTest.php`
- **test:** when compensation payment values are fully paid should create occurrence
- **test:** when compensation payment values are not fully paid should not create occurrence

### `tests/PageableTest.php`
- _(no it/test/describe titles found)_

### `tests/Regression/ReportsConsistencyTest.php`
- **test:** financial summary detail customer and site use the same four processes
- **test:** reused units do not remain in old or cancelled works
- **test:** order material details queries do not grow with material types
- **test:** unconfirmed return is still rented in reports and order details
- **test:** material usage csv matches rented report with pending returns
- **test:** construction materials use contract prices actual status and order balance
- **test:** daily summary counts each timestamp and matches detail
- **test:** daily materials never load other sites movements or null dates
- **test:** monthly preserves recorded billing including shipping and explicit adjustments
- **test:** monthly caps returned item period and reconciles to charge
- **test:** monthly keeps long charge in posting month and full precision
- **test:** seller period includes new charges on old orders but not old order commission
- **test:** picking list uuid restricts movements
- **test:** construction due until works without a start bound
- **test:** monthly payments exclude other customers and keep unsigned filter
- **test:** daily materials reconcile incomplete history without inventing a return date
- **test:** payment status balances and deleted links use the same cent precision
- **test:** monthly billing matches all four ledger process types in the same month

### `tests/Service/Charge/AutomaticChargeTest.php`
- _(no it/test/describe titles found)_

### `tests/Service/Compensation/CompensationStoreTest.php`
- **test:** throws model not found exception when construction site does not exist
- **test:** fails when order item is insufficient
- **test:** check if the compensation value for the order item has been updated
- **test:** checks the values in the created compensation database
- **test:** check if the compensation id for the order item has been updated
- **test:** checks if the stock materials have been inactive
- **test:** checks if the function returns the created compensation

### `tests/SortableTest.php`
- _(no it/test/describe titles found)_

### `tests/Unit/CoverageGapsTest.php`
- **test:** utility service returns short strings unchanged from getLastThreeCharacters
- **test:** storage service deletes an existing file
- **test:** user permission service resolves role for a user id
- **test:** financial service check debts returns true
- **test:** occurrence user relation uses withTrashed
- **test:** seller orders relation is defined
- **test:** permission user relation is defined
- **test:** address construction site relation is defined
- **test:** compensation payment payment relation is defined
- **test:** devolution payment payment relation is defined
- **test:** order payment payment relation is defined
- **test:** order full resource includes final confirmer when present
- **test:** sub feature relations are defined
- **test:** admin signature relations are defined
- **test:** stock materials relation and helpers
- **test:** stock material relation methods are defined
- **test:** order compensations and order payments relations
- **test:** order filter by delay situation scopes compile
- **test:** charge compensation devolution payment pivots and scopes
- **test:** controller try wraps callback in a transaction
- **test:** status service covers stock rented maintence reserved inactive and log statuses
- **test:** date time service format and validation helpers
- **test:** code service picking list code suffixes for orders and devolutions only
- **test:** material stock materials relation and update without weight change
- **test:** charge payment payment relation is defined
- **test:** construction site helpers and relation methods
- **test:** status service covers order to review and occurrence statuses
- **test:** material updateOrReplace throws when weight changes while in stock
- **test:** charge payment boot finishes charge when pending becomes zero
- **test:** construction site simple resources resolve
- **test:** order simple resource resolves with stock materials
- **test:** compensation full resource resolves
- **test:** stock material log full resource resolves
- **test:** charge monthly job handle returns with no chargeable orders
- **test:** construction site handle address update and delete with cep
- **test:** charge full resource resolves materials from items
- **test:** devolution full resource resolves materials from items
- **test:** payment processChargeRelationship covers devolution charge and compensation
- **test:** payment getType and getTypeProperties empty when unbound
- **test:** system controller health endpoint responds
- **test:** report active customer resource resolves
- **test:** api response trait success omits empty message

### `tests/Unit/DockerComposeServicesTest.php`
- **test:** default compose starts only services the app uses
- **test:** frontend mount defaults to locav front clone directory

### `tests/Unit/ExampleTest.php`
- **test:** that true is true

### `tests/Unit/Models/UserTest.php`
- **test:** roles are recognized for each account type
- **test:** account relations resolve for a saved user
- **test:** find by email returns the user when the email exists
- **test:** find by email rejects an unknown email
- **test:** creating an admin enables a permission for each sub feature
- **test:** creating a customer leaves permissions disabled for each sub feature
- **test:** password is stored hashed

### `tests/Unit/Services/SystemServiceTest.php`
- **test:** health reports database and email microservice
- **test:** health marks database unavailable when the connection cannot be opened
- **test:** email microservice check returns the mail service status
- **test:** email microservice check returns false when the mail service fails
- **test:** health endpoint returns the service status without cache

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# DL-102 — Relatório contabil mensal

_Dumped at 2026-12-18T11:21:58-03:00_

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

