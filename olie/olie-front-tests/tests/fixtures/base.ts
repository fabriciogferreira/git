import { test as base, expect } from '@playwright/test'
import {
    startPageJsCoverage,
    stopAndPersistPageJsCoverage,
} from '../helpers/js-coverage'

/**
 * Drop-in `test` for specs that do not use the isolated-company fixture.
 * When E2E_COVERAGE=1, collects Chromium JS coverage on the default page.
 *
 * Prefer `../fixtures/isolated` when the spec needs a fresh work frame.
 */
export const test = base.extend({
    page: async ({ page }, use, testInfo) => {
        await startPageJsCoverage(page)
        await use(page)
        await stopAndPersistPageJsCoverage(page, testInfo)
    },
})

export { expect }
