import { test, expect } from '@playwright/test'
import { checkoutFlowConsultationId, loginAsDoctor } from './helpers/doctor'
import {
    concludeCheckout,
    createPrescriptionFromCheckout,
    fillCheckoutPrescription,
    openDoctorCheckout,
    prescriptionCard,
} from './helpers/checkout'
import { expectReadableContrast, setResolvedTheme } from './helpers/theme'

/**
 * TV-205 — end-to-end checkout after leaving a consultation.
 *
 * Seed: `scripts/seed-ended-consultation.sh` (wired in run.sh) sets
 * E2E_CHECKOUT_CONSULTATION_ID to an ended consultation for doctor1.
 * Landing on /post-consultation is the same destination meet-front uses
 * after the doctor leaves the room.
 *
 * Edit-consultation is locked once ended/doctor-left (checkout-ready), so
 * this flow covers create + conclude only.
 */
test.describe('TV-205 checkout flow', () => {
    test.describe.configure({ mode: 'serial', timeout: 180_000 })

    let consultationId: string
    const prescriptionName = `Receita E2E TV-205 ${Date.now()}`

    test.beforeAll(() => {
        consultationId = checkoutFlowConsultationId()
    })

    test('doctor lands on unified checkout after consultation end', async ({
        page,
    }) => {
        await loginAsDoctor(page)
        await openDoctorCheckout(page, consultationId)

        await expect(
            page.getByRole('heading', { name: /Receita da consulta|Nova receita/i })
        ).toBeVisible()
        await expect(page.locator('#prescription-form-submit-button')).toBeVisible()
        await expect(
            page.locator('#prescription-checkout-edit-consultation-button')
        ).toHaveCount(0)
        await expect(page.locator('#checkout-conclude-button')).toBeVisible()
        await expect(
            page.getByRole('heading', { name: /^Prévia da receita$/i })
        ).toBeVisible()
    })

    test('create prescription on checkout then conclude', async ({ page }) => {
        await loginAsDoctor(page)
        await openDoctorCheckout(page, consultationId)

        // Form open when there are no prescriptions yet
        await fillCheckoutPrescription(page, {
            name: prescriptionName,
            sphereOd: -1.25,
            observations: 'Uso contínuo — E2E TV-205',
        })

        // Preview mirrors filled name
        await expect(
            page.locator('[data-prescription-document]').getByText(prescriptionName)
        ).toBeVisible()

        await createPrescriptionFromCheckout(page)

        // After save, form collapses; prescription appears in the list
        await expect(prescriptionCard(page, prescriptionName)).toBeVisible({
            timeout: 20_000,
        })
        await expect(page.locator('#checkout-new-prescription-button')).toBeVisible()
        await expect(page.locator('#checkout-conclude-button')).toHaveText(
            /Concluir checkout/i
        )

        await concludeCheckout(page)
    })

    test('reopening completed checkout shows saved prescription without conclude', async ({
        page,
    }) => {
        await loginAsDoctor(page)
        await openDoctorCheckout(page, consultationId)

        await expect(prescriptionCard(page, prescriptionName)).toBeVisible({
            timeout: 20_000,
        })
        // checkout_completed_at set — manage CTAs swap to read-only chrome.
        await expect(page.locator('#checkout-conclude-button')).toHaveCount(0)
        await expect(page.locator('#checkout-view-consultation-button')).toBeVisible()
        await expect(page.locator('#prescription-form-submit-button')).toHaveCount(0)
    })

    for (const theme of ['light', 'dark'] as const) {
        test(`checkout text contrast holds in ${theme} theme`, async ({ page }) => {
            await loginAsDoctor(page)
            await openDoctorCheckout(page, consultationId)
            await setResolvedTheme(page, theme)

            await expectReadableContrast(
                page.getByRole('heading', {
                    name: /Prepare a receita antes de concluir/i,
                }),
                `${theme} title`
            )
            await expectReadableContrast(
                page.getByText(/Confira os dados e emita a receita/i).first(),
                `${theme} description`
            )
        })
    }
})
