import { type Response } from '@playwright/test'

/**
 * List/show stubs for kanban/list specs that intercept the current screen
 * routes: GET `/get-project-funnels` and POST `/get-project-funnels`.
 * DOP-1140 keeps those calls; the nested REST switch is DOP-1291.
 */

type FunnelStub = { id: number | string } & Record<string, unknown>

function pathnameOf(url: string): string {
    return new URL(url).pathname
}

function parseBody(body: unknown): Record<string, unknown> | null {
    if (body == null || body === '') {
        return null
    }
    if (typeof body === 'object') {
        return body as Record<string, unknown>
    }
    if (typeof body !== 'string') {
        return null
    }
    try {
        return JSON.parse(body) as Record<string, unknown>
    } catch {
        return null
    }
}

export function isProjectFunnelsListPath(path: string): boolean {
    return /\/get-project-funnels\/?$/.test(path)
}

export function stubbedProjectFunnelBody(
    url: string,
    method: string,
    funnels: readonly FunnelStub[],
    requestBody?: unknown
): Record<string, unknown> | null {
    const path = pathnameOf(url)

    if (method === 'GET' && isProjectFunnelsListPath(path)) {
        return {
            response: true,
            project_funnels: [...funnels],
        }
    }

    if (method === 'POST' && isProjectFunnelsListPath(path)) {
        const payload = parseBody(requestBody)
        const requestedId = payload?.project_funnel_id
        const funnel =
            funnels.find(item => String(item.id) === String(requestedId)) ?? funnels[0]
        return {
            response: true,
            project_funnel: funnel,
            funnel_view_configs: [],
        }
    }

    return null
}

export function isProjectFunnelShowResponse(response: Response): boolean {
    if (response.request().method() !== 'POST') {
        return false
    }
    try {
        return isProjectFunnelsListPath(new URL(response.url()).pathname)
    } catch {
        return false
    }
}
