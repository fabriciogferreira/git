# Gap seed — DOP-1306

- status: `ready`
- measured_at: 2026-12-09T13:53:29
- tip: `4a56d425b637f2bb0d2d72030f501da0989f6367`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1306/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1306/worktree/git/olie/cards/DOP-1306`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Enums/Billing/InvoiceCancellationReasonEnum.php`
- `app/Exceptions/Services/Billing/PaymentFailedException.php`
- `app/Exceptions/Services/ProjectFunnel/ArchiveProjectFunnelException.php`
- `app/Exceptions/Services/ProjectFunnel/FunnelConfigItemInUseException.php`
- `app/Exceptions/Services/UsageLimit/UsageLimitPurchaseException.php`
- `app/Http/Controllers/AppTransferController.php`
- `app/Http/Controllers/AuthController.php`
- `app/Http/Controllers/Billing/InvoiceController.php`
- `app/Http/Controllers/Erp/Billing/ErpCouponController.php`
- `app/Http/Controllers/FunnelController.php`
- `app/Http/Controllers/FunnelsControllers/FunnelStatusController.php`
- `app/Http/Controllers/FunnelsControllers/FunnelStepBlockingController.php`
- `app/Http/Controllers/FunnelsControllers/FunnelTagController.php`
- `app/Http/Controllers/ProjectFunnelAccessController.php`
- `app/Http/Controllers/ProjectFunnelAttachmentController.php`
- `app/Http/Controllers/ProjectFunnelController.php`
- `app/Http/Controllers/ProjectFunnelStepAssistantController.php`
- `app/Http/Controllers/ProjectFunnelTemplateProjectsController.php`
- `app/Http/Requests/Billing/ProductRequest.php`
- `app/Http/Requests/Erp/Billing/StoreCouponRequest.php`
- `app/Http/Requests/Erp/Billing/UpdateCouponRequest.php`
- `app/Http/Requests/ProjectFunnel/ReplaceProjectFunnelAccessRequest.php`
- `app/Http/Requests/ProjectFunnel/ReplaceProjectFunnelTemplateProjectsRequest.php`
- `app/Http/Requests/ProjectFunnel/StoreFunnelStatusRequest.php`
- `app/Http/Requests/ProjectFunnel/StoreFunnelStepBlockingRequest.php`
- `app/Http/Requests/ProjectFunnel/StoreFunnelTagRequest.php`
- `app/Http/Requests/ProjectFunnel/StoreProjectFunnelAttachmentRequest.php`
- `app/Http/Requests/ProjectFunnel/StoreProjectFunnelStepAssistantRequest.php`
- `app/Http/Requests/ProjectFunnel/UpdateFunnelStatusRequest.php`
- `app/Http/Requests/ProjectFunnel/UpdateFunnelTagRequest.php`
- `app/Http/Requests/ProjectFunnel/UpdateProjectFunnelAttachmentRequest.php`
- `app/Http/Requests/ProjectFunnel/UpdateProjectFunnelStepAssistantRequest.php`
- `app/Http/Requests/ProjectFunnelRequest.php`
- `app/Http/Requests/StoreProjectFunnelRequest.php`
- `app/Http/Requests/Studio/AppAccessRequest.php`
- `app/Http/Requests/Studio/AuthorizesStudioAppCalls.php`
- `app/Http/Requests/Studio/SyncAppAccessRequest.php`
- `app/Http/Requests/Studio/TransferAppRequest.php`
- `app/Http/Resources/Billing/CouponResource.php`
- `app/Http/Resources/Billing/CouponValidationResource.php`
- `app/Http/Resources/FormResource.php`
- `app/Http/Resources/FunnelStepResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelAccessEntryResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelAccessResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelAttachmentResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelStatusResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelStepBlockingResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelTagResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelTemplateProjectResource.php`
- `app/Http/Resources/ProjectFunnel/FunnelViewConfigResource.php`
- `app/Http/Resources/ProjectFunnel/StepAssistantResource.php`
- `app/Http/Resources/ProjectFunnel/StepAttachmentResource.php`
- `app/Http/Resources/ProjectFunnel/StepChecklistResource.php`
- `app/Http/Resources/ProjectFunnel/StepRestrictionResource.php`
- `app/Http/Resources/ProjectFunnel/TemplateProjectResource.php`
- `app/Http/Resources/ProjectFunnelResource.php`
- `app/Http/Resources/UsageLimit/UsageLimitProductResource.php`
- `app/Jobs/FireProjectStepMovedAutomation.php`
- `app/Jobs/ProjectIdleInStepProjectJob.php`
- `app/Listeners/ProjectFunnel/Steps/StepMovedListener.php`
- `app/Mcp/Servers/ManagementServer.php`
- `app/Mcp/Tools/ArchiveProjectFunnelTool.php`
- `app/Mcp/Tools/Concerns/HasStepAssistantWriteSchema.php`
- `app/Mcp/Tools/CreateFunnelAttachmentTool.php`
- `app/Mcp/Tools/CreateFunnelStatusTool.php`
- `app/Mcp/Tools/CreateFunnelStepBlockingTool.php`
- `app/Mcp/Tools/CreateFunnelTagTool.php`
- `app/Mcp/Tools/CreateProjectFunnelTool.php`
- `app/Mcp/Tools/CreateStepAssistantTool.php`
- `app/Mcp/Tools/DeleteFunnelAttachmentTool.php`
- `app/Mcp/Tools/DeleteFunnelStatusTool.php`
- `app/Mcp/Tools/DeleteFunnelStepBlockingTool.php`
- `app/Mcp/Tools/DeleteFunnelTagTool.php`
- `app/Mcp/Tools/DeleteStepAssistantTool.php`
- `app/Mcp/Tools/EditFunnelAttachmentTool.php`
- `app/Mcp/Tools/EditFunnelStatusTool.php`
- `app/Mcp/Tools/EditFunnelTagTool.php`
- `app/Mcp/Tools/EditProjectFunnelTool.php`
- `app/Mcp/Tools/EditStepAssistantTool.php`
- `app/Mcp/Tools/GetFunnelStatusTool.php`
- `app/Mcp/Tools/GetFunnelTagTool.php`
- `app/Mcp/Tools/GetProjectFunnelAccessTool.php`
- `app/Mcp/Tools/GetProjectFunnelTemplateProjectsTool.php`
- `app/Mcp/Tools/GetStepAssistantTool.php`
- `app/Mcp/Tools/IndexFunnelAttachmentsTool.php`
- `app/Mcp/Tools/IndexFunnelStatusesTool.php`
- `app/Mcp/Tools/IndexFunnelStepBlockingsTool.php`
- `app/Mcp/Tools/IndexFunnelTagsTool.php`
- `app/Mcp/Tools/IndexStepAssistantsTool.php`
- `app/Mcp/Tools/ReorderProjectFunnelsTool.php`
- `app/Mcp/Tools/ReplaceProjectFunnelAccessTool.php`
- `app/Mcp/Tools/ReplaceProjectFunnelTemplateProjectsTool.php`
- `app/Mcp/Tools/RestoreFunnelStatusTool.php`
- `app/Mcp/Tools/RestoreFunnelTagTool.php`
- `app/Mcp/Tools/RestoreProjectFunnelTool.php`
- `app/Models/Billing/Coupon.php`
- `app/Models/Billing/CouponProductOverride.php`
- `app/Models/Billing/PaymentIntent.php`
- `app/Models/Billing/Product.php`
- `app/Models/Billing/Subscription.php`
- `app/Models/ProjectFunnel.php`
- `app/Models/UsageLimitChangeLog.php`
- `app/Observers/InvoiceObserver.php`
- `app/Observers/ProjectFunnelUsageObserver.php`
- `app/Observers/SubscriptionObserver.php`
- `app/Policies/AutomationPolicy.php`
- `app/Services/AI/Providers/ToolProvider.php`
- `app/Services/Automation/Instance/AutomationRunInstance.php`
- `app/Services/Automation/Repair/RepairInterruptedAutomationState.php`
- `app/Services/Billing/CheckoutSubscription.php`
- `app/Services/Billing/Coupon/ReleaseCouponRedemption.php`
- `app/Services/Billing/Coupon/ResolveCouponDiscount.php`
- `app/Services/Billing/Coupon/ValidateCoupon.php`
- `app/Services/Billing/InvoiceService.php`
- `app/Services/Billing/PaymentService.php`
- `app/Services/Billing/PreviewSubscription.php`
- `app/Services/Billing/PriceService.php`
- `app/Services/Billing/SubscriptionService.php`
- `app/Services/Billing/Trial/GetWelcomeBonus.php`
- `app/Services/Frame/BackfillManagedWhatsAppUsage.php`
- `app/Services/Frame/UsageService.php`
- `app/Services/Integration/DeleteIntegration.php`
- `app/Services/Integration/Evolution/ConnectManagedWhatsApp.php`
- `app/Services/Permissions/StudioPermissions.php`
- `app/Services/ProjectFunnel/ArchiveProjectFunnel.php`
- `app/Services/ProjectFunnel/FunnelAttachment/DeleteFunnelAttachment.php`
- `app/Services/ProjectFunnel/FunnelAttachment/IndexFunnelAttachments.php`
- `app/Services/ProjectFunnel/FunnelAttachment/StoreFunnelAttachment.php`
- `app/Services/ProjectFunnel/FunnelAttachment/UpdateFunnelAttachment.php`
- `app/Services/ProjectFunnel/FunnelStatus/DeleteFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStatus/GetFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStatus/IndexFunnelStatuses.php`
- `app/Services/ProjectFunnel/FunnelStatus/RestoreFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStatus/StoreFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStatus/UpdateFunnelStatus.php`
- `app/Services/ProjectFunnel/FunnelStepBlocking/DeleteFunnelStepBlocking.php`
- `app/Services/ProjectFunnel/FunnelStepBlocking/IndexFunnelStepBlockings.php`
- `app/Services/ProjectFunnel/FunnelStepBlocking/StoreFunnelStepBlocking.php`
- `app/Services/ProjectFunnel/FunnelTag/DeleteFunnelTag.php`
- `app/Services/ProjectFunnel/FunnelTag/GetFunnelTag.php`
- `app/Services/ProjectFunnel/FunnelTag/IndexFunnelTags.php`
- `app/Services/ProjectFunnel/FunnelTag/RestoreFunnelTag.php`
- `app/Services/ProjectFunnel/FunnelTag/StoreFunnelTag.php`
- `app/Services/ProjectFunnel/FunnelTag/UpdateFunnelTag.php`
- `app/Services/ProjectFunnel/GenerateFunnelAcronym.php`
- `app/Services/ProjectFunnel/GetFunnelStatusUsages.php`
- `app/Services/ProjectFunnel/GetFunnelTagUsages.php`
- `app/Services/ProjectFunnel/GetProjectFunnel.php`
- `app/Services/ProjectFunnel/GetProjectFunnelAccess.php`
- `app/Services/ProjectFunnel/GetProjectFunnelConfiguration.php`
- `app/Services/ProjectFunnel/GetProjectFunnelTemplateProjects.php`
- `app/Services/ProjectFunnel/ReorderProjectFunnels.php`
- `app/Services/ProjectFunnel/ReplaceProjectFunnelAccess.php`
- `app/Services/ProjectFunnel/ReplaceProjectFunnelTemplateProjects.php`
- `app/Services/ProjectFunnel/RestoreProjectFunnel.php`
- `app/Services/ProjectFunnel/StepAssistant/Concerns/ResolvesFunnelStepOwnership.php`
- `app/Services/ProjectFunnel/StepAssistant/DeleteStepAssistant.php`
- `app/Services/ProjectFunnel/StepAssistant/GetStepAssistant.php`
- `app/Services/ProjectFunnel/StepAssistant/IndexStepAssistants.php`
- `app/Services/ProjectFunnel/StepAssistant/StoreStepAssistant.php`
- `app/Services/ProjectFunnel/StepAssistant/UpdateStepAssistant.php`
- `app/Services/ProjectFunnel/StoreProjectFunnel.php`
- `app/Services/ProjectFunnel/UpdateProjectFunnel.php`
- `app/Services/Studio/ValidateAppTransferTarget.php`
- `app/Services/System/AvailableModelParams.php`
- `app/Services/UsageLimit/BillRecurringPurchaseOnNextCycle.php`
- `app/Services/UsageLimit/GetRecurringUsageLimitCharges.php`
- `app/Services/UsageLimit/PreviewUsageLimitPurchase.php`
- `app/Services/UsageLimit/PurchaseUsageLimitBumps.php`
- `app/Services/UsageLimit/RevertUsageLimitChange.php`
- `app/Validators/ProjectFunnelProjectTermValidator.php`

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
- **it:** forbids users without automations.index
- **it:** only counts the cards the user is allowed to see
- **describe:** simulated conditions match the real condition handlers
- **it:** gives the same answer as the handler for every card
- **describe:** durable running logs and cross-hop cycle guard
- **it:** persists a RUNNING automation log when the instance registers
- **it:** skips persisting RUNNING when the cycle guard refuses registration
- **it:** honors blocked automation ids for isAutomationRunning and count
- **it:** resets cascade depth and casts blocked automation ids for the cycle guard
- **it:** includes cascade_event_id on ProjectStepMovedTrigger payloads only when present

