import { beforeEach, describe, expect, it, vi } from 'vitest'

const apiCall = vi.hoisted(() => vi.fn())

vi.mock('@utils/api', () => ({
    default: {
        call: (...args: unknown[]) => apiCall(...args),
    },
}))

vi.mock('@olie/ui/src/utils/utilities', () => ({
    CheckRequestResponse: (data: unknown) => data,
}))

import {
    AddFunnelAttachment,
    CloneFunnel,
    DeleteFunnel,
    DeleteFunnelAttachment,
    EditLinkAttachment,
    GetAvailableSteps,
    GetBusinessAreas,
    GetProjectFunnel,
    GetProjectFunnels,
    GetProjectsByForecastDates,
    GetStepAttachments,
    ReorderFunnels,
    RestoreFunnel,
    SaveProjectFunnel,
} from '@modules/funnel/services/FunnelServices'

function ok(data: Record<string, unknown>) {
    return { data }
}

describe('GetProjectFunnels — other screens still receive the full list', () => {
    beforeEach(() => {
        apiCall.mockReset()
    })

    it('keeps the unpaginated consumer contract for onboarding, kanban, store and term lookup', async () => {
        apiCall.mockResolvedValueOnce(ok({
            response: true,
            project_funnels: [
                { id: 1, name: 'Vendas', project_term: { pt_br: {} } },
                { id: 2, name: 'Suporte' },
            ],
        }))

        const result = await GetProjectFunnels()

        expect(result.response).toBe(true)
        expect(result.project_funnels).toEqual([
            { id: 1, name: 'Vendas', project_term: { pt_br: {} } },
            { id: 2, name: 'Suporte' },
        ])
        expect(result.project_funnels).toHaveLength(2)
        expect(result.project_funnels.find((funnel: { id: number }) => funnel.id == 1)?.project_term).toEqual({ pt_br: {} })

        expect(apiCall).toHaveBeenCalledTimes(1)
        expect(apiCall).toHaveBeenCalledWith('get', '/get-project-funnels')
    })

    it('forwards the funnel list filters the index already sends', async () => {
        apiCall.mockResolvedValueOnce(ok({
            response: true,
            project_funnels: [{ id: 9, name: 'Arquivado', deleted: true }],
        }))

        const result = await GetProjectFunnels(
            '?filter[name]=Arquivado&filter[business_area.id]=3&filter[trashed]=with',
        )

        expect(result.project_funnels).toEqual([{ id: 9, name: 'Arquivado', deleted: true }])
        expect(apiCall).toHaveBeenCalledWith(
            'get',
            '/get-project-funnels?filter[name]=Arquivado&filter[business_area.id]=3&filter[trashed]=with',
        )
    })

    it('returns an empty project_funnels array so onboarding and kanban can count zero', async () => {
        apiCall.mockResolvedValueOnce(ok({
            response: true,
            project_funnels: [],
        }))

        const result = await GetProjectFunnels()

        expect(result.response).toBe(true)
        expect(result.project_funnels).toEqual([])
        expect(result.project_funnels.length).toBe(0)
    })

    it('returns the failed first page so callers that check response.response still see the error', async () => {
        apiCall.mockResolvedValueOnce(ok({
            response: false,
            message: 'permission_required',
        }))

        const result = await GetProjectFunnels()

        expect(result).toEqual({
            response: false,
            message: 'permission_required',
        })
        expect(apiCall).toHaveBeenCalledTimes(1)
    })
})

describe('GetProjectFunnel — kanban, edit and fast-link still read the old payload', () => {
    beforeEach(() => {
        apiCall.mockReset()
    })

    it('fast-link still gets project_funnel.steps from a single-id load', async () => {
        apiCall.mockResolvedValueOnce(ok({
            response: true,
            project_funnel: {
                id: 27,
                steps: [{ id: 9, name: 'Triagem' }],
            },
        }))

        const result = await GetProjectFunnel(27)

        expect(apiCall).toHaveBeenCalledWith('post', '/get-project-funnels', {
            project_funnel_id: 27,
            include_automations: false,
            with_trashed_relations: undefined,
        })
        expect(result.project_funnel.steps).toEqual([{ id: 9, name: 'Triagem' }])
    })

    it('kanban still asks for automations and still receives funnel_view_configs', async () => {
        apiCall.mockResolvedValueOnce(ok({
            response: true,
            project_funnel: { id: 27, name: 'Vendas' },
            funnel_view_configs: [{ key: 'card_fields', value: ['name'] }],
        }))

        const result = await GetProjectFunnel(27, true)

        expect(apiCall).toHaveBeenCalledWith('post', '/get-project-funnels', {
            project_funnel_id: 27,
            include_automations: true,
            with_trashed_relations: undefined,
        })
        expect(result.project_funnel).toEqual({ id: 27, name: 'Vendas' })
        expect(result.funnel_view_configs).toEqual([{ key: 'card_fields', value: ['name'] }])
    })

    it('edit still asks for automations and trashed relations together', async () => {
        apiCall.mockResolvedValueOnce(ok({
            response: true,
            project_funnel: { id: 27, tags: [{ id: 4, deleted_at: '2026-01-01' }] },
        }))

        const result = await GetProjectFunnel(27, true, true)

        expect(apiCall).toHaveBeenCalledWith('post', '/get-project-funnels', {
            project_funnel_id: 27,
            include_automations: true,
            with_trashed_relations: true,
        })
        expect(result.project_funnel.tags[0].deleted_at).toBe('2026-01-01')
    })
})

