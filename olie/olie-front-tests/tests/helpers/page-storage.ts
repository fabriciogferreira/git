import { type Page } from '@playwright/test'
import { resolvePageOrigin } from './navigation'

/**
 * page.evaluate(localStorage) throws SecurityError on about:blank / opaque
 * origins. Isolated workers start there; under load a failed navigation can
 * leave the page opaque again. Land on the company origin first.
 */
export async function ensureAppDocument(page: Page): Promise<void> {
    let url = ''
    try {
        url = page.url()
    } catch {
        url = ''
    }

    const opaque =
        !url ||
        url === 'about:blank' ||
        url === 'null' ||
        url.startsWith('chrome-error://') ||
        url.startsWith('chrome://')

    if (opaque) {
        await page.goto(`${resolvePageOrigin(page)}/overview`, {
            waitUntil: 'domcontentloaded',
        })
    }

    await page.waitForFunction(
        () => {
            try {
                void window.localStorage
                return true
            } catch {
                return false
            }
        },
        undefined,
        { timeout: 15_000 }
    )
}
