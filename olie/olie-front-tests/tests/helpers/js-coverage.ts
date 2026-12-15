import type { Page, TestInfo } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

/** Opt-in via E2E_COVERAGE=1 (see ./run-coverage.sh). */
export function isJsCoverageEnabled(): boolean {
    const v = process.env.E2E_COVERAGE
    return v === '1' || v === 'true' || v === 'yes'
}

export function coverageRootDir(): string {
    return path.join(process.cwd(), 'test-results', 'coverage')
}

export function coverageRawDir(): string {
    return path.join(coverageRootDir(), 'raw')
}

/**
 * URL include/exclude for Istanbul merge.
 * Override with E2E_COVERAGE_INCLUDE / E2E_COVERAGE_EXCLUDE (comma-separated substrings).
 * Defaults keep management app sources and drop Vite / vendor noise.
 */
export function shouldIncludeCoverageUrl(url: string): boolean {
    if (!url || url === 'about:blank') {
        return false
    }

    const exclude = (process.env.E2E_COVERAGE_EXCLUDE ??
        'node_modules,@vite,vite/client,vite/dist,/@id/,/deps/,chrome-extension:')
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean)

    for (const needle of exclude) {
        if (url.includes(needle)) {
            return false
        }
    }

    const includeRaw = process.env.E2E_COVERAGE_INCLUDE
    if (includeRaw === undefined || includeRaw === '') {
        // App code from Vite (src / @src) or built assets under /assets/
        return (
            url.includes('/src/') ||
            url.includes('/@src/') ||
            url.includes('/assets/') ||
            url.includes('packages/management')
        )
    }

    if (includeRaw === '*') {
        return true
    }

    return includeRaw
        .split(',')
        .map((s) => s.trim())
        .filter(Boolean)
        .some((needle) => url.includes(needle))
}

export async function startPageJsCoverage(page: Page): Promise<void> {
    if (!isJsCoverageEnabled()) {
        return
    }
    // Keep hits across create → list → edit navigations in one test.
    await page.coverage.startJSCoverage({
        resetOnNavigation: false,
        reportAnonymousScripts: false,
    })
}

export async function stopAndPersistPageJsCoverage(
    page: Page,
    testInfo: TestInfo
): Promise<void> {
    if (!isJsCoverageEnabled()) {
        return
    }

    let entries: Awaited<ReturnType<Page['coverage']['stopJSCoverage']>> = []
    try {
        entries = await page.coverage.stopJSCoverage()
    } catch {
        // Page already closed or coverage never started.
        return
    }

    const kept = entries.filter((e) => shouldIncludeCoverageUrl(e.url) && e.source)
    if (kept.length === 0) {
        return
    }

    const rawDir = coverageRawDir()
    fs.mkdirSync(rawDir, { recursive: true })

    const safeId = testInfo.testId.replace(/[^a-zA-Z0-9._-]+/g, '_').slice(0, 120)
    const file = path.join(
        rawDir,
        `w${testInfo.workerIndex}-${safeId}-${Date.now()}.json`
    )

    fs.writeFileSync(
        file,
        JSON.stringify({
            testId: testInfo.testId,
            title: testInfo.titlePath.join(' › '),
            workerIndex: testInfo.workerIndex,
            entries: kept.map((e) => ({
                url: e.url,
                scriptId: e.scriptId,
                source: e.source,
                functions: e.functions,
            })),
        }),
        'utf8'
    )
}