describe('list archive, restore and reorder still match ProjectFunnelIndex', () => {
    beforeEach(() => {
        apiCall.mockReset()
        apiCall.mockResolvedValue(ok({ response: true }))
    })

    it('archives with the id the confirm action still passes as the only argument', async () => {
        await DeleteFunnel(12)

        expect(apiCall).toHaveBeenCalledWith('post', '/delete-funnel', { project_funnel_id: 12 })
    })

    it('restores with the same single id the list already uses', async () => {
        await RestoreFunnel(12)

        expect(apiCall).toHaveBeenCalledWith('post', '/restore-funnel', { project_funnel_id: 12 })
    })

    it('reorders with the id array the row drag already builds', async () => {
        await ReorderFunnels([3, 1, 8])

        expect(apiCall).toHaveBeenCalledWith('post', '/project-funnels/reorder', {
            project_funnel_ids: [3, 1, 8],
        })
    })
})

describe('attachment helpers used by the funnel form still talk to /funnel-attachments', () => {
    beforeEach(() => {
        apiCall.mockReset()
        apiCall.mockResolvedValue(ok({ response: true, attachment: { id: 5 } }))
    })

    it('uploads the file payload the modal already builds', async () => {
        const file = new File(['pdf'], 'brief.pdf', { type: 'application/pdf' })

        await AddFunnelAttachment({ type: 'file', file })

        expect(apiCall.mock.calls[0][0]).toBe('post')
        expect(apiCall.mock.calls[0][1]).toBe('/funnel-attachments')
        expect(apiCall.mock.calls[0][2]).toBeInstanceOf(FormData)
    })

    it('edits a link without dropping name and url', async () => {
        await EditLinkAttachment({ id: 5, name: 'Spec', url: 'https://example.com/spec' })

        expect(apiCall).toHaveBeenCalledWith('put', '/funnel-attachments/5', {
            id: 5,
            name: 'Spec',
            url: 'https://example.com/spec',
        })
    })

    it('deletes with the attachment id', async () => {
        await DeleteFunnelAttachment(5)

        expect(apiCall).toHaveBeenCalledWith('delete', '/funnel-attachments/5')
    })
})

describe('SaveProjectFunnel still returns the payload the form reads after save', () => {
    beforeEach(() => {
        apiCall.mockReset()
    })

    it('unwraps axios data and keeps project_funnel.id for queued attachments', async () => {
        apiCall.mockResolvedValueOnce(ok({
            response: true,
            project_funnel: { id: 50, name: 'Vendas', steps: [{ id: 100, name: 'Entrada' }] },
        }))

        const payload = {
            id: null,
            name: 'Vendas',
            prefix: 'VEN',
            condition: 'active',
            steps: [{ name: 'Entrada' }],
        }
        const result = await SaveProjectFunnel(payload)

        expect(apiCall).toHaveBeenCalledWith('post', '/project-funnel', payload)
        expect(result.response).toBe(true)
        expect(result.project_funnel.id).toBe(50)
    })
})

describe('unchanged FunnelServices exports keep the routes other modules already call', () => {
    beforeEach(() => {
        apiCall.mockReset()
        apiCall.mockResolvedValue(ok({ response: true, funnels: [], attachments: [] }))
    })

    it('GetAvailableSteps still serves automation, goals, restrictions and the assistant modal', async () => {
        await GetAvailableSteps()
        expect(apiCall).toHaveBeenCalledWith('get', '/get-available-steps')
    })

    it('GetBusinessAreas still serves the frame funnel screens', async () => {
        await GetBusinessAreas()
        expect(apiCall).toHaveBeenCalledWith('get', '/business-areas')
    })

    it('GetStepAttachments still serves the automation content picker', async () => {
        await GetStepAttachments(true)
        expect(apiCall).toHaveBeenCalledWith('get', '/get-step-attachments?only_linked=1')
    })

    it('CloneFunnel still posts the payload FunnelCloneModal already sends', async () => {
        await CloneFunnel(27, 'Copia', { copy_automations: true })
        expect(apiCall).toHaveBeenCalledWith('post', '/clone-funnel', {
            project_funnel_id: 27,
            name: 'Copia',
            copy_automations: true,
        })
    })

    it('GetProjectsByForecastDates still posts the calendar payload', async () => {
        await GetProjectsByForecastDates(['2026-12-19'], 27, { assigned: true })
        expect(apiCall).toHaveBeenCalledWith('post', '/get-projects-by-forecast-dates', {
            dates: ['2026-12-19'],
            project_funnel_id: 27,
            filters: { assigned: true },
        })
    })
})
