import { beforeEach, describe, expect, it, vi } from 'vitest'

const apiCall = vi.hoisted(() => vi.fn())

vi.mock('@services/ApiService', () => ({
    ApiService: class {
        call(...args: unknown[]) {
            return apiCall(...args)
        }
    },
}))

import { StepAssistantService } from '@modules/funnel/services/StepAssistantService'

describe('StepAssistantService — operational consumers keep the old routes', () => {
    const service = new StepAssistantService(true)

    beforeEach(() => {
        apiCall.mockReset()
        apiCall.mockResolvedValue({ response: true, data: [] })
    })

    it('frame AI tab still lists with all(queryString) and reads response.data', async () => {
        apiCall.mockResolvedValueOnce({
            response: true,
            data: [{ id: 'asst-1', name: 'Resumo' }],
        })

        const response = await service.all('?filter[name]=Resumo&filter[active]=1')

        expect(apiCall).toHaveBeenCalledWith('GET', 'step-assistants?filter[name]=Resumo&filter[active]=1')
        expect(response.data).toEqual([{ id: 'asst-1', name: 'Resumo' }])
    })

    it('automation execute-manually action still loads with all() and all(query)', async () => {
        await service.all()
        await service.all('?filter[id]=asst-1')

        expect(apiCall.mock.calls[0]).toEqual(['GET', 'step-assistants'])
        expect(apiCall.mock.calls[1]).toEqual(['GET', 'step-assistants?filter[id]=asst-1'])
    })

    it('logs modal still calls getExecutionLogs(stepId, query) and reads response.data', async () => {
        apiCall.mockResolvedValueOnce({
            response: true,
            data: [{ id: 1, status: 'success' }],
        })

        const response = await service.getExecutionLogs(9, '?filter[status]=success')

        expect(apiCall).toHaveBeenCalledWith('GET', 'steps/9/assistants/execution-logs?filter[status]=success')
        expect(response.data).toEqual([{ id: 1, status: 'success' }])
    })

    it('kanban manual execution still posts project_id to the operational route', async () => {
        apiCall.mockResolvedValueOnce({ response: true })

        const response = await service.executeManually({ project_id: 'proj-1' }, 'asst-1')

        expect(apiCall).toHaveBeenCalledWith(
            'POST',
            'step-assistants/asst-1/execute-manually',
            { project_id: 'proj-1' },
        )
        expect(response.response).toBe(true)
    })
})

describe('StepAssistantService — nested CRUD the shared modal uses on both screens', () => {
    const service = new StepAssistantService(true)

    beforeEach(() => {
        apiCall.mockReset()
        apiCall.mockResolvedValue({ response: true, assistant: { id: 'asst-2' } })
    })

    it('creates on the nested collection and strips the immutable step id from the body', async () => {
        await service.create(27, 9, {
            id: 'draft',
            name: 'Resumo',
            active: true,
            funnel_step_id: 9,
            ai_agent_id: 'agent-1',
            prompt: 'Resuma',
            execute_on: 'moved',
            result_as_media: true,
            result_as_dynamic_form: {},
            manual_execution_enabled: false,
            created_at: '2026-01-01',
            updated_at: '2026-01-01',
            deleted_at: null,
        })

        expect(apiCall.mock.calls[0][0]).toBe('POST')
        expect(apiCall.mock.calls[0][1]).toBe('/project-funnels/27/steps/9/assistants')
        expect(apiCall.mock.calls[0][2]).toEqual({
            name: 'Resumo',
            active: true,
            ai_agent_id: 'agent-1',
            prompt: 'Resuma',
            execute_on: 'moved',
            result_as_media: true,
            result_as_dynamic_form: {},
            manual_execution_enabled: false,
        })
        expect(apiCall.mock.calls[0][2]).not.toHaveProperty('funnel_step_id')
    })

    it('updates and deletes on the nested item route the frame modal also resolves', async () => {
        await service.update(36, 12, 'asst-1', {
            id: 'asst-1',
            name: 'Resumo',
            active: false,
            funnel_step_id: 12,
            ai_agent_id: 'agent-1',
            prompt: 'Resuma',
            execute_on: 'manual',
            result_as_media: false,
            result_as_dynamic_form: {},
            manual_execution_enabled: true,
            created_at: '2026-01-01',
            updated_at: '2026-01-01',
            deleted_at: null,
        })
        await service.delete(36, 12, 'asst-1')

        expect(apiCall.mock.calls[0][0]).toBe('PATCH')
        expect(apiCall.mock.calls[0][1]).toBe('/project-funnels/36/steps/12/assistants/asst-1')
        expect(apiCall.mock.calls[1]).toEqual(['DELETE', '/project-funnels/36/steps/12/assistants/asst-1'])
    })
})
