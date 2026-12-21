import { defineConfig, devices } from '@playwright/test'
import { execSync } from 'node:child_process'
import dotenv from 'dotenv'
import path from 'path'

/**
 * Read environment variables from file.
 * https://github.com/motdotla/dotenv
 */
dotenv.config({ path: path.resolve(__dirname, '.env') })

/**
 * Inside Docker (e.g. front-* or a dedicated e2e container), `*.olie.localhost`
 * resolves to loopback (::1) and Traefik is unreachable. Map those hosts to the
 * Traefik service IP so Chromium hits the real gateway (Host header / baseURL
 * stay as `devframe.olie.localhost`). On the host this no-ops if olie-traefik
 * is not in /etc/hosts.
 */
function traefikHostResolverArg(): string | undefined {
    try {
        const line = execSync('getent hosts olie-traefik', { encoding: 'utf8' }).trim()
        const address = line.split(/\s+/)[0]
        if (!address) return undefined
        return `--host-resolver-rules=MAP *.olie.localhost ${address}, EXCLUDE localhost`
    } catch {
        return undefined
    }
}

const traefikResolver = traefikHostResolverArg()
// Under test-results (bind-mounted, writable by pwuser). /app/playwright is root-owned in the image.
const AUTH_FILE = path.join(__dirname, 'test-results/.auth/user.json')

function coverageFlagOn(): boolean {
    const v = process.env.E2E_COVERAGE
    return v === '1' || v === 'true' || v === 'yes'
}

function buildReporters(): [string, Record<string, unknown>?][] {
    const reporters: [string, Record<string, unknown>?][] = []
    if (process.env.E2E_HTML === '1') {
        reporters.push(['html', { outputFolder: 'playwright-report/html', open: 'never' }])
    }
    if (coverageFlagOn()) {
        reporters.push(['./tests/reporters/js-coverage-reporter.ts'])
    }
    reporters.push(['line'])
    return reporters
}

const chromiumUse = {
    ...devices['Desktop Chrome'],
    ...(traefikResolver ? { launchOptions: { args: [traefikResolver] } } : {}),
}

/**
 * Specs that must drive /auth themselves (real login, stubs, or logout).
 * Kept out of the shared storageState project.
 *
 * Use `*suffix.spec.ts` (not `dop-1251-…` / `os-570-…` prefixes). Finalize /
 * host_card_e2e_strip_code rename features to the suffix; a CODE-prefixed
 * glob stops matching → those specs run under `chromium` with storageState
 * and then fill `[data-testid="login-email"]` on /auth while already logged
 * in → timeout (DOP-1141 Tests).
 */
const AUTH_DRIVEN_SPECS = [
    '**/auth.smoke.spec.ts',
    '**/*login-redirect.spec.ts',
    '**/*favorite-funnels.spec.ts',
    '**/*sidebar-frame-name-scroll.spec.ts',
    '**/*funnel-list-improvements.spec.ts',
    '**/*mobile-controls.spec.ts',
    // Stubs its own login + get-auth-user; shared storageState skips /auth.
    '**/*studio-ai-credits-billing.spec.ts',
]

/**
 * Local E2E against management (Traefik).
 * Override with E2E_BASE_URL if your subdomain differs.
 *
 * Requires the olie stack running (docker-workspace). This package does not
 * start the frontends.
 */
export default defineConfig({
    testDir: './tests',
    /**
     * Specs that call `loginAsIsolatedE2EUser` / isolated fixtures get a fresh
     * user + work frame per worker and are safe to run in parallel. Shared-seed
     * specs on `devframe` use storageState from the setup project.
     *
     *   # isolated / parallel-friendly file — do not pass --workers
     *   docker compose exec e2e npx playwright test tests/features/step-forms-before-create.spec.ts
     *
     *   # full suite (host-card default E2E_WORKERS=12)
     *   docker compose exec e2e npx playwright test --project=chromium --project=chromium-auth
     */
    fullyParallel: true,
    forbidOnly: !!process.env.CI,
    // Host-card parallel suite still flakes under load; one local retry absorbs
    // SecurityError/404 races without the CI-level double retry wall cost.
    retries: process.env.CI
        ? 2
        : process.env.E2E_RETRIES
          ? Number(process.env.E2E_RETRIES)
          : 1,
    // Prefer E2E_WORKERS; CLI --workers from the Tests runner overrides this.
    workers: process.env.E2E_WORKERS ? Number(process.env.E2E_WORKERS) : undefined,
    timeout: 90_000,
    /**
     * test-results e playwright-report são bind mounts no container (run.sh).
     * O Playwright apaga o outputDir/outputFolder antes de rodar; apagar um ponto
     * de montagem falha com EACCES (/app é root). Subpastas dentro dos mounts
     * são apagáveis pelo pwuser.
     */
    outputDir: 'test-results/artifacts',
    // line is cheap; full HTML report is opt-in (E2E_HTML=1) — HTML+trace-on
    // dominated host-card wall time (~30m suite writing zip per test).
    // E2E_COVERAGE=1 adds JS coverage merge → test-results/coverage/latest.json
    // (Chromium only; see ./run-coverage.sh).
    reporter: buildReporters(),
    use: {
        baseURL: process.env.E2E_BASE_URL ?? 'http://devframe.olie.localhost',
        // Default on-first-retry: trace:'on' for every test was the main disk/CPU
        // cost on jarvis. Force full traces with E2E_TRACE=on.
        trace:
            process.env.E2E_TRACE === 'on'
                ? 'on'
                : process.env.E2E_TRACE === 'off'
                  ? 'off'
                  : 'on-first-retry',
        screenshot: 'only-on-failure',
        actionTimeout: 15_000,
        navigationTimeout: 45_000,
    },
    projects: [
        {
            name: 'setup',
            testMatch: /auth\.setup\.ts/,
            use: chromiumUse,
        },
        {
            name: 'chromium',
            fullyParallel: true,
            dependencies: ['setup'],
            testIgnore: [...AUTH_DRIVEN_SPECS, '**/auth.setup.ts'],
            use: {
                ...chromiumUse,
                storageState: AUTH_FILE,
            },
        },
        {
            name: 'chromium-auth',
            fullyParallel: true,
            testMatch: AUTH_DRIVEN_SPECS,
            use: chromiumUse,
        },
    ],
})
