import { expect, type Page } from '@playwright/test'
import { test } from '../fixtures/isolated'
import { createE2EFunnelWithStepFormFlags } from '../helpers/project'
import { ensureAppDocument } from '../helpers/page-storage'

/**
 * Funnel list — archived filter after `GET /get-project-funnels`.
 * Seed helpers may still use other routes; this spec observes the list screen.
 */

const LIST_PATH = '/frame/funnels/list'
const ARCHIVED_BADGE = /^(Arquivado|Archived)$/i

function apiBaseUrl() {
    return process.env.E2E_API_URL || 'http://api.olie.localhost'
}

async function archiveFunnel(page: Page, funnelId: number) {
    await ensureAppDocument(page)
    const status = await page.evaluate(
        async ({ apiUrl, funnelId: id }) => {
            const token = localStorage.getItem('token')
            if (!token) {
                return 0
            }
            const res = await fetch(`${apiUrl}/api/management/delete-funnel`, {
                method: 'POST',
                headers: {
                    Authorization: `Bearer ${token}`,
                    Accept: 'application/json',
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ project_funnel_id: id }),
            })
            return res.status
        },
        { apiUrl: apiBaseUrl(), funnelId }
    )
    expect(status, 'archive funnel').toBe(200)
}

async function searchFunnelList(page: Page, name: string) {
    const search = page.getByRole('searchbox', { name: /^(Procurar|Search)$/i })
    await expect(search).toBeVisible({ timeout: 15_000 })
    const listWait = page.waitForResponse(response => {
        try {
            return (
                response.request().method() === 'GET' &&
                /\/get-project-funnels\/?$/.test(new URL(response.url()).pathname)
            )
        } catch {
            return false
        }
    }, { timeout: 20_000 })
    await search.fill(name)
    await listWait
}

test.describe('funnel list archived filter', { tag: '@essential' }, () => {
    test.describe.configure({ timeout: 90_000 })

    test('hides archived funnels until the archived filter is on', async ({ page }) => {
        const stamp = Date.now()
        const funnelName = `e2e-list-arch-${stamp}`
        const seeded = await createE2EFunnelWithStepFormFlags(page, {
            name: funnelName,
            stepName: `e2e-list-arch-step-${stamp}`,
        })

        await archiveFunnel(page, seeded.funnelId)

        const listWait = page.waitForResponse(response => {
            try {
                return (
                    response.request().method() === 'GET' &&
                    /\/get-project-funnels\/?$/.test(new URL(response.url()).pathname)
                )
            } catch {
                return false
            }
        }, { timeout: 20_000 })
        await page.goto(LIST_PATH, { waitUntil: 'domcontentloaded' })
        await listWait

        await searchFunnelList(page, funnelName)
        await expect(page.getByText(funnelName, { exact: true })).toHaveCount(0)

        const archivedWait = page.waitForResponse(response => {
            try {
                const url = new URL(response.url())
                return (
                    response.request().method() === 'GET' &&
                    /\/get-project-funnels\/?$/.test(url.pathname) &&
                    url.searchParams.get('filter[trashed]') === 'with'
                )
            } catch {
                return false
            }
        }, { timeout: 20_000 })

        await page.locator('button.btn-icon').filter({ has: page.locator('.fa-eye') }).click()
        await archivedWait

        await searchFunnelList(page, funnelName)
        const row = page.locator('tr').filter({ hasText: funnelName })
        await expect(row.first()).toBeVisible({ timeout: 15_000 })
        await expect(row.getByText(ARCHIVED_BADGE).first()).toBeVisible()

        await page.locator('button.btn-icon').filter({ has: page.locator('.fa-eye-slash') }).click()
        await searchFunnelList(page, funnelName)
        await expect(page.getByText(funnelName, { exact: true })).toHaveCount(0)
    })
})