### `tests/Feature/Billing/CouponFullDiscountCheckoutTest.php`
- **it:** activates the subscription when a single-cycle coupon zeroes the first invoice
- **it:** refuses a zero invoice that is not fully explained by a single-cycle coupon
- **it:** does not activate the subscription when the coupon expires before payment
- **it:** does not activate the subscription when the coupon is deactivated before payment
- **it:** does not activate the subscription when the coupon is moved to another frame before payment
- **it:** rejects a permanent coupon that zeroes the first charge
- **it:** rejects a full discount that is not limited to the first cycle
- **it:** keeps a later cycle at full price when the coupon would zero it
- **it:** refuses to settle a pending invoice whose full discount is not limited to the first cycle
- **it:** rejects the same full discount on checkout preview
- **it:** does not consume the coupon when the gateway refuses a partial discount
- **it:** keeps the coupon free until the customer pays, including after a second checkout
- **it:** refuses to settle when another frame takes the last use after checkout
- **it:** does not settle another frame invoice and does not pay across frames
- **it:** releases the coupon when a pending activation invoice expires
- **it:** does not apply the single-cycle coupon on the next charge
- **it:** does not redeem or charge when checkout already canceled the invoice the pay request still holds
- **it:** hides a gateway sentence already stored on the payment intent
- **it:** pays the same pending invoice after the redemption was released
- **it:** keeps the redemption when a second pay fails after the invoice was already paid
- **it:** keeps the redemption when release still holds the invoice from before it was paid

### `tests/Feature/Billing/CouponOnRecurringBumpTest.php`
- **test:** discounts a recurring purchase with the attached coupon without a redemption
- **test:** gives no discount from an attached fixed coupon
- **test:** gives no discount when the attached coupon does not cover upgrades
- **test:** refuses a typed code while a coupon is attached
- **test:** accepts the attached coupon typed as the code without stacking it
- **test:** discounts only the recurring lines of a mixed purchase
- **test:** refuses a typed code that would zero a recurring purchase
- **test:** charges full price when the attached coupon would zero the purchase

### `tests/Feature/Billing/CouponRecurringItemsRenewalTest.php`
- **test:** renewal applies a product override on the recurring line
- **test:** renewal percentage ignores recurring items unless the coupon opts in
- **test:** yearly renewal discounts the whole yearly base
- **test:** expired coupon gives no discount on recurring items
- **test:** subscription coupon discount amount includes opted-in recurring items
- **test:** scheduled downgrade still lowers the renewal discount
- **test:** checkout discounts opted-in recurring items
- **test:** legacy flat price subscription shows no coupon discount

### `tests/Feature/Billing/CouponValidationTest.php`
- **it:** returns discount info for a valid percentage coupon
- **it:** returns role_type_overrides for override coupon
- **it:** returns 404 for inactive coupon
- **it:** returns 422 for wrong billing_type
- **it:** is case-insensitive for coupon code
- **it:** returns 422 for expired coupon
- **it:** returns 422 when max_redemptions is reached
- **it:** returns 422 when coupon is restricted to another frame
- **it:** returns role_type_overrides with correct content
- **it:** exposes product overrides of a role_type_override coupon

### `tests/Feature/Billing/InvoiceServiceRegenerateNextCycleTest.php`
- **it:** throws NextCycleInvoiceLockedException when there is a PROCESSING next-cycle invoice
- **it:** throws NextCycleInvoiceLockedException when there is a WAITING_PAYMENT next-cycle invoice
- **it:** cancels PENDING next-cycle invoice and generates a new one when sub is inside the advance window
- **it:** is a no-op (returns null) when the subscription is outside the advance window
- **it:** cancels PENDING without recreating when the subscription is outside the advance window
- **it:** leaves PAID next-cycle invoice untouched while still canceling the PENDING sibling
- **it:** only targets the owning subscription invoices
- **it:** does not cancel UPGRADE type invoices, only SUBSCRIPTION
- **it:** skips regeneration when subscription is not active (returns null without throwing)
- **it:** stamps metadata.canceled_reason and canceled_context on the cancelled invoice
- **it:** releases the coupon redemption of the cycle invoice it cancels so the regenerated one keeps the discount
- **it:** never cancels an invoice that turned PAID after it was selected, nor releases its redemption

### `tests/Feature/Billing/PayInvoiceMissingBillingDataTest.php`
- **it:** answers missing_frame_billing_data without calling the gateway when the frame has no billing data
- **it:** keeps the invoice payable after the billing data is filled in
- **it:** keeps the generic payment_failed slug for gateway failures when billing data exists
- **it:** does not let a frame pay an invoice of another frame

### `tests/Feature/Billing/PreviewSubscriptionRecurringItemsTest.php`
- **test:** adds recurring items to the next cycle of an upgrade preview
- **test:** scales recurring items with the requested yearly interval
- **test:** charges recurring items now on a re-checkout preview
- **test:** discounts recurring items in the preview when the attached coupon opts in
- **test:** discounts recurring items on the whole yearly cycle with the attached coupon
- **test:** discounts recurring items charged now on a re-checkout with a typed coupon

### `tests/Feature/Billing/PriceServiceCycleLinesTest.php`
- **test:** cycle lines carry seats and recurring products
- **test:** monthly subscription amount includes recurring items
- **test:** yearly subscription scales recurring items
- **test:** interval_count multiplies recurring items
- **test:** legacy flat price ignores recurring items
- **test:** projected amount applies scheduled downgrades and keeps recurring items
- **test:** next cycle invoice is priced and itemized with recurring items
- **test:** billing process twice emits one next-cycle invoice
- **test:** re-checkout keeps the recurring items
- **test:** yearly next cycle invoice itemizes seats and recurring items on the cycle scale
- **test:** legacy next cycle invoice keeps seat-only monthly items

### `tests/Feature/Billing/ProductRequestTest.php`
- **test:** quantity_step below 1 fails validation
- **test:** quantity_step of 1 passes validation
- **test:** quantity_step null passes validation
- **test:** quantity_step negative fails validation
- **test:** null limiter_object_type passes validation
- **test:** known limiter_object_type passes validation
- **test:** unknown limiter_object_type fails validation
- **test:** duplicate limiter_object_type on store fails validation
- **test:** null limiter_object_type allows multiple products with null
- **test:** update ignores current product id in uniqueness check
- **test:** is_recurring accepts a boolean
- **test:** is_recurring rejects a non boolean
- **test:** ERP store persists is_recurring and defaults it to false
- **test:** ERP update refuses to flip is_recurring of a product already purchased
- **test:** ERP update keeps is_recurring of a purchased product when unchanged or omitted
- **test:** ERP update flips is_recurring of a product never purchased

### `tests/Feature/Erp/Billing/ErpCouponCrudTest.php`
- **it:** lists coupons via ERP
- **it:** creates a percentage coupon via ERP
- **it:** creates a role_type_override coupon with overrides
- **it:** rejects role_type_override for non-subscription applicable_to
- **it:** rejects discount_value missing for percentage type
- **it:** shows coupon detail with overrides
- **it:** deactivates coupon on destroy without physical deletion
- **it:** blocks updating code when redemptions exist
- **it:** rejects percentage coupon with discount_value greater than 100
- **it:** rejects a permanent 100 percent subscription coupon via ERP
- **it:** creates a 100 percent subscription coupon limited to the first cycle
- **it:** rejects updating a coupon into a permanent full percentage discount
- **it:** lists redemptions for a coupon
- **it:** creates a coupon that applies to upgrades and returns the flag
- **it:** creates coupons not applying to upgrades by default
- **it:** toggles applies_to_upgrades on update
- **it:** rejects a non-boolean applies_to_upgrades
- **it:** rejects a non-boolean applies_to_upgrades on create
- **it:** creates a role_type_override coupon with product overrides
- **it:** rejects a product override for a non recurring product
- **it:** rejects product overrides on a percentage coupon
- **it:** rejects a role_type_override coupon without any override
- **it:** still creates a role_type_override coupon with only role overrides
- **it:** stores and returns applies_to_recurring_items
- **it:** toggles applies_to_recurring_items on update

### `tests/Feature/Frame/BackfillManagedWhatsAppUsageTest.php`
- **it:** raises the limit of frames above the paid franchise with an ERP override
- **it:** only counts frames within the franchise
- **it:** keeps a higher existing override
- **it:** is idempotent
- **it:** ignores soft-deleted and other integration types
- **it:** frames over the franchise keep their numbers and cannot add one more

