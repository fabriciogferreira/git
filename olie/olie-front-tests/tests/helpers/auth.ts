import { type Page, type Response, expect } from '@playwright/test'

// API validates min length 20; keep in sync with isolated-user stub.
const E2E_RECAPTCHA_TOKEN = 'e2e-playwright-token-xxxxxxxxxxxx'

/** Matches api-main UserSeeder / User factory local defaults. Overridable via env. */
export function e2eCredentials() {
    return {
        user: process.env.E2E_USER || 'tester@olie.ai',
        password: process.env.E2E_PASSWORD || 'password',
    }
}

/** Landing SPA base URL (signup / forgot-password live here, not on management). */
export function e2eLandingURL() {
    return (process.env.E2E_LANDING_URL || 'http://landing-page.olie.localhost').replace(
        /\/$/,
        ''
    )
}

/** SweetAlert2 toast / popup copy shown for auth feedback. */
export const AUTH_TOAST = {
    loggedIn: /Logado com sucesso|Successfully logged in/i,
    invalidCredentials: /Email ou senha inválidos|Invalid email or password|credenciais não são válidas/i,
    registered: /Usuário registrado|User registered/i,
} as const

/**
 * Invisible reCAPTCHA often never loads inside the e2e container (no Google / timeout),
 * leaving Login with token=null → request_errors.required_token.
 * Stub grecaptcha before /auth so getToken() always resolves.
 * Pair with api-main skipping RecaptchaValidate in local|testing
 * (local uses Google's test secret which accepts any token).
 */
export async function stubRecaptchaForPage(page: Page) {
    await page.route('https://www.google.com/recaptcha/**', route => route.abort())
    await page.route('https://www.gstatic.com/recaptcha/**', route => route.abort())

    await page.addInitScript(token => {
        const fake = {
            ready: (cb: () => void) => cb(),
            execute: () => {
                queueMicrotask(() => {
                    const cb = (window as unknown as { onRecaptchaCallback?: (t: string) => void })
                        .onRecaptchaCallback
                    cb?.(token)
                })
            },
            reset: () => undefined,
        }

        Object.defineProperty(window, 'grecaptcha', {
            configurable: true,
            get: () => fake,
            set: () => undefined,
        })
    }, E2E_RECAPTCHA_TOKEN)
}

async function dismissErrorModal(page: Page) {
    const ok = page.getByRole('button', { name: /^OK$/i })
    if (await ok.isVisible().catch(() => false)) {
        await ok.click()
    }
}

/**
 * Seconds to wait after a 429, preferring `Retry-After` and falling back to the app envelope's
 * `wait_seconds` (`FrameworkExceptionRenderer` sends both). Capped so a stuck limiter cannot hang
 * the suite forever.
 */
async function throttleWaitSeconds(response: Response, capSeconds = 3): Promise<number> {
    // Host-card parallel suite: waiting full Retry-After (30–60s) made the wall
    // worse than a fast fail. Cap low; RateLimiters are raised in ensure.
    const retryAfter = response.headers()['retry-after']
    const body = (await response.json().catch(() => null)) as {
        wait_seconds?: string | number
    } | null

    const seconds = Number(retryAfter ?? body?.wait_seconds ?? capSeconds)
    if (!Number.isFinite(seconds) || seconds <= 0) {
        return capSeconds
    }
    return Math.min(capSeconds, seconds)
}

function sleep(seconds: number) {
    return new Promise<void>(resolve => setTimeout(resolve, seconds * 1000))
}

/** Assert a SweetAlert2 toast/popup containing `pattern` is visible. */
export async function expectSwalToast(page: Page, pattern: RegExp, timeout = 10_000) {
    const toast = page.locator('.swal2-container').getByText(pattern)
    await expect(toast.first()).toBeVisible({ timeout })
}

