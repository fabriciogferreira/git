import { type Page, expect } from '@playwright/test'
import { openProjectDetailsTab } from './project'

export type ContentFilter = 'default' | 'content' | 'logs'

const FILTER_OPTION_NAME: Record<ContentFilter, RegExp> = {
    default: /^Conteúdo e Logs$|^Content and Logs$/i,
    content: /^Conteúdo$|^Content$/i,
    logs: /^Logs$/i,
}

/**
 * Apply the content/logs filter after the widget is on screen.
 *
 * Writing localStorage before navigation is not enough: get-auth-user restores
 * `current_relationship.local_storage` from the server and can overwrite the key
 * with a stale value (often `"logs"` from earlier E2E runs).
 */
export async function setContentFilter(page: Page, filter: ContentFilter) {
    await page.evaluate(value => {
        localStorage.setItem('selected_project_content_filter', JSON.stringify(value))
    }, filter)

    // Trial/empty-frame banners (isolated companies) sit above the feed and
    // intercept option clicks — dismiss soft overlays before opening the select.
    const dismiss = page.getByRole('button', { name: /^OK$|Fechar|Close|Entendi/i })
    if (await dismiss.first().isVisible({ timeout: 500 }).catch(() => false)) {
        await dismiss.first().click({ force: true }).catch(() => undefined)
    }

    const select = page.locator('.content-toolbar .p-select').first()
    await expect(select).toBeVisible({ timeout: 15_000 })
    await select.click({ force: true })
    const option = page.getByRole('option', { name: FILTER_OPTION_NAME[filter] })
    await expect(option).toBeVisible({ timeout: 10_000 })
    await option.click({ force: true })
    await expect(select).toHaveText(FILTER_OPTION_NAME[filter])
}

async function dismissProjectNotFoundIfAny(page: Page) {
    const dialog = page.getByRole('dialog').filter({
        hasText: /O projeto não foi encontrado|project not found|Opss/i,
    })
    if (await dialog.isVisible({ timeout: 500 }).catch(() => false)) {
        await dialog.getByRole('button', { name: /^OK$/i }).click().catch(() => undefined)
        await dialog.waitFor({ state: 'hidden', timeout: 5_000 }).catch(() => undefined)
    }
}

async function openWithFeed(page: Page, projectId: string, tab: string, feedSelector: string) {
    // Wait for GET /projects/{id} (retries 404/429) — raw goto used to land on
    // "O projeto não foi encontrado" and never find #project_media_content.
    await openProjectDetailsTab(page, projectId, tab)
    await dismissProjectNotFoundIfAny(page)

    const feed = page.locator(feedSelector)
    try {
        await expect(feed).toBeVisible({ timeout: 35_000 })
    } catch {
        await dismissProjectNotFoundIfAny(page)
        await openProjectDetailsTab(page, projectId, tab)
        await expect(feed).toBeVisible({ timeout: 35_000 })
    }
}

export async function openProjectOverview(page: Page, projectId: string) {
    await openWithFeed(page, projectId, 'overview', '#project_media_content')
}

export async function openProjectContentTab(page: Page, projectId: string) {
    await openWithFeed(page, projectId, 'content', '#media_conversation_content')
}

export async function sendMediaMessage(page: Page, message: string) {
    // TipTap keeps draft in Vue (`draftMarkdown`); Playwright `fill()` often updates the
    // contenteditable DOM without emitting the editor update — type via the keyboard.
    const prose = page.locator('.ProseMirror').last()
    await prose.click()
    await page.keyboard.type(message, { delay: 10 })
    await expect(prose).toContainText(message)

    const send = page.locator('button.btn-primary').filter({ has: page.locator('.fa-paper-plane') })
    await Promise.all([
        page.waitForResponse(
            r => r.url().includes('/save-media') && r.request().method() === 'POST' && r.ok(),
            { timeout: 20_000 }
        ),
        send.click(),
    ])
}