### `tests/Feature/Frame/FrameConfigurationObserverTest.php`
- **describe:** Frame Configuration Observer Test
- **describe:** created event
- **it:** Should call RemoveFunnelAccessFromInactiveUsers when REMOVE_INACTIVE_USERS_FROM_FUNNELS is created with true
- **it:** Shouldn't call RemoveFunnelAccessFromInactiveUsers when REMOVE_INACTIVE_USERS_FROM_FUNNELS is created with false
- **it:** Shouldn't call RemoveFunnelAccessFromInactiveUsers when other configuration is created
- **describe:** updated event
- **it:** Should call RemoveFunnelAccessFromInactiveUsers when value changes from false to true
- **it:** Shouldn't call RemoveFunnelAccessFromInactiveUsers when value changes from true to false
- **it:** Shouldn't call RemoveFunnelAccessFromInactiveUsers when value doesn't change
- **it:** Shouldn't call RemoveFunnelAccessFromInactiveUsers when other configuration is updated
- **describe:** content_added_debounce_seconds
- **it:** forgets the debounce cache and logs the change when the value is set
- **it:** logs the previous stored value when the debounce seconds change again
- **it:** does not forget the debounce cache when an unrelated configuration is saved
- **describe:** activity log for other keys
- **it:** logs when assignee_message is created
- **it:** logs the previous value when assignee_message changes again
- **it:** does not log when the stored value is unchanged

### `tests/Feature/Frame/UsageServiceManagedWhatsAppTest.php`
- **test:** trial subscription gets the trial franchise
- **test:** active, pending and canceled subscriptions get the paid franchise
- **test:** a frame without a billing subscription gets the paid franchise
- **test:** an override above the franchise wins
- **test:** an override below the franchise never lowers it
- **test:** an ERP override below the franchise never lowers the cached limit
- **test:** a subscription status change refreshes the cached franchise
- **test:** sync counts only live managed integrations of the frame
- **test:** setUsageCount persists the count
- **test:** welcome bonus names the managed whatsapp bump

### `tests/Feature/FunnelStatus/FunnelStatusCrudTest.php`
- **it:** keeps mutation scoped production classes imported
- **it:** creates lists shows updates soft-deletes and restores a funnel status
- **it:** rejects a name and color that match a soft-deleted status and points to restoring it
- **it:** rejects an update that collides with a soft-deleted status
- **it:** returns 404 and leaves the status untouched when a write targets another funnel or frame
- **it:** rejects invalid color and duplicate name+color
- **it:** updates color and rejects colliding name+color on update
- **it:** blocks delete when a project assignment still uses the status
- **it:** keeps a deleted status step blocking without holding up a step move
- **it:** returns 404 for a status from another funnel
- **it:** returns 404 for a funnel of another frame
- **it:** denies create without project_funnels.edit permission
- **it:** denies update delete and restore without project_funnels.edit while view remains
- **it:** blocks delete when an automation component references the status
- **it:** blocks delete while a step restriction targets the status
- **it:** includes funnel_step_blockings on status show and index resources
- **it:** rejects store and update payloads that break form request rules
- **it:** defaults is_conclusive to false when omitted on store
- **it:** rejects invalid service input for every funnel status rule
- **it:** rejects a missing required service input for every funnel status rule
- **it:** names the uuid rule when frame_id is not a uuid
- **it:** denies index and show without view permission and mutate without edit
- **it:** validates funnel status services when invoked directly
- **it:** namespaces funnel status routes away from a bare statuses.* name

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

### `tests/Feature/FunnelStepBlocking/FunnelStepBlockingCrudTest.php`
- **it:** keeps mutation scoped production classes imported
- **it:** treats a null automation_bypass as false over HTTP
- **it:** keeps an existing automation_bypass when a later save omits it or sends null over HTTP
- **it:** rejects invalid service input for every step blocking rule
- **it:** rejects a missing required service input for every step blocking rule
- **it:** accepts an explicit null on the other of tag or status
- **it:** keeps separate step blockings for different tags and statuses on the same step
- **it:** reports a non-integer funnel step id as an integer error
- **it:** names the funnel step when it belongs to another funnel
- **it:** returns the deleted step blocking in the destroy response for a tag and a status
- **it:** names the uuid rule when frame_id is not a uuid
- **it:** lists only the step blockings of the requested tag or status
- **it:** does not create or delete step blockings through a funnel of another frame or another funnel
- **it:** creates lists and deletes step blockings for a funnel tag
- **it:** creates lists and deletes step blockings for a funnel status
- **it:** rejects a funnel step from another funnel
- **it:** returns 404 when the parent tag belongs to another funnel
- **it:** returns 404 when the parent status belongs to another funnel
- **it:** returns 404 for step-blockings on a funnel of another frame
- **it:** returns 404 when deleting a blocking that belongs to another parent
- **it:** denies store without project_funnels.edit permission
- **it:** denies destroy without project_funnels.edit while view remains
- **it:** rejects store payloads that break form request rules
- **it:** denies index without view and destroy without edit
- **it:** validates step blocking services when invoked directly

### `tests/Feature/FunnelTag/FunnelTagCrudTest.php`
- **it:** keeps mutation scoped production classes imported
- **it:** creates lists shows updates soft-deletes and restores a funnel tag
- **it:** keeps a deleted tag step blocking without holding up a step move
- **it:** rejects a name and color that match a soft-deleted tag and points to restoring it
- **it:** rejects an update that collides with a soft-deleted tag
- **it:** returns 404 and leaves the tag untouched when a write targets another funnel or frame
- **it:** rejects invalid color and duplicate name+color
- **it:** updates color and rejects colliding name+color on update
- **it:** blocks delete when the tag is attached to a project
- **it:** returns 404 for a tag from another funnel
- **it:** returns 404 for a funnel of another frame
- **it:** denies create without project_funnels.edit permission
- **it:** denies update delete and restore without project_funnels.edit while view remains
- **it:** blocks delete when an automation component references the tag
- **it:** still soft-deletes when only a step restriction is cleared first
- **it:** includes funnel_step_blockings on tag show and index resources
- **it:** rejects store and update payloads that break form request rules
- **it:** rejects invalid service input for every funnel tag rule
- **it:** rejects a missing required service input for every funnel tag rule
- **it:** names the uuid rule when frame_id is not a uuid
- **it:** denies index and show without view permission and mutate without edit
- **it:** validates funnel tag services when invoked directly
- **it:** does not steal the global tags.index route name from TagController

### `tests/Feature/Goals/GoalsTest.php`
- **describe:** goals
- **it:** can list all goals
- **it:** can create a new goal
- **it:** can create a composite goal with children
- **it:** cannot link the same goal as child twice
- **it:** does not allow children for non composite goals
- **it:** validates required fields when creating a goal
- **it:** validates comparison_mode enum values when creating a goal
- **it:** can show a specific goal
- **it:** returns 404 when showing a goal that does not exist
- **it:** can update a goal
- **it:** can update comparison_mode of a goal
- **it:** returns the updated goal on update
- **it:** removes children when changing composite goal to manual
- **it:** recalculates composite progress when a child progress changes
- **it:** cannot relate a composite goal to itself
- **it:** validates required fields when updating a goal
- **it:** does not update progress when goal is completed and type is manual
- **it:** can delete a goal
- **it:** removes composite relationships when deleting a goal
- **it:** prevents unauthorized users from accessing goal index
- **it:** prevents unauthorized users from creating a goal
- **it:** can retrieve goal results
- **it:** can delete a goal result
- **it:** updates goal progress when projects are created by user
- **it:** can retrieve goal results with progress change percentage
- **it:** can retrieve goals with progress change percentage
- **describe:** composite goals recursion prevention
- **it:** prevents infinite recursion in direct cycle (A -> B -> A)
- **it:** prevents infinite recursion in indirect cycle (A -> B -> C -> A)
- **it:** prevents infinite recursion in cycle with intermediate node (A -> B -> C -> B)
- **it:** prevents infinite recursion with multiple cycles (A -> B -> A and A -> C -> A)
- **it:** prevents infinite recursion in deep cycle (A -> B -> C -> D -> B)
- **it:** prevents infinite recursion when updating a goal that is both parent and child
- **it:** handles complex nested hierarchy with potential cycles
- **describe:** isPastCalculable attribute
- **it:** returns false for manual goals
- **it:** returns false for composite goals
- **it:** returns true for projects_created goals
- **it:** returns true for projects_created_by_user goals
- **it:** returns true for funnel_steps_links goals
- **it:** returns true for funnel_steps_links_by_user goals

### `tests/Feature/Integration/Evolution/ConnectManagedWhatsAppTest.php`
- **it:** creates a managed integration on the allocated server and returns the qr
- **it:** stores the generated credentials and the server base_url, never client input
- **it:** names the instance after the subdomain so it is traceable in the Evolution panel
- **it:** registers our inbound webhook on the created instance
- **it:** leaves no orphan integration when the host fails mid-provisioning
- **it:** does not consume a slot when provisioning failed
- **it:** logs the instance creation and the qr issue
- **it:** refuses a new number above the limit without touching connected ones
- **it:** counts the new number after a successful connection
- **it:** does not count a number whose provisioning failed

### `tests/Feature/Integration/Evolution/DeprovisionManagedInstanceTest.php`
- **it:** logs the session out without touching the record
- **it:** destroys the instance on the host and frees the slot
- **it:** removes the instance on the host when the integration is deleted
- **it:** does not call any host when deleting a self-hosted integration
- **it:** writes no lifecycle log at all when deleting a non-managed integration
- **it:** records the stranded instance when the host cannot be reached
- **it:** still deletes the record when the host cannot be reached
- **it:** gives the slot back when the host says the instance is already gone
- **it:** counts a destruction as done when the instance was not on the host
- **it:** counts a session as ended when the instance was not on the host
- **it:** logs the disconnect and the destruction
- **it:** reports a successful logout as a disconnection
- **it:** records the disconnection when the host refuses the logout of a session it already closed
- **it:** keeps the state and records the failure when the host refuses the logout of a session still open
- **it:** keeps the state and records the failure when the host cannot say where the session stands
- **it:** does not ask the host for the state when the instance is missing
- **it:** releases a slot when a managed integration is deleted
- **it:** keeps the managed count when another integration type is deleted

### `tests/Feature/Integration/Evolution/ManagedWhatsAppEndpointTest.php`
- **it:** connects and returns the qr code
- **it:** never exposes the host or its admin key to the client
- **it:** never exposes the host on the integration routes that read one back
- **it:** keeps showing base_url on a self-hosted integration, which is the tenant own setting
- **it:** answers 503 when there is no capacity
- **it:** refetches an expired qr code
- **it:** reports the connection status
- **it:** disconnects without deleting the integration
- **it:** answers 404 for an integration of another frame
- **it:** refuses every managed-only route on a self-hosted integration
- **it:** requires the create permission to connect
- **it:** requires the edit permission to manage an existing connection
- **it:** blocks application tokens from connecting
- **it:** records the moment the session becomes paired, and only that moment
- **it:** records nothing while the session has not been paired yet
- **it:** brakes the connect route so one frame cannot drain the fleet
- **it:** brakes by frame, not by user, so extra tokens buy no extra slots
- **it:** leaves the other integration routes unbraked by the connect limiter
- **it:** reports the connection state on the connect response, not null
- **it:** puts a reclaimed connection back on a host and returns a new qr
- **it:** never exposes the host through the reconnect route either
- **it:** resumes a connection that still has its host without allocating another slot
- **it:** tells a reclaimed connection apart from a self-hosted one when asked for a qr
- **it:** reports a reclaimed connection as closed instead of failing the poll
- **it:** accepts a disconnect on a reclaimed connection as the no-op it is
- **it:** refuses to reconnect a self-hosted integration
- **it:** answers 404 when reconnecting an integration of another frame
- **it:** requires the edit permission to reconnect
- **it:** blocks application tokens from reconnecting
- **it:** brakes reconnect on the same budget as connect, so reclaiming is no cheaper way to hammer the fleet
- **it:** brakes the reconnect route with the connect limiter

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
- **it:** queues no causer when no user is authenticated and no automation is in progress
- **it:** keeps the parent automation causer when Auth is a persisted user flagged as the system account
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

