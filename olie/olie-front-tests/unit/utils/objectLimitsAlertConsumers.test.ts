import { beforeEach, describe, expect, it, vi } from 'vitest'
import Swal, { fireCalls } from '../mocks/sweetalert2'

vi.mock('@locales/translation.js', () => ({
    t: (key: string, count?: number) => (count == null ? key : `${key}:${count}`),
}))

import { objectLimitsAlert } from '@olie/ui/src/utils/helper'

describe('objectLimitsAlert — automation still uses the one-argument call', () => {
    beforeEach(() => {
        fireCalls.length = 0
    })

    it('keeps the default title and does not leak titleKey into Swal', async () => {
        await objectLimitsAlert(['automations'])

        expect(fireCalls).toHaveLength(1)
        const config = fireCalls[0] as Record<string, unknown>
        expect(config.icon).toBe('warning')
        expect(String(config.html)).toContain('ui.alerts.object_limits.title:1')
        expect(String(config.html)).toContain('ui.alerts.object_limits.objects.automations')
        expect(config).not.toHaveProperty('titleKey')
        expect(Swal.fire).toBeTypeOf('function')
    })

    it('does nothing when the list is empty, same as before the funnel title option', async () => {
        const result = await objectLimitsAlert([])

        expect(result).toBeUndefined()
        expect(fireCalls).toHaveLength(0)
    })

    it('still spreads extra Swal options when the funnel form passes refused_title', async () => {
        await objectLimitsAlert(['project_funnels'], {
            titleKey: 'ui.alerts.object_limits.refused_title',
            showConfirmButton: true,
            confirmButtonText: 'stay',
        })

        const config = fireCalls[0] as Record<string, unknown>
        expect(String(config.html)).toContain('ui.alerts.object_limits.refused_title:1')
        expect(config.showConfirmButton).toBe(true)
        expect(config.confirmButtonText).toBe('stay')
        expect(config).not.toHaveProperty('titleKey')
    })
})
