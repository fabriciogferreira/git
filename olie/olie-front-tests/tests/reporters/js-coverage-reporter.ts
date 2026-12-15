import type {
    FullConfig,
    FullResult,
    Reporter,
    Suite,
} from '@playwright/test/reporter'
import fs from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'
import {
    coverageRawDir,
    coverageRootDir,
    isJsCoverageEnabled,
} from '../helpers/js-coverage'

type RawEntry = {
    url: string
    scriptId: string
    source?: string
    functions: Array<{
        functionName: string
        isBlockCoverage: boolean
        ranges: Array<{ count: number; startOffset: number; endOffset: number }>
    }>
}

type RawFile = {
    testId: string
    title: string
    workerIndex: number
    entries: RawEntry[]
}

type FileSummary = {
    url: string
    path: string
    lines_total: number
    lines_covered: number
    pct: number
    uncovered_lines: number[]
}

/**
 * Merges per-test V8 dumps (test-results/coverage/raw/*.json) into Istanbul
 * HTML + lcov + latest.json for the agent `i run` loop.
 */
class JsCoverageReporter implements Reporter {
    private enabled = false
    private specArgs: string[] = []

    onBegin(_config: FullConfig, _suite: Suite): void {
        this.enabled = isJsCoverageEnabled()
        this.specArgs = process.argv.slice(2).filter((a) => !a.startsWith('-'))
        if (!this.enabled) {
            return
        }
        const root = coverageRootDir()
        fs.mkdirSync(path.join(root, 'raw'), { recursive: true })
        fs.mkdirSync(path.join(root, 'html'), { recursive: true })
    }

    async onEnd(_result: FullResult): Promise<void> {
        if (!this.enabled) {
            return
        }

        const root = coverageRootDir()
        const rawDir = coverageRawDir()
        const measuredAt = new Date().toISOString()

        try {
            const require = createRequire(__filename)
            // eslint-disable-next-line @typescript-eslint/no-require-imports
            const v8toIstanbul = require('v8-to-istanbul') as (
                filename: string,
                offset: number,
                wrapper: { source: string }
            ) => {
                load: () => Promise<void>
                applyCoverage: (functions: RawEntry['functions']) => void
                toIstanbul: () => Record<string, IstanbulFile>
            }
            // eslint-disable-next-line @typescript-eslint/no-require-imports
            const libCoverage = require('istanbul-lib-coverage') as {
                createCoverageMap: (data?: object) => CoverageMap
            }
            // eslint-disable-next-line @typescript-eslint/no-require-imports
            const libReport = require('istanbul-lib-report') as {
                createContext: (opts: object) => object
            }
            // eslint-disable-next-line @typescript-eslint/no-require-imports
            const reports = require('istanbul-reports') as {
                create: (name: string, opts?: object) => { execute: (ctx: object) => void }
            }

            const map = libCoverage.createCoverageMap({})
            const rawFiles = listRawFiles(rawDir)

            for (const file of rawFiles) {
                let parsed: RawFile
                try {
                    parsed = JSON.parse(fs.readFileSync(file, 'utf8')) as RawFile
                } catch {
                    continue
                }
                for (const entry of parsed.entries ?? []) {
                    if (!entry.source) {
                        continue
                    }
                    const filename = urlToReportPath(entry.url)
                    const converter = v8toIstanbul(filename, 0, { source: entry.source })
                    await converter.load()
                    converter.applyCoverage(entry.functions)
                    map.merge(converter.toIstanbul())
                }
            }

            const htmlDir = path.join(root, 'html')
            fs.mkdirSync(htmlDir, { recursive: true })

            const context = libReport.createContext({
                dir: htmlDir,
                defaultSummarizer: 'nested',
                coverageMap: map,
            })
            reports.create('html', { skipEmpty: false }).execute(context)
            reports.create('lcovonly', { file: 'lcov.info' }).execute(
                libReport.createContext({
                    dir: root,
                    coverageMap: map,
                })
            )
            reports.create('json-summary', { file: 'coverage-summary.json' }).execute(
                libReport.createContext({
                    dir: root,
                    coverageMap: map,
                })
            )

            const files = summarizeMap(map)
            const linesTotal = files.reduce((a, f) => a + f.lines_total, 0)
            const linesCovered = files.reduce((a, f) => a + f.lines_covered, 0)
            const pct =
                linesTotal === 0 ? 0 : Math.round((linesCovered / linesTotal) * 1000) / 10

            const status = files.length === 0 ? 'empty' : 'pass'

            const latest = {
                version: 1,
                kind: 'e2e-js-coverage',
                measured_at: measuredAt,
                status,
                summary: {
                    files: files.length,
                    lines_covered: linesCovered,
                    lines_total: linesTotal,
                    pct,
                    raw_dumps: rawFiles.length,
                },
                filter: {
                    include: process.env.E2E_COVERAGE_INCLUDE ?? '(default: /src/, /assets/, …)',
                    exclude:
                        process.env.E2E_COVERAGE_EXCLUDE ??
                        'node_modules,@vite,vite/client,…',
                },
                spec_args: this.specArgs,
                html_report: path.join('test-results', 'coverage', 'html', 'index.html'),
                lcov: path.join('test-results', 'coverage', 'lcov.info'),
                files: files.slice(0, 200),
                error: null as string | null,
            }

            fs.writeFileSync(
                path.join(root, 'latest.json'),
                JSON.stringify(latest, null, 2),
                'utf8'
            )
            fs.writeFileSync(
                path.join(root, 'latest.md'),
                renderLatestMd(latest),
                'utf8'
            )

            // eslint-disable-next-line no-console
            console.log(
                `\n[e2e-coverage] ${status} — ${pct}% lines (${linesCovered}/${linesTotal}) across ${files.length} files`
            )
            // eslint-disable-next-line no-console
            console.log(`[e2e-coverage] latest.json → ${path.join(root, 'latest.json')}`)
            // eslint-disable-next-line no-console
            console.log(`[e2e-coverage] HTML → ${path.join(htmlDir, 'index.html')}`)
        } catch (err) {
            const message = err instanceof Error ? err.message : String(err)
            const latest = {
                version: 1,
                kind: 'e2e-js-coverage',
                measured_at: measuredAt,
                status: 'error',
                summary: {
                    files: 0,
                    lines_covered: 0,
                    lines_total: 0,
                    pct: 0,
                    raw_dumps: 0,
                },
                filter: {},
                spec_args: this.specArgs,
                html_report: null,
                lcov: null,
                files: [],
                error: message,
            }
            fs.mkdirSync(root, { recursive: true })
            fs.writeFileSync(
                path.join(root, 'latest.json'),
                JSON.stringify(latest, null, 2),
                'utf8'
            )
            fs.writeFileSync(
                path.join(root, 'latest.md'),
                `# E2E JS coverage\n\n**status:** error\n\n\`\`\`\n${message}\n\`\`\`\n`,
                'utf8'
            )
            // eslint-disable-next-line no-console
            console.error(`[e2e-coverage] failed: ${message}`)
        }
    }
}

