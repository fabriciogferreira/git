import { test, expect } from '@playwright/test'
import {
    joinMeetingButton,
    joinMeetingInsideConsultationId,
    joinMeetingOutsideConsultationId,
    openConsultationView,
} from './helpers/join-meeting'
import { expectReadableContrast, setResolvedTheme } from './helpers/theme'

/** Visible CTA copy on the join button (includes "da consulta"). */
const JOIN_CTA = /Chamada de vídeo(?: da consulta)? disponível/i

/**
 * TV-201 — join call at the five-minute boundary.
 * Seed: `scripts/seed-join-meeting-window.sh` (wired in run.sh).
 *
 * Join opens a popup to NEXT_PUBLIC_MEET_URL with pathname
 * `/consultation/{id}?token=` (not same-tab `/meet/`).
 */
test.describe('TV-201 join meeting window', () => {
    test.describe.configure({ timeout: 120_000 })

    test('shows join button and issues meeting-token at the five-minute boundary', async ({
        page,
        context,
    }) => {
        const consultationId = joinMeetingInsideConsultationId()
        await openConsultationView(page, consultationId)

        const button = joinMeetingButton(page, consultationId)
        await expect(button).toBeVisible({ timeout: 20_000 })
        await expect(button).toContainText(JOIN_CTA)

        // Stub meet host — card NEXT_PUBLIC_MEET_URL often points at a down
        // localhost:3001; we only need the navigated /consultation/{id}?token=.
        await context.route(/\/consultation\//, async route => {
            await route.fulfill({
                status: 200,
                contentType: 'text/html',
                body: '<!doctype html><title>e2e-meet</title>',
            })
        })

        const tokenResponsePromise = page.waitForResponse(
            r =>
                new RegExp(`/consultations/${consultationId}/meeting-token\\b`).test(
                    r.url()
                ) &&
                r.request().method() === 'POST',
            { timeout: 30_000 }
        )
        const popupPromise = context.waitForEvent('page', { timeout: 30_000 })

        await button.click()
        const tokenResponse = await tokenResponsePromise
        expect(
            tokenResponse.ok(),
            `meeting-token status ${tokenResponse.status()}`
        ).toBeTruthy()

        const meetingPage = await popupPromise
        await meetingPage.waitForURL(
            new RegExp(`/consultation/${consultationId}`),
            { timeout: 20_000 }
        )
        expect(meetingPage.url()).toMatch(/token=/)
        // Origin stays on consultation view; meet loads in the popup.
        await expect(page).toHaveURL(
            new RegExp(`/dashboard/consultations/view/${consultationId}`)
        )
    })

    test('hides join button before the five-minute window opens', async ({ page }) => {
        const consultationId = joinMeetingOutsideConsultationId()
        await openConsultationView(page, consultationId)

        await expect(joinMeetingButton(page, consultationId)).toHaveCount(0)
        await expect(page.getByText(JOIN_CTA)).toHaveCount(0)
    })

    for (const theme of ['light', 'dark'] as const) {
        test(`join screen contrast is readable in ${theme} theme`, async ({ page }) => {
            const consultationId = joinMeetingInsideConsultationId()
            await openConsultationView(page, consultationId)

            const button = joinMeetingButton(page, consultationId)
            await expect(button).toBeVisible({ timeout: 20_000 })
            await setResolvedTheme(page, theme)

            // Body/section copy on the view (AA normal text 4.5:1).
            await expectReadableContrast(
                page.getByRole('heading', { name: /Exame ocular/i }),
                `${theme} exame ocular heading`
            )

            // Primary CTA uses design-system tokens; WCAG UI component floor is 3:1.
            await expectReadableContrast(
                button.getByText(JOIN_CTA),
                `${theme} join meeting CTA`,
                3
            )
        })
    }
})