### `tests/Feature/Mcp/Tools/ArchiveProjectFunnelHttpParityTest.php`
- **describe:** archive MCP ↔ HTTP parity
- **it:** mirrors the archive happy path on both the MCP tool and the REST route
- **it:** mirrors the archive-with-projects domain error on both the MCP tool and the REST route
- **describe:** archive MCP input and failure context
- **it:** rejects a missing or non-integer project_funnel_id
- **it:** exposes project_funnel_id in failureContext

### `tests/Feature/Mcp/Tools/ArchiveProjectFunnelToolTest.php`
- **describe:** archive-project-funnel-tool
- **it:** archives an empty project funnel of the current frame
- **it:** rejects archive when the funnel still has linked projects
- **it:** defines hasLinkedProjects with slug and HTTP 422
- **it:** does not archive a funnel from another frame
- **it:** denies archive without project_funnels.edit on the funnel
- **it:** denies archive when the user only has edit on a neighboring funnel
- **it:** rejects a missing project_funnel_id payload
- **it:** rejects a non-integer project_funnel_id payload
- **it:** exposes project_funnel_id in failureContext
- **it:** declares input schema for archive
- **it:** validates frame_id and project_funnel_id in ArchiveProjectFunnel rules
- **it:** requires valid input when archiving via the service
- **it:** archives via ArchiveProjectFunnel service directly

### `tests/Feature/Mcp/Tools/CreateProjectFunnelToolTest.php`
- **describe:** create-project-funnel-tool
- **it:** applies default boolean flags when optional booleans are omitted
- **it:** generates a unique prefix from the name when prefix is omitted
- **it:** suffixes the generated prefix when the same name already exists in the frame
- **it:** persists an explicit prefix that differs from the acronym generated from the name
- **it:** appends the funnel at the end of the frame order list
- **it:** creates a scalar funnel in the current frame
- **it:** creates with optional scalar flags and frame-scoped foreign keys
- **it:** still creates an inactive funnel when the active usage limit is full
- **it:** returns usage limit error when active create exceeds quota
- **it:** denies create without project_funnels.create
- **it:** denies create when the user only has edit on an existing funnel
- **it:** rejects foreign-frame form_id and business_area_id
- **it:** rejects a missing name payload
- **it:** rejects a prefix longer than ten characters
- **it:** rejects invalid prefix, condition, and typed optional fields
- **it:** ignores hostile steps in the MCP payload
- **it:** exposes name in failureContext
- **it:** accepts null for optional scalar fields
- **it:** declares input schema properties for create

### `tests/Feature/Mcp/Tools/EditProjectFunnelToolTest.php`
- **describe:** edit-project-funnel-tool
- **it:** partially updates scalars on a funnel in the current frame
- **it:** clears nullable scalars when null is sent
- **it:** accepts null for boolean flags and keeps current values
- **it:** accepts null for name and condition and keeps current NOT NULL values
- **it:** clears funnel_config_template_id when null is sent
- **it:** clears project_term when null is sent
- **it:** updates prefix and echoes it in the structured response
- **it:** updates boolean flags and project term in the current frame
- **it:** deactivates the funnel when condition is set to inactive
- **it:** keeps the edited funnel own prefix when re-saving the same acronym
- **it:** rejects an explicit prefix already used by another funnel of the frame
- **it:** updates funnel_config_template_id belonging to the funnel
- **it:** rejects funnel_config_template_id that belongs to another funnel
- **it:** returns usage limit error when activating exceeds quota
- **it:** denies edit without project_funnels.edit.{id}
- **it:** denies edit when the user only has edit on a neighboring funnel
- **it:** returns not found for a funnel from another frame
- **it:** rejects foreign-frame form_id and business_area_id
- **it:** rejects a missing project_funnel_id
- **it:** rejects a non-integer project_funnel_id payload
- **it:** rejects an empty name when name is present
- **it:** rejects invalid prefix, condition, and typed optional fields
- **it:** exposes project_funnel_id in failureContext
- **it:** declares input schema properties for edit

### `tests/Feature/Mcp/Tools/FunnelAttachmentToolsTest.php`
- **it:** registers funnel attachment tools on the management server
- **it:** publishes only the index tool in the agent ToolProvider catalogue
- **it:** creates a url attachment and lists it like the nested http route
- **it:** links an orphan attachment via the create tool
- **it:** edits and soft-deletes a url attachment via tools
- **it:** rejects linking an already-linked or foreign-frame attachment
- **it:** does not find a funnel of another frame on index
- **it:** denies create without project_funnels.edit via tester3
- **it:** denies edit and delete without project_funnels.edit via tester3
- **it:** does not find wrong-funnel or non-url attachments on edit and delete tools
- **it:** rejects create tool payloads that mix modes or omit url fields
- **it:** validates required integer shapes on funnel attachment tools
- **it:** declares schemas and failureContext for funnel attachment tools
- **it:** runs catalogue tools as an agent through ToolProvider
- **it:** rejects file create without upload and unknown type at the store service
- **it:** enforces store service rules and persisted fields
- **it:** stores a linked file attachment through the store service

### `tests/Feature/Mcp/Tools/FunnelTagStatusBlockingToolsTest.php`
- **it:** registers the funnel tag status and blocking tools on the management server
- **it:** declares schema and failureContext for funnel tag status and blocking tools
- **it:** rejects MCP tool calls when required arguments are missing
- **it:** rejects MCP tool calls when argument types are wrong
- **it:** creates indexes soft-deletes and restores a funnel tag through MCP
- **it:** creates a funnel status and a step blocking through MCP
- **it:** rejects creating a funnel tag with an invalid color through MCP
- **it:** rejects deleting a funnel tag still attached to a project through MCP
- **it:** soft-deletes and restores a funnel status through MCP
- **it:** gets and partially edits a funnel tag and status through MCP
- **it:** creates the same funnel tag shape via HTTP and MCP
- **it:** returns the same funnel_tag_in_use slug via HTTP and MCP
- **it:** denies MCP create without project_funnels.edit while view remains
- **it:** denies MCP edit delete and restore without project_funnels.edit while view remains
- **it:** treats null optional edit and create fields as not informed
- **it:** indexes step blockings for a tag and a status through MCP
- **it:** rejects a step blocking that names both a funnel tag and a funnel status through MCP
- **it:** keeps an existing automation_bypass when a later MCP save omits it
- **it:** does not delete or restore a tag or status of another funnel or frame through MCP
- **it:** deletes a step blocking that belongs to a funnel tag through MCP

### `tests/Feature/Mcp/Tools/ProjectFunnelAccessToolsTest.php`
- **describe:** get-project-funnel-access-tool
- **it:** returns the funnel access list
- **it:** returns error when funnel is not found
- **it:** returns error for a funnel of another frame
- **it:** denies access without view permission
- **it:** is registered on ToolProvider and ManagementServer
- **it:** declares input and output schemas and failureContext
- **it:** denies authorization when there is no authenticated user
- **it:** matches the REST access list for the same funnel
- **it:** returns structured content that matches the declared outputSchema
- **describe:** replace-project-funnel-access-tool
- **it:** replaces the access list and returns the updated entries
- **it:** clears all access when access is an empty array
- **it:** rejects access for a user from another frame
- **it:** returns error for a funnel of another frame
- **it:** matches the REST replace result for the same funnel
- **it:** rejects mistyped access entry fields with validation_errors
- **it:** denies replace without edit permission
- **it:** rejects replace payloads that omit or mistype required fields
- **it:** is registered on ToolProvider and ManagementServer
- **it:** declares input and output schemas and failureContext
- **it:** denies authorization when there is no authenticated user
- **it:** returns structured content that matches the declared outputSchema
- **describe:** ToolProvider runToolAsAgent (funnel access coverage)
- **it:** runs a text tool and a structured funnel-access tool as the agent

### `tests/Feature/Mcp/Tools/ProjectFunnelTemplateProjectsParityTest.php`
- **it:** returns the same lean template-projects list via HTTP GET and the get tool
- **it:** replaces to the same linked set via HTTP PUT and the replace tool
- **it:** returns the same validation_errors code for a non-template project on HTTP and MCP
- **it:** returns the same validation_errors code for a foreign-frame template on HTTP and MCP

### `tests/Feature/Mcp/Tools/ProjectFunnelTemplateProjectsToolsTest.php`
- **describe:** get-project-funnel-template-projects-tool
- **it:** returns the funnel template projects list
- **it:** returns error when funnel is not found
- **it:** returns error for a funnel of another frame
- **it:** denies access without view permission
- **it:** is registered on ToolProvider and ManagementServer
- **it:** declares input and output schemas and failureContext
- **it:** denies authorization when there is no authenticated user without consulting the Gate
- **describe:** replace-project-funnel-template-projects-tool
- **it:** replaces the template projects list and returns the updated entries
- **it:** clears all template projects when template_projects is an empty array
- **it:** rejects a non-template project
- **it:** rejects a template project from another frame
- **it:** denies replace without edit permission
- **it:** is registered on ToolProvider and ManagementServer
- **it:** declares input and output schemas and failureContext
- **it:** denies authorization when there is no authenticated user without consulting the Gate
- **it:** rejects replace payloads that break project_funnel_id or template_projects rules
- **describe:** ToolProvider runToolAsAgent (funnel template projects coverage)
- **it:** runs a text tool and a structured template-projects tool as the agent

### `tests/Feature/Mcp/Tools/ReorderProjectFunnelsToolTest.php`
- **describe:** reorder-project-funnels-tool
- **it:** reorders project funnels of the current frame
- **it:** keeps every order unique when a partial list is reordered
- **it:** ignores foreign-frame ids and still reorders local ones
- **it:** still reorders when the user lacks project_funnels.edit (same as HTTP reorder)
- **it:** rejects a missing project_funnel_ids payload
- **it:** rejects a non-array project_funnel_ids payload
- **it:** rejects non-integer entries in project_funnel_ids
- **it:** rejects a payload keyed by strings in project_funnel_ids
- **it:** rejects duplicate ids in project_funnel_ids
- **it:** returns project_funnel_ids as a zero-indexed list
- **it:** declares input schema for reorder
- **it:** validates frame_id and project_funnel_ids in ReorderProjectFunnels rules
- **it:** requires valid input when reordering via the service
- **it:** reorders soft-deleted funnels via the service
- **it:** casts list indexes to integers when persisting order
- **describe:** reorder-project-funnels-tool service rules and exact slots
- **it:** rejects a string-keyed payload when the service is called directly
- **it:** rejects duplicate ids when the service is called directly
- **it:** accepts numeric ids with a leading plus sign as the same funnel
- **it:** gives a colliding unlisted funnel the slot right after the highest listed position
- **it:** skips slots already held by unlisted funnels when resolving a collision

