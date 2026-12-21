import { type Response } from '@playwright/test'

/**
 * REST list/show stubs for kanban/list specs that used to intercept
 * GET/POST `/get-project-funnels`.
 */

type FunnelStub = { id: number | string } & Record<string, unknown>

function pathnameOf(url: string): string {
    return new URL(url).pathname
}

export function isProjectFunnelsListPath(path: string): boolean {
    return /\/project-funnels\/?$/.test(path)
}

export function projectFunnelShowId(path: string): string | null {
    const match = path.match(/\/project-funnels\/([^/]+)\/?$/)
    if (!match || match[1] === 'reorder') {
        return null
    }
    return match[1]
}

export function stubbedProjectFunnelBody(
    url: string,
    method: string,
    funnels: readonly FunnelStub[]
): Record<string, unknown> | null {
    const path = pathnameOf(url)

    if (method === 'GET' && isProjectFunnelsListPath(path)) {
        return {
            response: true,
            project_funnels: [...funnels],
            meta: {
                current_page: 1,
                from: funnels.length ? 1 : null,
                to: funnels.length || null,
                last_page: 1,
                per_page: 100,
                total: funnels.length,
            },
        }
    }

    const showId = method === 'GET' ? projectFunnelShowId(path) : null
    if (showId) {
        const funnel = funnels.find(item => String(item.id) === showId) ?? funnels[0]
        return {
            response: true,
            project_funnel: funnel,
            funnel_view_configs: [],
        }
    }

    return null
}

export function isProjectFunnelShowResponse(response: Response): boolean {
    if (response.request().method() !== 'GET') {
        return false
    }
    try {
        return projectFunnelShowId(new URL(response.url()).pathname) !== null
    } catch {
        return false
    }
}
