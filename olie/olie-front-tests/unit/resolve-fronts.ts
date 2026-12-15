import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const here = path.dirname(fileURLToPath(import.meta.url))
const suiteRoot = path.resolve(here, '..')

/**
 * Locate the company `olie-fronts` clone (sources only — tests stay in this private suite).
 *
 * Order:
 * 1. OLIE_FRONTS_ROOT
 * 2. Host-card: worktree/olie-fronts (suite at worktree/git/olie/olie-front-tests)
 * 3. Sibling under the same parent as `git/` (dev layouts)
 */
export function resolveOlieFrontsRoot(): string {
    const fromEnv = process.env.OLIE_FRONTS_ROOT?.trim()
    if (fromEnv) {
        const abs = path.resolve(fromEnv)
        if (fs.existsSync(path.join(abs, 'packages/management'))) {
            return abs
        }
        throw new Error(`OLIE_FRONTS_ROOT=${fromEnv} has no packages/management`)
    }

    const candidates = [
        // host-card: …/worktree/git/olie/olie-front-tests → …/worktree/olie-fronts
        path.resolve(suiteRoot, '../../../olie-fronts'),
        // …/git/olie/olie-front-tests → …/olie-fronts (rare)
        path.resolve(suiteRoot, '../../olie-fronts'),
        path.resolve(suiteRoot, '../../../olie/olie-fronts'),
    ]

    for (const c of candidates) {
        if (fs.existsSync(path.join(c, 'packages/management'))) {
            return c
        }
    }

    throw new Error(
        'olie-fronts not found. Set OLIE_FRONTS_ROOT to the company fronts clone ' +
            '(host-card: worktree/olie-fronts).'
    )
}

export function managementSrcRoot(): string {
    return path.join(resolveOlieFrontsRoot(), 'packages/management/src')
}

export { suiteRoot }
