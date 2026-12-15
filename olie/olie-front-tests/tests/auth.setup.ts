import { test as setup } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'
import { loginAsE2EUser } from './helpers/auth'

/**
 * One shared-seed login for the chromium project.
 * Problema: cada teste reinjetava token + goto /; storageState corta esse bootstrap.
 */
// Writable bind mount in the e2e container (not /app/playwright — root-owned).
const AUTH_DIR = path.join(__dirname, '../test-results/.auth')
const AUTH_FILE = path.join(AUTH_DIR, 'user.json')

setup('authenticate shared seed', async ({ page }) => {
    fs.mkdirSync(AUTH_DIR, { recursive: true })
    await loginAsE2EUser(page)
    await page.context().storageState({ path: AUTH_FILE })
})
