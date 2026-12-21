import { expect, type Page } from '@playwright/test'
import { test } from '../fixtures/isolated'
import { requireFeature } from '../helpers/feature'
import {
    addFunnelStep,
    CREATE_TITLE,
    fillFunnelName,
    openFunnelCreateScreen,
    openFunnelEditScreen,
    saveNewFunnel,
    VALIDATION_ERRORS_TOAST,
} from '../helpers/funnel-configuration'

/**
 * DOP-1140 configuration create gaps on the current screen save:
 * empty-step validation, queued funnel attachment, and a failed POST
 * `/project-funnel`. Nested REST create is DOP-1291.
 *
 * Tier: @essential
 */

async function requireFunnelConfigScreen(page: Page) {
    await requireFeature(page, {
        id: 'funnel-configuration-screen',
        probe: async () => {
            try {
                await openFunnelCreateScreen(page)
                return true
            } catch {
                return false
            }
        },
    })
}

test.describe('funnel configuration create gaps', { tag: '@essential' }, () => {
    test.describe.configure({ timeout: 180_000 })

    test('refuses to create a funnel with no steps', async ({ page }) => {
        await requireFunnelConfigScreen(page)
        const stamp = Date.now()

        await openFunnelCreateScreen(page)
        await fillFunnelName(page, `e2e-cfg-nostep-${stamp}`)
        await page.getByRole('button', { name: /^(Criar funil|Create funnel)$/i }).click()

        await expect(page.getByText(VALIDATION_ERRORS_TOAST).first()).toBeVisible({
            timeout: 15_000,
        })
        await expect(page.getByText(/O campo etapas é obrigatório|steps field is required/i).first()).toBeVisible({
            timeout: 15_000,
        })
        await expect(page).toHaveURL(/\/funnels\/project-funnels\/new/)
        await expect(page.getByText(CREATE_TITLE).first()).toBeVisible()
    })

    test('queues a funnel attachment on create and uploads it after save', async ({ page }) => {
        await requireFunnelConfigScreen(page)
        const stamp = Date.now()
        const funnelName = `e2e-cfg-attach-${stamp}`
        const fileName = `e2e-cfg-attach-${stamp}.txt`

        await openFunnelCreateScreen(page)
        await fillFunnelName(page, funnelName)
        await addFunnelStep(page, `e2e-cfg-attach-step-${stamp}`)

        await page
            .getByText(/Anexos do funil|Funnel attachments/i)
            .locator('xpath=ancestor::div[contains(@class,"col-")][1]')
            .getByRole('button')
            .click()

        const modal = page.locator('.modal.show').filter({ hasText: /Anexos do funil|Funnel attachments/i })
        await expect(modal).toBeVisible({ timeout: 10_000 })
        const uploadWait = page.waitForResponse(response => {
            try {
                return (
                    response.request().method() === 'POST' &&
                    /\/funnel-attachments\/?$/.test(new URL(response.url()).pathname) &&
                    response.ok()
                )
            } catch {
                return false
            }
        }, { timeout: 20_000 })
        await modal.locator('input[type=file]').setInputFiles({
            name: fileName,
            mimeType: 'text/plain',
            buffer: Buffer.from('queued funnel attachment'),
        })
        await expect(modal.getByText(fileName).first()).toBeVisible({ timeout: 10_000 })
        await uploadWait

        await modal.locator('.btn-close').click()
        await expect(modal).toBeHidden({ timeout: 10_000 })

        const response = await saveNewFunnel(page)
        expect(response.status(), await response.text()).toBe(200)
        const body = (await response.json()) as { project_funnel?: { id?: number } }
        const funnelId = body.project_funnel?.id
        expect(funnelId).toBeTruthy()

        await openFunnelEditScreen(page, funnelId as number)
        await page
            .getByText(/Anexos do funil|Funnel attachments/i)
            .locator('xpath=ancestor::div[contains(@class,"col-")][1]')
            .getByRole('button')
            .click()
        await expect(
            page.locator('.modal.show').getByText(fileName).first()
        ).toBeVisible({ timeout: 15_000 })
    })

    test('keeps the create screen when POST /project-funnel returns 422', async ({ page }) => {
        await requireFunnelConfigScreen(page)
        const stamp = Date.now()

        await page.route(
            url => {
                try {
                    const path = new URL(typeof url === 'string' ? url : url.href).pathname
                    return /\/project-funnel\/?$/.test(path)
                } catch {
                    return false
                }
            },
            async route => {
                if (route.request().method() !== 'POST') {
                    await route.continue()
                    return
                }
                await route.fulfill({
                    status: 422,
                    contentType: 'application/json',
                    body: JSON.stringify({
                        response: false,
                        message: 'validation_errors',
                        error: 'forced save failure',
                        validation: { name: ['forced save failure'] },
                    }),
                })
            }
        )

        await openFunnelCreateScreen(page)
        await fillFunnelName(page, `e2e-cfg-partial-${stamp}`)
        await addFunnelStep(page, `e2e-cfg-partial-step-${stamp}`)

        const response = await saveNewFunnel(page)
        expect(response.status(), await response.text()).toBe(422)
        await expect(page).toHaveURL(/\/funnels\/project-funnels\/new/)
        await expect(page.getByText(CREATE_TITLE).first()).toBeVisible()
    })
})