/** Login via /auth with explicit credentials. Optional absolute baseURL for isolated frames. */
export async function loginWithCredentials(
    page: Page,
    user: string,
    password: string,
    baseURL?: string
) {
    await stubRecaptchaForPage(page)

    const authPath = baseURL ? `${baseURL.replace(/\/$/, '')}/auth` : '/auth'
    const maxAttempts = 6
    let throttled = 0

    for (let attempt = 1; attempt <= maxAttempts; attempt++) {
        await page.goto(authPath)
        await expect(page.getByRole('heading', { name: /Logar no gerencial|Log in/i })).toBeVisible({
            timeout: 20_000,
        })

        // DOP-1226: e-mail first. Password (or the magic-link step) appears only after Continuar.
        // `throttle:magic-link` also covers POST /login/identify — wait for it so a 429
        // retries instead of burning 20s on a password field that never appears.
        await page.locator('[data-testid="login-email"]').fill(user)

        const passwordInput = page.locator('[data-testid="login-password"]')
        if (!(await passwordInput.isVisible())) {
            const identifyWait = page.waitForResponse(
                r => /\/login\/identify\b/.test(r.url()) && r.request().method() === 'POST',
                { timeout: 30_000 }
            )
            await page.locator('[data-testid="login-submit"]').click()
            const identifyResponse = await identifyWait
            if (identifyResponse.status() === 429) {
                if (throttled >= 3) {
                    throw new Error(`login/identify throttled (429) after ${throttled} waits`)
                }
                throttled++
                await sleep(await throttleWaitSeconds(identifyResponse))
                await dismissErrorModal(page)
                continue
            }
            const usePassword = page.locator('[data-testid="login-use-password"]')
            await expect(passwordInput.or(usePassword)).toBeVisible({ timeout: 15_000 })
            if (await usePassword.isVisible()) {
                await usePassword.click()
            }
            await expect(passwordInput).toBeVisible()
        }

        await passwordInput.fill(password)

        const [response] = await Promise.all([
            page.waitForResponse(
                r => /\/login\b/.test(r.url()) && r.request().method() === 'POST',
                { timeout: 30_000 }
            ),
            page.locator('[data-testid="login-submit"]').click(),
        ])

        // `throttle:login` is 8/min per IP and E2E provisions many users; wait it out instead of
        // failing the spec. Capped so a persistently saturated bucket still surfaces as a failure.
        if (response.status() === 429) {
            if (throttled >= 3) {
                throw new Error(`login throttled (429) after ${throttled} waits`)
            }
            throttled++
            await sleep(await throttleWaitSeconds(response))
            continue
        }

        try {
            await expect(page).not.toHaveURL(/\/auth/, { timeout: 20_000 })
            return
        } catch (err) {
            if (attempt === maxAttempts) throw err
            await dismissErrorModal(page)
        }
    }
}

/**
 * Bootstrap a session by injecting a framed Sanctum token (skips /auth + reCAPTCHA).
 * Requires `E2E_AUTH_TOKEN` + `E2E_USER_ID` (optional `E2E_FRAME_TYPE`, default `work`).
 *
 * Mint a framed token (api-main):
 * `php artisan tinker` → `$user->createToken('e2e', abilities: ['management:access'], frame_id: $frame->id)`
 */
export async function loginWithInjectedToken(page: Page, baseURL?: string) {
    const token = process.env.E2E_AUTH_TOKEN
    const userId = process.env.E2E_USER_ID
    if (!token || !userId) {
        throw new Error('loginWithInjectedToken requires E2E_AUTH_TOKEN and E2E_USER_ID')
    }

    const frameType = process.env.E2E_FRAME_TYPE || 'work'
    const origin = (baseURL || process.env.E2E_BASE_URL || 'http://devframe.olie.localhost').replace(
        /\/$/,
        ''
    )

    // storageState from auth.setup already restores localStorage — one goto is enough.
    await page.goto(`${origin}/`, { waitUntil: 'domcontentloaded' })
    if (!/\/auth/.test(page.url())) {
        const hasToken = await page.evaluate(() => Boolean(localStorage.getItem('token')))
        if (hasToken) {
            return
        }
    }

    // Set token once — do NOT use addInitScript. Logout clears localStorage and
    // reloads; an init script would re-inject the token and keep the session.
    await page.goto(`${origin}/auth`, { waitUntil: 'domcontentloaded' })
    await page.evaluate(
        ({ token, userId, frameType }) => {
            localStorage.setItem('token', token)
            localStorage.setItem('user_id', userId)
            localStorage.setItem('frame_type', frameType)
        },
        { token, userId, frameType }
    )

    await page.goto(`${origin}/`)
    await expect(page).not.toHaveURL(/\/auth/, { timeout: 30_000 })
}

/**
 * Login via /auth. Defaults to seeded tester@olie.ai / password.
 * When `E2E_AUTH_TOKEN` + `E2E_USER_ID` are set, injects a framed token instead
 * (local stacks often reject the Playwright reCAPTCHA stub → "Token inválido").
 */
export async function loginAsE2EUser(page: Page) {
    if (process.env.E2E_AUTH_TOKEN && process.env.E2E_USER_ID) {
        await loginWithInjectedToken(page)
        return
    }
    const { user, password } = e2eCredentials()
    await loginWithCredentials(page, user, password)
}

/**
 * Open the sidebar user menu and click logout.
 * Clears token + reloads → middleware sends the user back to /auth.
 */
export async function logoutFromUserMenu(page: Page) {
    const menuTrigger = page
        .locator('button[data-bs-toggle="dropdown"]')
        .filter({ has: page.locator('img') })
        .first()

    await expect(menuTrigger).toBeVisible({ timeout: 20_000 })
    await menuTrigger.click()

    const logoutItem = page
        .locator('.dropdown-menu .dropdown-item')
        .filter({ hasText: /Sair|Leave/i })
        .first()
    await expect(logoutItem).toBeVisible({ timeout: 5_000 })

    await Promise.all([
        page.waitForURL(/\/auth/, { timeout: 30_000 }),
        logoutItem.click(),
    ])
}