type IstanbulFile = {
    path: string
    statementMap: Record<string, { start: { line: number }; end: { line: number } }>
    s: Record<string, number>
}

type CoverageMap = {
    merge: (other: object) => void
    files: () => string[]
    fileCoverageFor: (file: string) => {
        path: string
        toSummary: () => { lines: { total: number; covered: number; pct: number } }
        getUncoveredLines: () => number[]
    }
}

function listRawFiles(rawDir: string): string[] {
    if (!fs.existsSync(rawDir)) {
        return []
    }
    return fs
        .readdirSync(rawDir)
        .filter((f) => f.endsWith('.json'))
        .map((f) => path.join(rawDir, f))
}

function urlToReportPath(url: string): string {
    try {
        const u = new URL(url)
        return u.pathname || url
    } catch {
        return url
    }
}

function summarizeMap(map: CoverageMap): FileSummary[] {
    return map
        .files()
        .map((file) => {
            const fc = map.fileCoverageFor(file)
            const lines = fc.toSummary().lines
            const uncovered = fc.getUncoveredLines?.() ?? []
            return {
                url: file,
                path: file,
                lines_total: lines.total,
                lines_covered: lines.covered,
                pct: Math.round(lines.pct * 10) / 10,
                uncovered_lines: uncovered.slice(0, 40),
            }
        })
        .sort((a, b) => a.pct - b.pct)
}

function renderLatestMd(latest: {
    status: string
    measured_at: string
    summary: { files: number; lines_covered: number; lines_total: number; pct: number }
    html_report: string | null
    files: FileSummary[]
}): string {
    const lines = [
        '# E2E JS coverage',
        '',
        `**status:** ${latest.status}`,
        `**measured_at:** ${latest.measured_at}`,
        `**lines:** ${latest.summary.pct}% (${latest.summary.lines_covered}/${latest.summary.lines_total}) across ${latest.summary.files} files`,
        '',
        latest.html_report ? `HTML: \`${latest.html_report}\`` : '',
        '',
        '## Lowest coverage files',
        '',
    ]
    for (const f of latest.files.slice(0, 30)) {
        lines.push(
            `- \`${f.path}\` — **${f.pct}%** (${f.lines_covered}/${f.lines_total})` +
                (f.uncovered_lines.length
                    ? ` uncovered: ${f.uncovered_lines.slice(0, 12).join(', ')}`
                    : '')
        )
    }
    lines.push('')
    return lines.filter((l) => l !== undefined).join('\n')
}

export default JsCoverageReporter