### `tests/Feature/Mcp/Tools/RestoreProjectFunnelToolTest.php`
- **describe:** restore-project-funnel-tool
- **it:** restores a soft-deleted project funnel of the current frame
- **it:** does not restore a funnel from another frame
- **it:** denies restore without project_funnels.edit on the funnel
- **it:** denies restore when the user only has edit on a neighboring funnel
- **it:** returns usage limit error when restoring an active funnel at quota
- **it:** rejects a missing project_funnel_id payload
- **it:** rejects a non-integer project_funnel_id payload
- **it:** exposes project_funnel_id in failureContext
- **it:** declares input schema for restore
- **it:** validates frame_id and project_funnel_id in RestoreProjectFunnel rules
- **it:** requires valid input when restoring via the service
- **it:** restores via RestoreProjectFunnel service directly
- **describe:** restore MCP input
- **it:** rejects a missing or non-integer project_funnel_id

### `tests/Feature/Mcp/Tools/StepAssistantToolsTest.php`
- **it:** creates lists gets edits and soft-deletes a step assistant via MCP tools
- **it:** returns not found for foreign frame funnel, wrong step, or another step assistant
- **it:** denies mutate without project_funnels.edit and index without view
- **it:** returns plan-limit error via create tool without saving
- **it:** creates a step assistant with result_as_dynamic_form via MCP
- **it:** rejects create that leaves the assistant without a result destination via MCP
- **it:** rejects ai_agent_id from another frame on MCP create
- **it:** rejects invalid failure_funnel_step_id on MCP create and edit
- **it:** declares schemas for index get create edit and delete step assistant tools
- **it:** rejects invalid MCP write payloads and exposes failureContext keys
- **it:** clears failure_funnel_step_id and result_as_dynamic_form with null via edit tool
- **it:** rejects edit that leaves the assistant without a result destination via MCP
- **it:** creates the same assistant shape via nested HTTP and MCP
- **it:** returns the same foreign-agent validation key on nested HTTP and MCP create
- **it:** registers step assistant tools on ToolProvider

### `tests/Feature/Mcp/Tools/ToolAnnotationsTest.php`
- **describe:** mcp tool contract
- **it:** builds every registered tool on the shared BaseTool
- **describe:** mcp tool annotations
- **it:** declares every behavior hint explicitly on all management server tools
- **it:** annotates each tool consistently with its actual behavior

### `tests/Feature/ProjectFunnel/ArchiveRestoreRestTest.php`
- **describe:** REST archive / restore project funnel
- **it:** archives a funnel through POST /api/management/project-funnels/{funnel}/archive
- **it:** rejects archive when the funnel still has linked projects
- **it:** returns 404 for a funnel from another frame and leaves it active
- **it:** restores a soft-deleted funnel through POST /api/management/project-funnels/{funnel}/restore
- **it:** rejects archive when the user only has edit on a neighboring funnel
- **it:** rejects restore when the user only has edit on a neighboring funnel
- **it:** rejects a non-integer restore id with validation_errors instead of casting to zero
- **it:** returns 404 for a soft-deleted funnel from another frame and leaves it trashed

### `tests/Feature/ProjectFunnel/CreateProjectFunnelCharacterizationTest.php`
- **describe:** create project funnel characterization (monolith POST /project-funnel)
- **it:** creates an active funnel in the current frame with the standard envelope
- **it:** creates an inactive funnel and reports objects_above_limit when the usage limit is reached
- **it:** rejects create when the user lacks project_funnels.create
- **it:** requires authentication
- **it:** fails validation when name or steps are missing

### `tests/Feature/ProjectFunnel/CreateProjectFunnelTest.php`
- **test:** create project funnel without optional attachments and tags
- **test:** create project funnel accepts null ids for new steps, tags and statuses
- **test:** create project funnel accepts explicit empty attachments, tags and statuses
- **test:** create project funnel stores new tags and statuses without optional color and conclusive flag
- **test:** create project funnel rejects tags and statuses without name instead of failing with a server error
- **test:** create project funnel rejects tags and statuses with a wrong typed name
- **test:** create project funnel rejects duplicate filled ids
- **test:** create project funnel accepts checklists without optional info and order
- **test:** create project funnel accepts explicit null info in checklists
- **test:** create project funnel rejects a null checklist order with a validation error
- **test:** saving an existing funnel without tags removes its tags, as POST replaces omitted lists
- **test:** saving an existing funnel with null step id creates a new step and keeps the sent one
- **test:** saving a funnel ignores tag and status ids that belong to another funnel
- **test:** create project funnel rejects access entries without a valid user id
- **test:** create project funnel grants access to a listed user
- **test:** create project funnel rejects access for a user from another frame and grants nothing
- **test:** create project funnel rejects access for a non existent user
- **test:** create project funnel rejects wrongly typed optional lists
- **test:** create project funnel with valid payload
- **test:** create project funnel persists funnel step show_customer_form and show_contact_form
- **test:** create project funnel persists funnel step hide_customer_form_when_linked and hide_contact_form_when_linked
- **test:** create project funnel defaults form visibility flags to false when omitted
- **test:** project term validation

### `tests/Feature/ProjectFunnel/DeleteFunnelTest.php`
- **describe:** delete / archive project funnel
- **it:** soft-deletes an empty funnel and returns the project_funnel payload
- **it:** rejects archive when the funnel still has linked projects
- **it:** fails validation when project_funnel_id is missing or not an integer
- **it:** returns 404 for a funnel from another frame
- **it:** returns 404 for an unknown funnel id
- **it:** returns 404 when the funnel is already soft-deleted
- **it:** rejects archive when the user lacks project_funnels.edit on the funnel
- **it:** rejects archive when the user only has edit on a neighboring funnel
- **it:** requires authentication
- **it:** defines ArchiveProjectFunnel validation rules for frame and funnel id
- **it:** rejects invalid ArchiveProjectFunnel execute payloads before archiving

### `tests/Feature/ProjectFunnel/FunnelAttachment/ProjectFunnelAttachmentCrudTest.php`
- **it:** lists creates updates and soft-deletes nested funnel attachments
- **it:** links an orphan attachment to the funnel via nested post
- **it:** rejects linking an attachment that is already linked or from another frame
- **it:** returns 404 when the attachment belongs to another funnel or the funnel is from another frame
- **it:** rejects updating a non-url attachment
- **it:** rejects mutually exclusive or incomplete store payloads
- **it:** denies mutate without project_funnels.edit and index without view
- **it:** keeps the flat funnel-attachments route working

### `tests/Feature/ProjectFunnel/FunnelControllerTest.php`
- **describe:** legacy project funnel routes handled by FunnelController
- **it:** keeps POST delete-funnel archiving an empty funnel and returning it
- **it:** keeps GET get-project-funnels listing funnels matching the search term
- **it:** keeps GET get-project-funnels returning only the funnel requested by id
- **it:** keeps POST project-funnel-link-toggle linking a project to a funnel with steps
- **it:** keeps POST update-project-funnel-status assigning the status to the project funnel
- **it:** keeps POST restore-funnel restoring an archived funnel
- **it:** keeps POST project-funnels/reorder assigning positions from the listed keys
- **it:** keeps POST clone-funnel returning a new funnel copy with the requested name
- **it:** keeps POST update-required-step-attachment toggling the watch flag of a step attachment
- **it:** rejects update-required-step-attachment without a valid id or watch flag
- **it:** keeps POST toggle-funnel-tag attaching and then detaching a tag from a project
- **describe:** legacy project funnel save branches
- **it:** keeps PATCH project-funnel merging omitted fields from the stored funnel
- **it:** regenerates the prefix when a stored funnel receives a different caller prefix
- **it:** keeps the template projects linked to the funnel when saving
- **it:** links an unattached funnel attachment to the saved funnel
- **it:** associates the business area sent on save and dissociates it when the payload omits it
- **it:** saves the sensation amount and the allow_execution flag of a step

### `tests/Feature/ProjectFunnel/GetProjectFunnelConfigurationServiceTest.php`
- **describe:** GetProjectFunnelConfiguration
- **it:** returns the full funnel graph for the current frame
- **it:** omits funnel_view_configs when no user is passed
- **it:** throws ModelNotFoundException for a missing funnel id
- **it:** throws ModelNotFoundException for a funnel belonging to another frame
- **it:** validates required and typed input fields
- **it:** casts project_funnel_id to integer when loading the funnel
- **it:** loads step restrictions and tag funnel_step_blockings
- **it:** eager loads the configuration graph without lazy-loading relations
- **it:** includes soft-deleted tags when with_trashed_relations is true
- **it:** includes soft-deleted funnel statuses when with_trashed_relations is true
- **it:** defaults with_trashed_relations to false when omitted
- **it:** maps funnel access entries with permission flags
- **it:** defaults include_automations to false and does not attach automations to steps
- **it:** returns automations grouped by step when include_automations is true and gate allows
- **it:** initializes empty automations on steps when include_automations is true but gate denies
- **it:** authorizes automations against the passed user, not Auth::user()
- **it:** leaves empty automations when include_automations is true but no user is passed
- **it:** returns automation component configs when include_automations is true
- **it:** only groups automations whose trigger points at the step without a discriminator
- **it:** ignores automations whose trigger is not linked to a funnel step
- **it:** skips automations without a trigger or matching step relation
- **it:** rejects fractional project_funnel_id strings at validation
- **it:** does not lazy-load steps after execute returns
- **describe:** GetProjectFunnelAccess (direct)
- **it:** requires frame_id and project_funnel_id with typed rules
- **it:** fails when the funnel is missing or belongs to another frame
- **it:** accepts a numeric string project_funnel_id and returns access entries

### `tests/Feature/ProjectFunnel/GetProjectFunnelTest.php`
- **describe:** GET project funnel (POST /api/management/get-project-funnels)
- **describe:** authorization and scoping
- **it:** returns the funnel configuration when the user can view it
- **it:** forbids users without view or view_all permission
- **it:** forbids users who only have a neighboring funnel edit permission
- **it:** answers 404 for a funnel of another frame
- **it:** answers 404 for a funnel id that does not exist
- **describe:** request validation (controller rules)
- **it:** rejects requests without project_funnel_id
- **it:** rejects a non-integer project_funnel_id
- **it:** rejects an invalid include_automations value
- **it:** rejects a non-integer offset
- **it:** rejects an invalid with_trashed_relations value
- **it:** returns validation errors before authorization when the payload is invalid
- **describe:** access field
- **it:** returns users who have the view permission with correct permission flags
- **it:** does not include users without the view permission in access
- **it:** returns multiple users in access when multiple have view permission
- **it:** returns role_based_view_all correctly for users with projects.index_all role permission
- **describe:** include_automations
- **it:** returns automations grouped by step when include_automations is true
- **it:** returns empty automation array for steps without automations
- **it:** returns empty automations for all steps when user lacks automations.index permission
- **it:** does not return automations when include_automations is false
- **describe:** restrictions, blockings and trashed relations
- **it:** returns step restrictions and tag funnel_step_blockings
- **it:** includes soft-deleted tags when with_trashed_relations is true
- **describe:** REST resource (GET /api/management/project-funnels/{funnel})
- **it:** returns the full funnel configuration for the funnel
- **it:** serializes the full funnel graph through API resources
- **it:** serializes automations through resources on the full read
- **it:** uses the same project_funnel representation on read and write
- **it:** returns 404 for a funnel from another frame
- **it:** returns complete step and form relations with missing attribute checks enabled
- **it:** prevents unauthorized users from viewing a funnel
- **it:** checks view permission before building the funnel configuration
- **describe:** GET project funnels index scoping (GET /api/management/project-funnels)
- **it:** lists only the funnels the user can view individually
- **it:** returns no funnels when the user has no per-funnel view grant in the frame
- **it:** resolves no viewable ids for a user without any relationship to the requested frame
- **it:** resolves no viewable ids when no permissions team is set

