import { beforeEach, describe, expect, it, vi } from 'vitest'

const apiCall = vi.hoisted(() => vi.fn())

vi.mock('@services/ApiService', () => ({
    ApiService: class {
        call(...args: unknown[]) {
            return apiCall(...args)
        }
    },
}))

import { FunnelService } from '@modules/funnel/services/FunnelService'

describe('FunnelService — automation picker keeps the frame-wide linked list', () => {
    const service = new FunnelService(true)

    beforeEach(() => {
        apiCall.mockReset()
    })

    it('getLinkedAttachments still hits all_linked and returns attachments the picker groups', async () => {
        apiCall.mockResolvedValueOnce({
            response: true,
            attachments: [{
                id: 4,
                name: 'brief.pdf',
                funnel: { id: 27, name: 'Vendas' },
            }],
        })

        const result = await service.getLinkedAttachments()

        expect(apiCall).toHaveBeenCalledWith('GET', '/funnel-attachments?all_linked=1')
        expect(Array.isArray(result.attachments)).toBe(true)
        expect(result.attachments[0].funnel).toEqual({ id: 27, name: 'Vendas' })
    })

    it('getAttachments lists one funnel through the current frame attachment route', async () => {
        apiCall.mockResolvedValueOnce({ response: true, attachments: [] })

        await service.getAttachments(27)

        expect(apiCall).toHaveBeenCalledWith('GET', '/funnel-attachments?project_funnel_id=27')
    })
})
