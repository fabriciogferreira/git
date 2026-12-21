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
} from '../helpers/funnel-configuration'

/**
 * DOP-1291 REST create gaps: empty-step guard, queued funnel attachment, and
 * nested save failure after header create. Kept in a separate file from the
 * configuration baseline so each describe can use its own isolated workers.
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

test.describe('funnel configuration REST create gaps', { tag: '@essential' }, () => {
    test.describe.configure({ timeout: 180_000 })

    test('refuses to create a funnel with no steps and does not call REST', async ({ page }) => {
        await requireFunnelConfigScreen(page)
        const stamp = Date.now()
        let createPosted = false

        page.on('request', request => {
            try {
                if (
                    request.method() === 'POST' &&
                    /\/project-funnels\/?$/.test(new URL(request.url()).pathname)
                ) {
                    createPosted = true
                }
            } catch {
                // ignore non-URL requests
            }
        })

        await openFunnelCreateScreen(page)
        await fillFunnelName(page, `e2e-cfg-nostep-${stamp}`)
        await page.getByRole('button', { name: /^(Criar funil|Create funnel)$/i }).click()

        await expect(
            page.getByText(/Adicione pelo menos uma etapa|Add at least one step/i).first()
        ).toBeVisible({ timeout: 15_000 })
        await expect(page).toHaveURL(/\/funnels\/project-funnels\/new/)
        expect(createPosted).toBe(false)
        await expect(page.getByText(CREATE_TITLE).first()).toBeVisible()
    })

    test('queues a funnel attachment on create and uploads it after the REST create', async ({ page }) => {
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
        await modal.locator('input[type=file]').setInputFiles({
            name: fileName,
            mimeType: 'text/plain',
            buffer: Buffer.from('queued funnel attachment'),
        })
        await expect(modal.getByText(fileName).first()).toBeVisible({ timeout: 10_000 })
        await modal.locator('.btn-close').click()
        await expect(modal).toBeHidden({ timeout: 10_000 })

        let uploaded = false
        page.on('response', response => {
            try {
                if (
                    response.request().method() === 'POST' &&
                    /\/project-funnels\/\d+\/attachments\/?$/.test(new URL(response.url()).pathname) &&
                    response.ok()
                ) {
                    uploaded = true
                }
            } catch {
                // ignore non-URL responses
            }
        })

        const response = await saveNewFunnel(page)
        expect(response.status(), await response.text()).toBe(200)
        const body = (await response.json()) as { project_funnel?: { id?: number } }
        const funnelId = body.project_funnel?.id
        expect(funnelId).toBeTruthy()
        expect(uploaded).toBe(true)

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

    test('opens the edit screen of a funnel created before a nested save failure', async ({ page }) => {
        await requireFunnelConfigScreen(page)
        const stamp = Date.now()
        let createdId = 0

        page.on('response', async response => {
            try {
                if (
                    response.request().method() === 'POST' &&
                    /\/project-funnels\/?$/.test(new URL(response.url()).pathname) &&
                    response.ok()
                ) {
                    const body = (await response.json()) as { project_funnel?: { id?: number } }
                    createdId = body.project_funnel?.id ?? createdId
                }
            } catch {
                // ignore parse errors from unrelated responses
            }
        })

        await page.route(
            url => {
                try {
                    const path = new URL(typeof url === 'string' ? url : url.href).pathname
                    return /\/project-funnels\/\d+\/access\/?$/.test(path)
                } catch {
                    return false
                }
            },
            async route => {
                if (route.request().method() !== 'PUT') {
                    await route.continue()
                    return
                }
                await route.fulfill({
                    status: 422,
                    contentType: 'application/json',
                    body: JSON.stringify({
                        response: false,
                        message: 'validation_errors',
                        error: 'forced nested failure',
                    }),
                })
            }
        )

        await openFunnelCreateScreen(page)
        await fillFunnelName(page, `e2e-cfg-partial-${stamp}`)
        await addFunnelStep(page, `e2e-cfg-partial-step-${stamp}`)

        const response = await saveNewFunnel(page)
        expect(response.status(), await response.text()).toBe(422)
        expect(createdId).toBeGreaterThan(0)
        await expect(page).toHaveURL(new RegExp(`/funnels/project-funnels/${createdId}/edit`), {
            timeout: 20_000,
        })
    })
})
