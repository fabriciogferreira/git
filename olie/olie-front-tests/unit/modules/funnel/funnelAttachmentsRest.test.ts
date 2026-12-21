import { describe, expect, it, vi } from 'vitest'
import {
    attachmentsWithServerId,
    funnelAttachmentCollectionPath,
    funnelAttachmentPath,
    shouldQueueFunnelAttachment,
    uploadQueuedFunnelAttachments,
} from '@modules/funnel/services/funnelAttachmentsRest'

describe('funnel attachment REST paths', () => {
    it('builds the nested collection and item routes', () => {
        expect(funnelAttachmentCollectionPath(27)).toBe('/project-funnels/27/attachments')
        expect(funnelAttachmentPath(27, 9)).toBe('/project-funnels/27/attachments/9')
    })

    it('queues attachments only while the funnel has no id', () => {
        expect(shouldQueueFunnelAttachment(null)).toBe(true)
        expect(shouldQueueFunnelAttachment(undefined)).toBe(true)
        expect(shouldQueueFunnelAttachment(27)).toBe(false)
    })

    it('keeps only attachments that already have a server id for the current save payload', () => {
        expect(
            attachmentsWithServerId([
                { id: 4, name: 'brief.pdf' },
                { name: 'queued.pdf' },
                { id: null, name: 'local-url' },
            ]),
        ).toEqual([{ id: 4, name: 'brief.pdf' }])
    })
})

describe('uploadQueuedFunnelAttachments', () => {
    it('posts each queued file and url to the nested collection after the funnel exists', async () => {
        const file = new File(['pdf'], 'brief.pdf', { type: 'application/pdf' })
        const upload = vi.fn(async (_funnelId: number, data: Record<string, unknown>) => ({
            attachment: {
                id: data.type === 'file' ? 11 : 12,
                name: data.type === 'file' ? 'brief.pdf' : data.name,
            },
        }))

        const uploaded = await uploadQueuedFunnelAttachments(
            27,
            [
                { key: 'local-file', type: 'file', file },
                { key: 'local-url', type: 'url', name: 'Spec', url: 'https://example.com/spec' },
            ],
            upload,
        )

        expect(upload).toHaveBeenNthCalledWith(1, 27, { type: 'file', file })
        expect(upload).toHaveBeenNthCalledWith(2, 27, {
            type: 'url',
            name: 'Spec',
            url: 'https://example.com/spec',
        })
        expect(uploaded).toEqual([
            { key: 'local-file', attachment: { id: 11, name: 'brief.pdf' } },
            { key: 'local-url', attachment: { id: 12, name: 'Spec' } },
        ])
    })

    it('stops on the first upload failure and leaves later items unsent', async () => {
        const upload = vi
            .fn()
            .mockRejectedValueOnce(new Error('upload failed'))

        await expect(
            uploadQueuedFunnelAttachments(
                27,
                [
                    { key: 'a', type: 'url', name: 'A', url: 'https://example.com/a' },
                    { key: 'b', type: 'url', name: 'B', url: 'https://example.com/b' },
                ],
                upload,
            ),
        ).rejects.toThrow('upload failed')

        expect(upload).toHaveBeenCalledTimes(1)
    })
})
