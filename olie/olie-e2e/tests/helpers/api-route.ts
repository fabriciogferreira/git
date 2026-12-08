import { type Page, type Route } from '@playwright/test'

/**
 * Match management API calls on both docker-workspace (`api.olie.localhost`)
 * and host-card (`api.{slug}.olie.localhost`). Specs that stubbed only the
 * former never intercepted host-card traffic.
 */
export function isOlieApiUrl(url: string): boolean {
    try {
        const host = new URL(url).hostname
        return host.startsWith('api.') && host.endsWith('.olie.localhost')
    } catch {
        return false
    }
}

export async function routeOlieApi(
    page: Page,
    handler: (route: Route) => Promise<void> | void
): Promise<void> {
    await page.route(url => isOlieApiUrl(typeof url === 'string' ? url : url.href), handler)
}
