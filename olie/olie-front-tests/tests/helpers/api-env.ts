/**
 * API base + Host for server-side fetches from the e2e process.
 *
 * Problema: defaults apontavam `olie-api-main:8080` / Host `api.olie.localhost`
 * (docker-workspace). No host-card o e2e usa `network_mode: host` + Caddy
 * `api.{slug}.olie.localhost` — `olie-api-main` não resolve (EAI_AGAIN) e Host
 * errado não casa no Caddyfile.
 *
 * Prefer `E2E_API_INTERNAL`, then `E2E_API_URL` (já setado no compose.e2e-host).
 */

export function e2eApiInternal(): string {
    return (
        process.env.E2E_API_INTERNAL ||
        process.env.E2E_API_URL ||
        'http://olie-api-main:8080'
    ).replace(/\/$/, '')
}

/** Host header for IdentifyFrameContext / reverse-proxy routing. */
export function e2eApiHost(): string {
    if (process.env.E2E_API_HOST) {
        return process.env.E2E_API_HOST
    }
    try {
        return new URL(e2eApiInternal()).host
    } catch {
        return 'api.olie.localhost'
    }
}

export function e2eAppHost(): string {
    return process.env.E2E_APP_HOST || 'olie.localhost'
}

/** Host-card stack has no landing Nuxt — skip landing SPA specs. */
export function e2eSkipLanding(): boolean {
    const v = (process.env.E2E_SKIP_LANDING || '').toLowerCase()
    return v === '1' || v === 'true' || v === 'yes'
}

/**
 * MailHog HTTP API base.
 * Problema: default `olie-mailhog:8025` só resolve no docker-workspace;
 * host-card (network_mode: host) → EAI_AGAIN. Prefer `E2E_MAIL_INTERNAL`
 * (compose.e2e-host: http://127.0.0.1:8025 → olie-hc-mailhog).
 */
export function e2eMailInternal(): string {
    if (process.env.E2E_MAIL_INTERNAL) {
        return process.env.E2E_MAIL_INTERNAL.replace(/\/$/, '')
    }
    return 'http://olie-mailhog:8025'
}
