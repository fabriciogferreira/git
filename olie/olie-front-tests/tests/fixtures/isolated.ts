import { test as base, expect } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'
import { loginWithCredentials, stubRecaptchaForPage } from '../helpers/auth'
import {
    provisionIsolatedE2EUser,
    type IsolatedE2EUser,
} from '../helpers/isolated-user'
import {
    startPageJsCoverage,
    stopAndPersistPageJsCoverage,
} from '../helpers/js-coverage'

/**
 * Worker-scoped isolated company: provision + UI login once per worker,
 * then each test gets a fresh context with that storageState + baseURL.
 *
 * Problema: beforeEach chamava register/MailHog/frame/login a cada teste.
 */

type WorkerFixtures = {
    isolatedAccount: IsolatedE2EUser & { storageStatePath: string }
}

export const test = base.extend<object, WorkerFixtures>({
    isolatedAccount: [
        async ({ browser }, use, workerInfo) => {
            // test-results is bind-mounted and writable; /app/playwright is not.
            const authDir = path.join(process.cwd(), 'test-results', '.auth')
            fs.mkdirSync(authDir, { recursive: true })
            const storageStatePath = path.join(
                authDir,
                `isolated-w${workerInfo.workerIndex}.json`
            )

            const setupContext = await browser.newContext()
            const page = await setupContext.newPage()
            const user = await provisionIsolatedE2EUser(setupContext.request, workerInfo)
            await stubRecaptchaForPage(page)
            await loginWithCredentials(page, user.email, user.password, user.baseURL)
            await setupContext.storageState({ path: storageStatePath })
            await setupContext.close()

            await use({ ...user, storageStatePath })
        },
        { scope: 'worker' },
    ],

    context: async ({ browser, isolatedAccount }, use) => {
        const context = await browser.newContext({
            baseURL: isolatedAccount.baseURL,
            storageState: isolatedAccount.storageStatePath,
        })
        await use(context)
        await context.close()
    },

    // Fresh pages start on about:blank — localStorage evaluate throws SecurityError.
    // Land on the isolated company before the test body (API helpers need the origin).
    // When E2E_COVERAGE=1, start JS coverage before the first navigation.
    page: async ({ context, isolatedAccount }, use, testInfo) => {
        const page = await context.newPage()
        await startPageJsCoverage(page)
        await page.goto(`${isolatedAccount.baseURL}/overview`, {
            waitUntil: 'domcontentloaded',
        })
        await use(page)
        await stopAndPersistPageJsCoverage(page, testInfo)
    },
})

export { expect }
export type { IsolatedE2EUser }