### `tests/Feature/ProjectFunnel/GetProjectFunnelsTest.php`
- **describe:** get project funnels
- **it:** retrieves active project funnels
- **it:** filters by name
- **it:** filters by condition (active)
- **it:** filters by condition (inactive)
- **it:** filters by condition (active and inactive)
- **it:** filters by business_area.id
- **it:** includes trashed records when filtering
- **it:** filters only trashed records
- **it:** prevents unauthorized users from get project funnels
- **it:** filters by permissions for viewing specific funnel
- **describe:** REST resource (GET /api/management/project-funnels)
- **it:** retrieves the first paginated page of frame funnels through the api resource
- **it:** paginates the frame funnels with page and perPage
- **it:** counts only viewable funnels in meta after permission scoping
- **it:** lists every funnel of the frame when the user holds the general project_funnels.view grant
- **it:** lets a user with the general project_funnels.view grant open a funnel the list returns
- **it:** prevents unauthorized users from listing funnels
- **it:** gives the apiResource the canonical index name and keeps filter hydrate on the legacy list

### `tests/Feature/ProjectFunnel/ProjectFunnelAccessTest.php`
- **describe:** GET project-funnels/{funnel}/access
- **it:** returns the same access shape as get-project-funnels configuration
- **it:** forbids users without view permission
- **it:** answers 404 for a funnel of another frame
- **it:** answers 404 for a funnel id that does not exist
- **describe:** PUT project-funnels/{funnel}/access
- **it:** replaces the access list and returns the updated entries
- **it:** clears all access when access is an empty array
- **it:** rejects access for a user from another frame with 422
- **it:** rejects a non existent user id with 422
- **it:** rejects a non-boolean step_change with 422
- **it:** forbids users without edit permission
- **it:** answers 404 for a funnel of another frame
- **it:** does not revoke the same funnel permission name on a foreign-frame relationship
- **describe:** FunnelController CreateProjectFunnel access sync
- **it:** grants funnel access through the monolítico save path
- **it:** covers cheap FunnelController branches used by the access card

### `tests/Feature/ProjectFunnel/ProjectFunnelControllerTest.php`
- **describe:** REST project funnel controller
- **it:** lists the frame funnels filtered by search
- **it:** shows the funnel with the same base representation as POST and PATCH
- **it:** does not show a funnel from another frame
- **it:** stores a funnel and returns it under project_funnel
- **it:** updates a funnel and returns the same representation
- **it:** archives and restores a funnel through the REST routes
- **it:** returns the funnel metrics for the requested period

### `tests/Feature/ProjectFunnel/ProjectFunnelCorrectionsTest.php`
- **describe:** name length matches the varchar(255) column
- **it:** rejects a name longer than 255 characters on POST project-funnels
- **it:** rejects a name longer than 255 characters on PUT project-funnels/{id}
- **it:** returns an MCP error instead of a database error for a name longer than 255 characters on create
- **it:** returns an MCP error instead of a database error for a name longer than 255 characters on edit
- **describe:** usage counter follows committed rows
- **it:** does not consume usage when the insert fails on a duplicate prefix
- **describe:** explicit prefix already used in the frame
- **it:** rejects an explicit prefix on store instead of silently suffixing it
- **it:** rejects an explicit prefix on update instead of silently suffixing it
- **describe:** authorization runs before validation on store
- **it:** answers 403 instead of 422 for a user without create permission and an invalid payload
- **describe:** restore over REST respects the plan limit
- **it:** answers 402 and keeps the funnel archived when the frame is at its limit
- **describe:** legacy create order
- **it:** takes an order above the highest one, counting archived funnels
- **describe:** generated prefix from the name
- **it:** uses the initials of a multi-word name
- **it:** drops accents and non-letters before taking the initials
- **it:** truncates the initials of a long name to ten characters
- **it:** falls back to two random letters when the name has no letters

### `tests/Feature/ProjectFunnel/ProjectFunnelProjectTermValidatorTest.php`
- **describe:** ProjectFunnelProjectTermValidator
- **it:** accepts a payload without project_term
- **it:** accepts a known key and a locale with singular and plural labels
- **it:** accepts a null key
- **it:** rejects malformed project_term payloads

### `tests/Feature/ProjectFunnel/ProjectFunnelRepresentationTest.php`
- **describe:** project funnel representation
- **it:** returns the same base representation on POST, PATCH and GET item
- **describe:** project funnel model helpers
- **it:** allows execution unless the flag is explicitly turned off
- **it:** exposes no extra related model pivots

### `tests/Feature/ProjectFunnel/ProjectFunnelResourcesTest.php`
- **describe:** project funnel resources
- **it:** serializes a funnel tag with its step blockings
- **it:** serializes a funnel status with its step blockings
- **it:** serializes a step blocking
- **it:** serializes a funnel attachment with its uploader when loaded
- **it:** serializes a funnel view config from its DTO
- **it:** serializes a step assistant
- **it:** serializes a step checklist
- **it:** serializes a step attachment with its uploader when loaded
- **it:** serializes a step restriction
- **it:** serializes a template project without leaking the model
- **it:** serializes a funnel access entry from the precomputed flags
- **it:** serializes the funnel with its loaded graph and counters
- **it:** serializes a funnel step with its loaded relations
- **it:** serializes a form and counts its answers only when provided

### `tests/Feature/ProjectFunnel/ProjectFunnelTemplateProjectsTest.php`
- **describe:** GET project-funnels/{funnel}/template-projects
- **it:** returns the linked template projects as a lean list
- **it:** forbids users without view permission
- **it:** answers 404 for a funnel of another frame
- **it:** answers 404 for a funnel id that does not exist
- **describe:** PUT project-funnels/{funnel}/template-projects
- **it:** replaces the template projects list and returns the updated entries
- **it:** clears all template projects when template_projects is an empty array
- **it:** rejects a non-template project with 422
- **it:** rejects a template project from another frame with 422
- **it:** rejects a non existent project id with 422
- **it:** rejects duplicate template project ids on the nested put with 422
- **it:** forbids users without edit permission
- **it:** answers 404 for a funnel of another frame
- **describe:** FunnelController CreateProjectFunnel template_projects sync
- **it:** links template projects through the monolítico save path
- **it:** keeps monolítico sync tolerant of duplicate template project ids
- **it:** covers cheap FunnelController branches used by the template-projects card

### `tests/Feature/ProjectFunnel/ProjectFunnelUsageCounterTest.php`
- **describe:** restore usage
- **it:** does not consume usage when restoring a funnel that is already active
- **it:** answers 200 without consuming usage when the endpoint restores an active funnel at the limit
- **it:** still blocks restoring an archived funnel when the frame is at its limit
- **describe:** observer
- **it:** does not consume usage when creating an inactive funnel
- **it:** consumes usage when creating an active funnel and blocks at the limit
- **it:** creates inactive funnels freely even at the limit
- **it:** does not decrement when deleting or restoring an inactive funnel
- **it:** decrements and increments when deleting and restoring an active funnel
- **it:** refuses to restore an active funnel when the limit is reached
- **it:** decrements once when force deleting an active funnel
- **it:** does not decrement again when force deleting an already trashed funnel
- **it:** does not consume usage when cloning an inactive funnel
- **it:** consumes usage when cloning an active funnel
- **it:** adjusts usage when toggling the condition
- **it:** does not double count when saving an active funnel without changing the condition
- **it:** aborts activation at the limit and keeps the funnel inactive
- **it:** does not decrement below zero nor leak usage across frames
- **it:** matches the real recount of active funnels after a mix of operations
- **describe:** save endpoint
- **it:** keeps an inactive funnel inactive when saving without condition
- **it:** does not let an explicit activation exceed the limit
- **it:** counts an explicit activation below the limit
- **it:** rejects an invalid condition
- **it:** keeps an active funnel active and uncounted twice when saving without condition
- **it:** creates a new funnel inactive when the limit is reached
- **describe:** usage persistence
- **it:** persists a zero count so a stale value is not read back
- **describe:** usage sync job key discovery
- **it:** discovers usage keys in the array store
- **it:** ignores unrelated cache keys
- **describe:** usage screen recount
- **it:** returns the real active funnel count when the stored counter is wrong
- **it:** heals a counter that is below the real count
- **it:** does not count funnels of another frame
- **describe:** observer with partial select
- **it:** does not decrement when deleting an inactive funnel loaded without condition
- **it:** decrements when deleting an active funnel loaded without condition
- **describe:** usage service branches
- **it:** refuses to check and increment a funnel usage once the limit is reached
- **it:** updates the seat cap of a role type through the audited limit path
- **it:** forgets cached role type limits without changing the stored caps
- **it:** rejects an object type that is not a known usage object

### `tests/Feature/ProjectFunnel/ReorderFunnelsTest.php`
- **describe:** reorder project funnels
- **it:** should reorder project funnels based on the given IDs
- **it:** should fail validation if project_funnel_ids is missing or invalid
- **it:** rejects an empty project_funnel_ids array
- **it:** rejects duplicate ids in the reorder payload instead of letting the last one win
- **it:** only updates funnels present in the payload and leaves others untouched
- **it:** keeps every order unique after a partial reorder
- **it:** rejects a payload keyed by strings instead of collapsing every position to the same order
- **it:** treats a numeric-string id as the same funnel and keeps every order unique
- **it:** keeps the whole frame unique after a partial reorder, seeded funnels included
- **it:** keeps an archived funnel order unique when a partial reorder collides with it
- **it:** moves every unlisted funnel that collides with the list to a free slot
- **it:** creates a new funnel above every order after a partial reorder
- **it:** does not change the order of a funnel from another frame
- **it:** reorders soft-deleted funnels in the same frame
- **it:** ignores unknown funnel ids and still reorders known ones
- **it:** still reorders when the user lacks project_funnels.edit (legacy index semantics)
- **it:** requires authentication
- **it:** rejects invalid ReorderProjectFunnels execute payloads before reordering
- **it:** validates frame_id and project_funnel_ids in ReorderProjectFunnels rules
- **describe:** ReorderProjectFunnels exact order slots
- **it:** gives a colliding unlisted funnel the slot right after the highest listed position
- **it:** skips slots already held by unlisted funnels when resolving a collision

