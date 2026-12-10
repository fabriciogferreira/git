import { type Page, expect } from '@playwright/test'

export function e2eMeetRoom() {
    return process.env.E2E_MEET_ROOM || 'e2e-smoke'
}

/** Open the anonymous lobby. `/meet/:id` without a token shows the invalid consultation link. */
export async function openGuestMeetRoom(page: Page, room = e2eMeetRoom()) {
    await page.context().clearPermissions()
    const token = process.env.E2E_MEET_TOKEN || 'e2e-smoke'
    await page.goto(`/meet/${room}?token=${encodeURIComponent(token)}`)
    await expect(page.locator('#participant-name')).toBeVisible({ timeout: 45_000 })
    await expect(page.locator('#toggle-preview-video-button')).toBeVisible()
    await expect(page.locator('#toggle-preview-audio-button')).toBeVisible()
}
