import { type Page, expect } from '@playwright/test'
import { expectToast, AUTH_TOAST } from './auth'

/** Seeded doctor from UserSeeder (factory password). */
export function doctorCredentials() {
    return {
        user: process.env.E2E_DOCTOR_USER || 'doctor1@doctor.test',
        password: process.env.E2E_DOCTOR_PASSWORD || 'password',
    }
}

/**
 * Ended consultation owned by doctor1 for checkout UI (read-only / smoke / TV-203).
 * Seed: scripts/seed-ended-consultation.sh (wired in run.sh).
 */
export function checkoutConsultationId(): string {
    const id = process.env.E2E_CHECKOUT_CONSULTATION_ID
    if (!id) {
        throw new Error(
            'E2E_CHECKOUT_CONSULTATION_ID is required (ended consultation for doctor1@doctor.test)'
        )
    }
    return id
}

/**
 * Separate ended consultation for the mutating TV-205 flow (create + conclude).
 * Keeps smoke/TV-203 from racing a concluded checkout under parallel workers.
 */
export function checkoutFlowConsultationId(): string {
    const id =
        process.env.E2E_CHECKOUT_FLOW_CONSULTATION_ID ||
        process.env.E2E_CHECKOUT_CONSULTATION_ID
    if (!id) {
        throw new Error(
            'E2E_CHECKOUT_FLOW_CONSULTATION_ID is required (seed-ended-consultation.sh)'
        )
    }
    return id
}

/**
 * In-progress consultation (ended_at null) for doctor1 — TV-232 locked create action.
 * Seed: scripts/seed-open-consultation.sh (wired in run.sh).
 * Override with E2E_OPEN_CONSULTATION_ID.
 */
export function openConsultationId(): string {
    const id = process.env.E2E_OPEN_CONSULTATION_ID
    if (!id) {
        throw new Error(
            'E2E_OPEN_CONSULTATION_ID is required (open consultation for doctor1@doctor.test)'
        )
    }
    return id
}

export async function loginAsDoctor(page: Page) {
    const { user, password } = doctorCredentials()
    await page.goto('/login')
    await expect(page.getByText(/Seja bem-vindo/i)).toBeVisible()

    await page.locator('input[name="email"]').fill(user)
    await page.locator('#login-password').fill(password)

    await Promise.all([
        page.waitForResponse(
            r =>
                /\/users\/login\b/.test(r.url()) &&
                r.request().method() === 'POST' &&
                r.ok(),
            { timeout: 30_000 }
        ),
        page.locator('#login-submit').click(),
    ])

    await expectToast(page, AUTH_TOAST.loggedIn)
    await expect(page).toHaveURL(/\/dashboard/, { timeout: 20_000 })
}