### `tests/Feature/ProjectFunnel/RestoreFunnelTest.php`
- **describe:** restore project funnel
- **it:** restores a soft-deleted funnel and returns the project_funnel payload
- **it:** keeps funnel order unique when a new funnel is created after archiving and the archived one is restored
- **it:** still returns 200 when restoring an already active funnel
- **it:** fails validation when project_funnel_id is missing or not an integer
- **it:** returns 404 for a funnel from another frame
- **it:** returns 404 for an unknown funnel id
- **it:** rejects restore when the user lacks project_funnels.edit on the funnel
- **it:** rejects restore when the user only has edit on a neighboring funnel
- **it:** requires authentication
- **it:** returns 402 when restoring an active funnel would exceed the usage limit
- **it:** restores an inactive archived funnel even when the active usage limit is full
- **it:** defines RestoreProjectFunnel validation rules for frame and funnel id
- **it:** rejects invalid RestoreProjectFunnel execute payloads before restoring
- **describe:** ProjectFunnelUsageObserver transitions
- **it:** takes a usage slot when an inactive funnel is reactivated
- **it:** fails closed when reactivating an inactive funnel would exceed the limit
- **it:** frees a usage slot when an active funnel is deactivated
- **it:** does not release a usage slot when a trashed funnel is force deleted

### `tests/Feature/ProjectFunnel/SaveProjectFunnelTest.php`
- **describe:** create project funnel with help text in step
- **it:** should create a project funnel with steps having help text and null values
- **describe:** save project funnel tags
- **it:** should create funnel tags correctly
- **it:** should update funnel tags correctly
- **it:** should not update a tag that is soft-deleted
- **it:** should permanently delete tag when not included in payload
- **it:** should create and manage step blockings correctly
- **it:** should create step blockings for a step from another project funnel
- **it:** should archive a tag (soft delete)
- **it:** should restore an archived tag
- **describe:** save project funnel status
- **it:** should create funnel status correctly
- **it:** should update funnel status correctly
- **it:** should not edit a funnel status that is soft-deleted
- **it:** should permanently delete funnel status if not included in payload
- **it:** should create and manage step blockings correctly for statuses
- **it:** should create step blockings for a step from another project funnel (statuses)
- **it:** should archive a funnel status (soft delete)
- **it:** should restore an archived funnel status
- **describe:** save show cost info
- **it:** should create a project funnel with show_cost_info default true when not sent
- **it:** should create a project funnel with show_cost_info false when sent
- **it:** should update show_cost_info when re-saving the funnel
- **describe:** save project funnel prefix
- **it:** should create a project funnel with custom prefix when provided
- **it:** should update prefix when editing funnel and prefix is sent
- **describe:** save project funnel access sync
- **it:** grants listed access on create and clears it when access is omitted on a full save

### `tests/Feature/ProjectFunnel/StepAssistant/ProjectFunnelStepAssistantCrudTest.php`
- **it:** lists creates shows patches and soft-deletes nested step assistants
- **it:** rejects funnel_step_id in the body and incomplete create payloads
- **it:** returns 404 for foreign frame funnel, wrong step, or assistant from another step
- **it:** denies mutate without project_funnels.edit and index without view
- **it:** returns 402 when the step assistant plan limit is reached without soft-failing
- **it:** keeps the legacy steps assistants config route working
- **it:** creates a nested assistant with result_as_dynamic_form
- **it:** rejects create that leaves the assistant without a result destination
- **it:** rejects ai_agent_id from another frame on create
- **it:** rejects failure_funnel_step_id from another frame or the same step
- **it:** clears failure_funnel_step_id on patch and covers nullable step rule branches
- **it:** rejects patch that leaves the assistant without a result destination
- **it:** resolves route step id when the route parameter is a scalar
- **it:** resolves route step id from a bound FunnelStep model
- **it:** rejects a bound step object that has no id when resolving routeStepId
- **it:** declares nested store and update validation rules
- **it:** fails existsStepRule with a translated missing-step message

### `tests/Feature/ProjectFunnel/StoreProjectFunnelTest.php`
- **describe:** POST /api/management/project-funnels (StoreProjectFunnel)
- **it:** creates an active funnel with scalars only and a generated prefix
- **it:** returns the created funnel through the resource shape
- **it:** applies persisted defaults when optional booleans and project_term are omitted
- **it:** persists project_term when provided
- **it:** assigns order one above the highest existing order before insert
- **it:** assigns an order above every existing funnel even when orders have gaps
- **it:** scopes auto prefix collision handling to the current frame
- **it:** accepts an explicit prefix and frame-scoped foreign keys
- **it:** returns 402 when an active create would exceed the usage limit
- **it:** still creates an inactive funnel when the active usage limit is full
- **it:** rejects create without project_funnels.create
- **it:** rejects create when the user only has edit on an existing funnel
- **it:** requires authentication
- **it:** fails validation when name is missing
- **it:** rejects html in the funnel name
- **it:** rejects invalid optional field types and condition values
- **it:** rejects malformed project_term payloads
- **it:** accepts a valid project term key and locale payload
- **it:** rejects malformed project_term when the service is called directly
- **it:** rejects foreign-frame business_area_id and form_id
- **it:** ignores hostile children keys and still creates only scalars
- **it:** rejects an invalid prefix
- **describe:** monolith POST /project-funnel still silent-inactive on limit
- **it:** keeps CreateProjectFunnel catching the limit as INACTIVE
- **describe:** StoreProjectFunnel service contract
- **it:** rejects invalid input for every service rule
- **it:** rejects a payload that omits a required service field
- **it:** rejects a well-formed frame id that does not exist
- **it:** rejects numeric-looking ids that are not integers
- **it:** rejects a business area and a form from another frame
- **it:** accepts null for every optional field and applies the defaults
- **it:** starts the order at zero when the frame has no funnels yet

### `tests/Feature/ProjectFunnel/UpdateProjectFunnelTest.php`
- **describe:** PUT /api/management/project-funnels/{id} (UpdateProjectFunnel)
- **it:** should update funnel_config_template_id
- **it:** returns the updated funnel through the resource shape
- **it:** should unset funnel_config_template_id
- **it:** accepts PATCH with the same template_id contract
- **it:** no-ops successfully when funnel_config_template_id is omitted
- **it:** should fail when funnel_config_template_id does not belong to project_funnel
- **it:** fails validation for a non-integer funnel_config_template_id
- **it:** fails validation for an unknown funnel_config_template_id
- **it:** fails validation when funnel_config_template_id is 0
- **it:** prevents unauthorized users from updating project funnel
- **it:** rejects update when the user only has edit on a neighboring funnel
- **it:** returns 404 for a funnel from another frame
- **it:** returns 404 for an unknown project funnel id
- **it:** requires authentication
- **it:** updates scalar name and boolean flags without touching omitted fields
- **it:** updates prefix via GenerateFunnelAcronym when provided
- **it:** passes frame context and exclude id into GenerateFunnelAcronym when setting prefix
- **it:** updates project_term, show_cost_info, and allow_execution
- **it:** rejects an invalid prefix and keeps the previous value
- **it:** rejects malformed project_term payloads and keeps the previous value
- **it:** ignores hostile steps and tags and only applies scalar changes
- **it:** accepts frame-scoped business_area_id and form_id
- **it:** rejects foreign-frame business_area_id and form_id
- **it:** returns 402 when activating a funnel would exceed the usage limit
- **it:** deactivates even when the frame is already at its funnel limit
- **describe:** step
- **describe:** sort_config
- **it:** should update from x to y
- **it:** should call the service 
- **it:** shouldn't call the service 
- **it:** fails because validations
- **describe:** ProjectFunnelRequest funnel_config_template_id closure
- **it:** returns early when the custom rule receives null
- **describe:** UpdateProjectFunnel service contract
- **it:** leaves the funnel untouched when only the identifiers are sent
- **it:** treats null on NOT NULL fields as an omitted value
- **it:** accepts an empty prefix as a no-op
- **it:** clears nullable references and project_term when null is sent
- **it:** rejects invalid input for every service rule and keeps the funnel unchanged
- **it:** requires the frame and funnel identifiers
- **it:** rejects business areas, forms and templates that do not belong to the frame or funnel
- **it:** rejects numeric-looking business area, form and template ids
- **describe:** ProjectFunnelRequest rules over HTTP
- **it:** keeps optional fields nullable and partial updates valid
- **it:** rejects invalid values for each request rule with a validation error on that field

### `tests/Feature/Seeder/PopulateProjectFunnelsTest.php`
- **describe:** project funnel seeder
- **it:** should populate project funnels correctly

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

### `tests/Feature/Studio/StudioAccessControlTest.php`
- **describe:** studio access permission registry
- **it:** registers studio.access as a global permission owned by the Property role
- **it:** creates the permission through the migration, idempotently
- **it:** builds a frame-qualified app permission name
- **describe:** GET studio access
- **it:** lists the users and frame roles that hold studio.access
- **it:** never lists the global Property role nor holders of another frame
- **it:** requires frame_settings.view
- **it:** rejects application tokens
- **describe:** PUT studio access
- **it:** grants studio.access to the given users and roles
- **it:** revokes whoever left the lists (sync)
- **it:** empties the holders with empty lists but keeps the owner wildcard
- **it:** does not touch the holders of another frame
- **it:** rejects a user of another frame
- **it:** rejects a role of another frame
- **it:** rejects the global Property role
- **it:** rejects a missing list, garbage ids and duplicates
- **it:** requires frame_settings.edit.permissions
- **it:** lets a member with frame_settings.edit.permissions manage it
- **describe:** app access
- **it:** grants the app permission, created in the current frame
- **it:** lists the holders of the app
- **it:** answers empty lists for an app nobody was granted
- **it:** revokes whoever left the lists (sync)
- **it:** deletes the app permission when both lists are empty
- **it:** DELETE removes the app permission and every grant
- **it:** DELETE of an app never shared is a no-op
- **it:** keeps the same app key of another frame untouched
- **it:** rejects a user or a role of another frame and the Property role
- **it:** rejects an invalid app key
- **it:** requires studio.access
- **it:** lets a member with studio.access share an app
- **describe:** get-auth-user access keys
- **it:** gives the owner (wildcard) studio access and every app
- **it:** gives nothing to a member without grants
- **it:** reflects direct grants
- **it:** reflects grants through a role
- **it:** drops the app key once the access is revoked or the app deleted
- **it:** ignores app permissions named after another frame
- **describe:** frame scoping of each layer
- **it:** the request rules reject users and roles outside the frame on their own
- **it:** the sync service rejects users and roles outside the frame on its own
- **describe:** roles screen and app permissions
- **it:** setup-role keeps the app permissions the payload does not send
- **it:** setup-role never attaches the app permission of another frame
- **it:** hides the app permissions from the roles screen listing
- **describe:** app tokens
- **it:** keeps the tokens of generated apps out of the access endpoints
- **it:** lets the Studio own token (app:studio) reach the access endpoints
- **it:** still applies the permissions to the Studio token
- **it:** never lets a generated app mint the Studio token
- **it:** still reads get-auth-user with an app token
- **describe:** studio signature on the app endpoints
- **it:** passes a call signed for the authenticated user, frame, app and method
- **it:** rejects a call without the signature header
- **it:** rejects a malformed or wrong signature
- **it:** rejects a signature made with another secret
- **it:** accepts a timestamp inside the 300 s window
- **it:** rejects an expired signature or one from beyond the window ahead
- **it:** rejects a signature bound to another user, frame, app or method
- **it:** rejects every call while the secret is not configured (fails closed)
- **it:** keeps the studio access endpoint free of the signature
- **describe:** manage all apps permission
- **it:** registers studio.apps.manage as a global permission
- **it:** creates the permission through the migration, idempotently
- **it:** gives the owner (wildcard) studio_manage_apps in get-auth-user
- **it:** denies studio_manage_apps to a member without the grant, even with studio.access
- **it:** reflects a direct grant or a grant through a role
- **it:** does not count a grant made in another frame
- **describe:** app ownership transfer
- **it:** answers the new owner of the app
- **it:** accepts a target that holds studio.access through a role or the owner wildcard
- **it:** lets any member with studio.access call it (the Worker checks owner or manager)
- **it:** requires studio.access from the caller
- **it:** rejects a call without signature or with a wrong one
- **it:** rejects a missing or malformed user_id
- **it:** rejects a user that does not exist
- **it:** rejects a user of another frame only
- **it:** rejects a member that is not active
- **it:** rejects a member without studio.access, with a clear message
- **it:** ignores studio.access the target holds only in another frame
- **it:** takes the frame from the token, never from the body or the query
- **it:** validates the new owner in the frame of the token even when the body names another
- **it:** rejects an invalid app key
- **it:** keeps generated app tokens out of the endpoint
- **it:** persists nothing in the database
- **it:** the request rules reject users outside the frame or inactive on their own
- **it:** the service rejects users outside the frame or without studio.access on its own
- **describe:** signed app endpoints for managers
- **it:** accepts a caller holding studio.access or studio.apps.manage
- **it:** refuses a caller holding neither permission
- **it:** lets a manager share an app for real
- **it:** still refuses a manager grant made in another frame
- **describe:** transfer target message
- **it:** explains in the app locale that the new owner needs studio.access

### `tests/Feature/TemplateEngine/DataProviderTest.php`
- **describe:** DataProviders
- **it:** ProjectDetailsDataProvider returns project data
- **it:** UserEmailDataProvider returns user email
- **it:** DataProviders check required parameters
- **it:** DataProviders handle validation with canHandle method
- **it:** TemplateService references DataProviders by name
- **it:** TemplateService throws exception for non-existent provider
- **it:** DataProviders can be registered dynamically

### `tests/Feature/UsageLimit/ErpRevertUsageLimitChangeControllerTest.php`
- **test:** admin can revert applied purchase changelog
- **test:** rejects revert of non-applied changelog
- **test:** returns 404 when changelog belongs to different frame
- **test:** returns 404 for non-existent changelog
- **test:** admin can list changelogs for a frame
- **test:** index does not leak changelogs from other frames
- **test:** filter[status]=pending narrows results
- **test:** filter[object_type] narrows results
- **test:** requires admin auth to list changelogs
- **test:** answers 409 and keeps the purchase when the next cycle invoice is locked

### `tests/Feature/UsageLimit/UsageLimitProductsControllerTest.php`
- **test:** returns purchasable products
- **test:** requires usage_limit.index permission
- **test:** response includes display_unit_factor and display_unit_label
- **test:** response tells whether each product is billed every cycle
- **test:** response defaults display_unit_factor to 1 and label to null when unset
- **test:** includes current_max_quantity and current_usage on each row
- **test:** excludes products without price_brackets when scheme requires them
- **test:** includes unit-priced products without price_brackets
- **test:** excludes products with limiter_object_type not in allowed list
- **test:** excludes soft-deleted products
- **test:** returns full row shape

### `tests/Observe/InvoiceObserverUsageLimitBumpTest.php`
- **test:** paid usage limit bump invoice applies changelogs
- **test:** canceled usage limit bump invoice cancels pending changelogs
- **test:** created_at
- **test:** regenerates the next cycle invoice when a recurring bump is paid
- **test:** does not regenerate for a non recurring bump
- **test:** applies the limit even when the next cycle invoice is locked
- **test:** stamps the purchase cycle on a recurring bump invoice
- **test:** regenerates the following cycle invoice when the bump is paid after the cycle advanced
- **test:** emits a supplementary invoice of the whole yearly cycle when the next cycle invoice is locked
- **test:** emits a supplementary invoice when the next cycle invoice is already paid
- **test:** emits the supplementary invoice once and paying it applies and regenerates nothing
- **test:** a new purchase does not cancel a pending supplementary invoice
- **test:** leaves no later cycle invoice of a fixed-term subscription billing without the item
- **test:** cancels the later pending cycle invoices of a fixed-term subscription when the next one is locked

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

### `tests/Service/ProjectFunnel/GenerateFunnelAcronymTest.php`
- **describe:** GenerateFunnelAcronym service
- **it:** generates acronym from name when prefix is not provided
- **it:** uses the first and middle letters when the name is a single word
- **it:** uses custom prefix when provided and valid
- **it:** normalizes custom prefix to uppercase
- **it:** adds counter suffix when prefix already exists
- **it:** keeps acronym at max 10 chars when prefix is 10 chars and already exists
- **it:** replaces last N chars with sum when counter has multiple digits
- **it:** fails validation for invalid prefixes
- **it:** keeps same prefix when exclude_project_funnel_id is the only funnel with that prefix

### `tests/Service/ProjectFunnel/GetFunnelStatusUsagesTest.php`
- **it:** requires a funnel_status argument
- **it:** reports not in use when the status has no external references
- **it:** lists projects whose funnel assignment still has the status
- **it:** lists step restrictions that target the status
- **it:** lists automations whose components reference the status
- **it:** builds a funnel_status_in_use exception with the usages payload

### `tests/Service/ProjectFunnel/GetFunnelTagUsagesTest.php`
- **it:** requires a funnel_tag argument
- **it:** reports not in use when the tag has no external references
- **it:** lists projects that still have the tag attached
- **it:** lists step restrictions that target the tag
- **it:** lists automations whose components reference the tag
- **it:** builds a funnel_tag_in_use exception with the usages payload

### `tests/Service/UsageLimit/GetRecurringUsageLimitChargesTest.php`
- **test:** sums only applied purchases of recurring products of the frame
- **test:** converts base units with display_unit_factor
- **test:** prices with the product scheme and brackets
- **test:** still bills a recurring product that was soft-deleted after the sale
- **test:** returns an empty list when the frame bought nothing recurring
- **test:** skips products whose net quantity is zero
- **test:** orders lines by product name
- **test:** breaks ties of product name by product id
- **test:** isRecurringPurchase is false for ERP overrides and non-recurring products
- **test:** isRecurringPurchase is true for a purchase of a trashed recurring product

### `tests/Service/UsageLimit/PreviewUsageLimitPurchaseTest.php`
- **test:** multi item preview returns lines and total
- **test:** rejects empty items
- **test:** rejects duplicate object type
- **test:** scales new_max_quantity by display_unit_factor for products with a multiplier
- **test:** does not multiply quantity for products without a display_unit_factor
- **test:** charges recurring items pro rata for the rest of the cycle
- **test:** scales the pro rata of a yearly subscription
- **test:** charges at least one day when the cycle ends today
- **test:** counts the days of a real cycle bounded by start and end of day
- **test:** keeps non recurring products at full price
- **test:** refuses recurring items without an active subscription
- **test:** prices a recurring bracket purchase as the change of the cycle line it causes

### `tests/Service/UsageLimit/PurchaseUsageLimitBumpsTest.php`
- **test:** creates invoice and changelogs for active subscription
- **test:** blocks when frame is read only
- **test:** blocks when no active subscription
- **test:** cancels prior pending invoice before creating new one
- **test:** prior pending invoice is not canceled when preview throws (H2 rollback)
- **test:** persists delta and new_max_quantity in base units when product has a display_unit_factor
- **test:** acquires for update lock on frame row (H1 lock)
- **test:** refuses recurring items on a legacy flat price
- **test:** refuses recurring items while trial or pending activation
- **test:** refuses recurring items while the next cycle invoice is in the gateway
- **test:** stores the pro rata as charged amount

### `tests/Service/UsageLimit/RevertUsageLimitChangeTest.php`
- **test:** reverts applied purchase changelog
- **test:** rejects non applied changelog
- **test:** rejects non purchase reason
- **test:** created_at
- **test:** regenerates the next cycle invoice without the reverted item
- **test:** is refused while the next cycle invoice is locked
- **test:** reverts a recurring purchase on a frame without an active subscription

### `tests/Unit/Billing/CouponDiscountCalculationTest.php`
- **it:** applies percentage discount correctly
- **it:** applies fixed discount correctly
- **it:** caps fixed discount at amount when value exceeds total
- **it:** throws when percentage discount exceeds amount
- **it:** applies role_type_override to covered role types only
- **it:** role_type_override does not increase price when override is higher than unit_price
- **describe:** recurring product lines
- **it:** applies a product override as a ratio over a yearly line
- **it:** never lets a product override raise the price
- **it:** rounds the ratio discount of a line_amount line to four decimals
- **it:** keeps the seat override result for lines without line_amount
- **it:** leaves recurring lines out of a percentage coupon by default
- **it:** caps a fixed coupon at the eligible base
- **it:** discounts pro rated recurring lines with a product override
- **it:** gives no pro rated discount when only ineligible recurring lines are charged

### `tests/Unit/ProjectQueryingFunnelAnswerPoolSortTest.php`
- **it:** sorts projects by funnel form answer with raw positional arguments
- **it:** sorts projects by funnel form answer when object args follow filter key order
- **it:** sorts projects by funnel form answer when object argument keys are shuffled
- **it:** rejects incomplete funnel form answer sort arguments
- **it:** rejects legacy bare edge-then-funnel sort argument order
- **it:** rejects funnel form answer sort when the funnel belongs to another frame
- **it:** rejects funnel form answer sort when the edge belongs to another frame
- **it:** declares funnel form answer sort arguments in metadata matching the filter

## Notebook titles

- Caderno — index
- notebook_id: `01a23374-cdab-7333-878b-79337ddb5533`
- default_page_id: `11921`
- pages: **2**
- [Página principal](./11921-p-gina-principal.md) (`11921`)
- [Detalhes técnicos](./11922-detalhes-t-cnicos.md) (`11922`)

## project.md excerpt

```markdown
# DOP-1306 — [Config IA] 1.13 Assistentes da etapa

_Dumped at 2026-12-09T13:37:48-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a23373-e538-7004-bb6f-5544170727a7`
- code: `DOP-1306`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite consultar e gerenciar assistentes de uma etapa pelas rotas REST aninhadas no funil e pelo MCP, sem reenviar a configuração inteira.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): ## Nested step assistants

Documentar o CRUD aninhado:

`/project-funnels/{project_funnel}/steps/{step}/assistants`

- `GET` index, `POST` store, `GET` show, `PATCH`/`PUT` update, `DELETE` destroy
- Path params: `project_funnel`, `step`, `assistant`
- Soft-delete / 402 / ownership do funil conforme a implementação

As rotas legadas em `/steps/{step}/assistants` continuam (tela atual até DOP-1291); marcar como supersedidas no Postman se fizer sentido.

### Correção QA/CR

`PATCH`/`edit` que deixar o assistente sem destino de resultado (`result_as_media` falso e `result_as_dynamic_form` vazio) responde **422**.

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

