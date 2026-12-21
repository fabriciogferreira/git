import { describe, expect, it } from 'vitest'
import {
    accessReplacePayload,
    frameMaxLimitAlertObjects,
    funnelHeaderPayload,
    isFrameMaxLimitError,
    restrictionWritePayload,
    saveProjectFunnelRest,
    scalarStepPayload,
    templateProjectsPayload,
} from '@modules/funnel/services/funnelSaveRest'

type Call = { method: string, path: string, body?: unknown }

function fakeClient(handler: (call: Call) => unknown) {
    const calls: Call[] = []

    return {
        calls,
        async request(method: string, path: string, body?: unknown) {
            const call = { method, path, body }
            calls.push(call)
            return handler(call)
        },
    }
}

function createGraph() {
    return {
        id: null,
        name: 'Vendas',
        prefix: 'VEN',
        condition: 'active',
        allow_multi_step: false,
        show_cost_info: true,
        allow_execution: true,
        project_term: null,
        business_area: { id: 3, name: 'Comercial' },
        form: { id: 8, title: 'Briefing' },
        tags: [{ name: 'Urgente', color: '#ff8d92', funnel_step_blockings: [] }],
        funnel_status: [{ name: 'Ganho', color: '#50cd89', is_conclusive: true, funnel_step_blockings: [] }],
        access: [{
            id: 'user-1',
            index_all: true,
            index_assigned: true,
            index_created: true,
            step_change: true,
        }],
        template_projects: [{ id: 'tmpl-1' }],
        attachments: [],
        steps: [{
            name: 'Entrada',
            help_text: '',
            sensation_amount: 0,
            allow_execution: true,
            form: { id: 9, title: 'Lead' },
            sort_config: null,
            show_customer_form: false,
            show_contact_form: false,
            hide_customer_form_when_linked: false,
            hide_contact_form_when_linked: false,
            step_forward: { name: 'Saida' },
            step_backward: null,
            checklists: [{ name: 'Ligar', info: '', required: true, order: 1 }],
            attachments: [{ id: 21 }],
            assistants: [{
                name: 'Resumo',
                active: true,
                ai_agent_id: 'agent-1',
                prompt: 'Resuma',
                execute_on: 'moved',
                result_as_media: true,
            }],
            restrictions: [{
                type: 'new',
                name: 'Precisa da saida',
                direction: 'forward',
                restriction_type: 'step',
                target_step_id: 'Saida',
            }],
        }, {
            name: 'Saida',
            sensation_amount: 0,
            checklists: [],
            attachments: [],
            assistants: [],
            restrictions: [],
        }],
    }
}

function createHandler(call: Call) {
    if (call.method === 'POST' && call.path === '/project-funnels') {
        const steps = (call.body as { steps: Array<{ name: string }> }).steps
        return {
            response: true,
            project_funnel: {
                id: 50,
                name: 'Vendas',
                condition: 'active',
                steps: steps.map((step, index) => ({ id: 100 + index, name: step.name })),
            },
        }
    }

    if (call.method === 'POST' && call.path === '/project-funnels/50/tags') {
        return { response: true, funnel_tag: { id: 7, name: 'Urgente' } }
    }

    if (call.method === 'POST' && call.path === '/project-funnels/50/statuses') {
        return { response: true, funnel_status: { id: 8, name: 'Ganho' } }
    }

    if (call.method === 'POST' && call.path.endsWith('/checklists')) {
        return { response: true, checklist: { id: 31, name: 'Ligar' } }
    }

    if (call.method === 'POST' && call.path.endsWith('/assistants')) {
        return { response: true, assistant: { id: 'asst-1' } }
    }

    if (call.method === 'POST' && call.path.endsWith('/restrictions')) {
        return { response: true, step_restriction: { id: 41 } }
    }

    if (call.method === 'PATCH' && call.path.includes('/steps/')) {
        return { response: true, funnel_step: { id: Number(call.path.split('/').pop()) } }
    }

    return { response: true }
}

describe('funnel save REST payloads', () => {
    it('maps nested form objects to REST header ids', () => {
        expect(funnelHeaderPayload(createGraph())).toMatchObject({
            name: 'Vendas',
            prefix: 'VEN',
            business_area_id: 3,
            form_id: 8,
        })
    })

    it('keeps only scalar step fields and maps step form_id', () => {
        expect(scalarStepPayload(createGraph().steps[0], 1)).toMatchObject({
            name: 'Entrada',
            order: 1,
            form_id: 9,
        })
        expect(scalarStepPayload(createGraph().steps[0], 1)).not.toHaveProperty('checklists')
        expect(scalarStepPayload(createGraph().steps[0], 1)).not.toHaveProperty('step_forward')
    })

    it('builds access and template replace payloads from the form graph', () => {
        expect(accessReplacePayload(createGraph().access)).toEqual({
            access: [{
                id: 'user-1',
                index_all: true,
                index_assigned: true,
                index_created: true,
                step_change: true,
            }],
        })
        expect(templateProjectsPayload(createGraph().template_projects)).toEqual({
            template_projects: [{ id: 'tmpl-1' }],
        })
    })

    it('strips restriction pending flags before the nested write', () => {
        expect(restrictionWritePayload({
            id: 4,
            type: 'edited',
            _original: '{}',
            name: 'Filtro',
            direction: 'forward',
            restriction_type: 'filter',
            filter_objects: [{ field: 'name', operator: 'equals', value: 'x' }],
        })).toEqual({
            name: 'Filtro',
            direction: 'forward',
            restriction_type: 'filter',
            filter_objects: [{ field: 'name', operator: 'equals', value: 'x' }],
        })
    })
})

describe('FrameMaxLimit 402', () => {
    it('detects the REST limit refusal and maps it to the legacy alert keys', () => {
        const error = {
            response: false,
            message: 'project_funnel_max_limit_exceeded',
            object_type: 'project_funnel',
            limit: 1,
            usage: 1,
        }

        expect(isFrameMaxLimitError(error)).toBe(true)
        expect(frameMaxLimitAlertObjects(error)).toEqual(['project_funnel'])
        expect(isFrameMaxLimitError({ message: 'validation_errors' })).toBe(false)
    })
})

describe('saveProjectFunnelRest', () => {
    it('creates the funnel on REST routes in the planned order and never posts the legacy save', async () => {
        const client = fakeClient(createHandler)

        const result = await saveProjectFunnelRest(createGraph(), null, client)

        expect(result.project_funnel.id).toBe(50)
        expect(client.calls[0]).toMatchObject({ method: 'POST', path: '/project-funnels' })
        expect(client.calls.map(call => `${call.method} ${call.path}`)).toEqual(expect.arrayContaining([
            'POST /project-funnels',
            'POST /project-funnels/50/tags',
            'POST /project-funnels/50/statuses',
            'POST /project-funnels/50/steps/100/checklists',
            'POST /project-funnels/50/steps/100/attachments',
            'POST /project-funnels/50/steps/100/assistants',
            'PATCH /project-funnels/50/steps/100',
            'POST /project-funnels/50/steps/100/restrictions',
            'PUT /project-funnels/50/access',
            'PUT /project-funnels/50/template-projects',
        ]))
        expect(client.calls.some(call => call.path === '/project-funnel')).toBe(false)

        const restrictionCall = client.calls.find(call => call.path.endsWith('/restrictions'))
        expect(restrictionCall?.body).toMatchObject({
            restriction_type: 'step',
            target_step_id: 101,
        })

        const linkCall = client.calls.find(call => call.method === 'PATCH' && call.path === '/project-funnels/50/steps/100')
        expect(linkCall?.body).toMatchObject({ step_forward_id: 101 })
    })

    it('edits with explicit deletes, restore and omitted-step removal', async () => {
        const original = {
            id: 27,
            name: 'Prospeccao',
            prefix: 'PRO',
            tags: [
                { id: 1, name: 'Antiga', color: '#111111', deleted_at: '2026-01-01', funnel_step_blockings: [] },
                { id: 2, name: 'Manter', color: '#222222', funnel_step_blockings: [{ id: 90, funnel_step_id: 10 }] },
            ],
            funnel_status: [],
            access: [],
            template_projects: [],
            steps: [{
                id: 10,
                name: 'Entrada',
                step_forward_id: 11,
                step_forward: { id: 11, name: 'Saida' },
                checklists: [{ id: 5, name: 'Antigo', required: false, order: 1 }],
                attachments: [{ id: 21 }, { id: 22 }],
                assistants: [{ id: 'old-asst', name: 'Velho' }],
                restrictions: [{ id: 6, name: 'Apagar', direction: 'forward', restriction_type: 'step', target_step_id: 11 }],
            }, {
                id: 11,
                name: 'Saida',
                checklists: [],
                attachments: [],
                assistants: [],
                restrictions: [],
            }],
        }

        const graph = {
            ...original,
            name: 'Prospeccao 2',
            tags: [
                { id: 1, name: 'Antiga', color: '#111111', deleted_at: '2026-01-01', action: 'restore', funnel_step_blockings: [] },
                { id: 2, name: 'Manter', color: '#222222', funnel_step_blockings: [] },
            ],
            steps: [{
                id: 10,
                name: 'Entrada',
                step_forward_id: 11,
                step_forward: { id: 11, name: 'Saida' },
                checklists: [],
                attachments: [{ id: 21 }],
                assistants: [],
                restrictions: [{
                    id: 6,
                    type: 'to_delete',
                    name: 'Apagar',
                    direction: 'forward',
                    restriction_type: 'step',
                    target_step_id: 11,
                }],
            }],
        }

        const client = fakeClient((call) => {
            if (call.method === 'PATCH' && call.path === '/project-funnels/27') {
                return { response: true, project_funnel: { id: 27, name: 'Prospeccao 2', condition: 'active' } }
            }

            return { response: true }
        })

        await saveProjectFunnelRest(graph, original, client)

        const sequence = client.calls.map(call => `${call.method} ${call.path}`)
        expect(sequence[0]).toBe('PATCH /project-funnels/27')
        expect(sequence).toEqual(expect.arrayContaining([
            'DELETE /project-funnels/27/steps/11?force=1&allow_last=1',
            'POST /project-funnels/27/tags/1/restore',
            'DELETE /project-funnels/27/steps/10/checklists/5',
            'DELETE /project-funnels/27/steps/10/attachments/22',
            'DELETE /project-funnels/27/steps/10/assistants/old-asst',
            'DELETE /project-funnels/27/steps/10/restrictions/6',
            'DELETE /project-funnels/27/tags/2/step-blockings/90',
        ]))
        expect(sequence.some(path => path.includes('/project-funnel') && !path.includes('/project-funnels'))).toBe(false)

        const unlinkIndex = client.calls.findIndex(call =>
            call.method === 'PATCH'
            && call.path === '/project-funnels/27/steps/10'
            && (call.body as { step_forward_id?: number | null })?.step_forward_id === null,
        )
        const omittedDeleteIndex = sequence.indexOf('DELETE /project-funnels/27/steps/11?force=1&allow_last=1')
        expect(unlinkIndex).toBeGreaterThanOrEqual(0)
        expect(omittedDeleteIndex).toBeGreaterThan(unlinkIndex)
    })

    it('stops on the first failing nested request and keeps the funnel id for reload', async () => {
        const client = fakeClient((call) => {
            if (call.method === 'POST' && call.path === '/project-funnels') {
                return createHandler(call)
            }

            if (call.method === 'POST' && call.path === '/project-funnels/50/tags') {
                return {
                    response: false,
                    message: 'validation_errors',
                    error: 'tag invalida',
                }
            }

            return createHandler(call)
        })

        await expect(saveProjectFunnelRest(createGraph(), null, client)).rejects.toMatchObject({
            message: 'validation_errors',
            savedFunnelId: 50,
        })

        expect(client.calls.some(call => call.path === '/project-funnels/50/statuses')).toBe(false)
    })

    it('refuses to create a funnel with no steps before posting REST', async () => {
        const client = fakeClient(createHandler)
        const graph = createGraph()
        graph.steps = []

        await expect(saveProjectFunnelRest(graph, null, client)).rejects.toMatchObject({
            message: 'funnel_needs_step',
        })
        expect(client.calls).toEqual([])
    })

    it('persists step automations, including delete_requested, through /automations', async () => {
        const original = {
            id: 27,
            name: 'Prospeccao',
            prefix: 'PRO',
            tags: [],
            funnel_status: [],
            access: [],
            template_projects: [],
            steps: [{
                id: 10,
                name: 'Entrada',
                checklists: [],
                attachments: [],
                assistants: [],
                restrictions: [],
                automation: [
                    { id: 501, title: 'Antiga', active: true, components: [{ type: 'trigger' }] },
                    { id: 502, title: 'Apagar', active: true, components: [{ type: 'trigger' }] },
                ],
            }],
        }
        const graph = {
            ...original,
            steps: [{
                ...original.steps[0],
                automation: [
                    { id: 501, title: 'Antiga editada', active: true, components: [{ type: 'trigger' }] },
                    { id: 502, title: 'Apagar', active: true, delete_requested: true, components: [{ type: 'trigger' }] },
                    { title: 'Nova', active: true, components: [{ type: 'trigger' }] },
                ],
            }],
        }

        const client = fakeClient((call) => {
            if (call.method === 'PATCH' && call.path === '/project-funnels/27') {
                return { response: true, project_funnel: { id: 27, name: 'Prospeccao', condition: 'active' } }
            }
            if (call.method === 'POST' && call.path === '/automations') {
                return { response: true, automation: { id: 503 } }
            }
            return { response: true }
        })

        await saveProjectFunnelRest(graph, original, client)

        const sequence = client.calls.map(call => `${call.method} ${call.path}`)
        expect(sequence).toEqual(expect.arrayContaining([
            'PUT /automations/501',
            'DELETE /automations/502',
            'POST /automations',
        ]))
        expect(client.calls.some(call => call.method === 'DELETE' && call.path === '/automations/501')).toBe(false)
    })

    it('force-deletes omitted tags and keeps archived tags that stay on the list', async () => {
        const original = {
            id: 27,
            name: 'Prospeccao',
            prefix: 'PRO',
            tags: [
                { id: 1, name: 'Arquivada', color: '#111111', deleted_at: '2026-01-01', funnel_step_blockings: [] },
                { id: 2, name: 'Apagar de vez', color: '#222222', deleted_at: '2026-01-02', funnel_step_blockings: [] },
            ],
            funnel_status: [],
            access: [],
            template_projects: [],
            steps: [{ id: 10, name: 'Entrada', checklists: [], attachments: [], assistants: [], restrictions: [] }],
        }
        const graph = {
            ...original,
            tags: [
                { id: 1, name: 'Arquivada', color: '#111111', deleted_at: '2026-01-01', funnel_step_blockings: [] },
            ],
        }
        const client = fakeClient((call) => {
            if (call.method === 'PATCH' && call.path === '/project-funnels/27') {
                return { response: true, project_funnel: { id: 27, name: 'Prospeccao', condition: 'active' } }
            }
            return { response: true }
        })

        await saveProjectFunnelRest(graph, original, client)

        const sequence = client.calls.map(call => `${call.method} ${call.path}`)
        expect(sequence).toContain('DELETE /project-funnels/27/tags/2?force=1')
        expect(sequence).not.toContain('DELETE /project-funnels/27/tags/1')
        expect(sequence).not.toContain('DELETE /project-funnels/27/tags/1?force=1')
    })

    it('persists a tag blocking that points at a step of another funnel', async () => {
        const original = {
            id: 27,
            name: 'Prospeccao',
            prefix: 'PRO',
            tags: [{
                id: 2,
                name: 'Manter',
                color: '#222222',
                funnel_step_blockings: [{ id: 90, funnel_step_id: 999 }],
            }],
            funnel_status: [],
            access: [],
            template_projects: [],
            steps: [{ id: 10, name: 'Entrada', checklists: [], attachments: [], assistants: [], restrictions: [] }],
        }
        const graph = {
            ...original,
            tags: [{
                id: 2,
                name: 'Manter',
                color: '#222222',
                funnel_step_blockings: [
                    { id: 90, funnel_step_id: 999 },
                    { funnel_step_id: 888, automation_bypass: true },
                ],
            }],
        }
        const client = fakeClient((call) => {
            if (call.method === 'PATCH' && call.path === '/project-funnels/27') {
                return { response: true, project_funnel: { id: 27, name: 'Prospeccao', condition: 'active' } }
            }
            if (call.method === 'POST' && call.path === '/project-funnels/27/tags/2/step-blockings') {
                return { response: true, funnel_step_blocking: { id: 91 } }
            }
            return { response: true }
        })

        await saveProjectFunnelRest(graph, original, client)

        const blockingPosts = client.calls.filter(call =>
            call.method === 'POST' && call.path === '/project-funnels/27/tags/2/step-blockings',
        )
        expect(blockingPosts).toHaveLength(1)
        expect(blockingPosts[0].body).toMatchObject({ funnel_step_id: 888, automation_bypass: true })
        expect(client.calls.some(call =>
            call.method === 'DELETE' && call.path === '/project-funnels/27/tags/2/step-blockings/90',
        )).toBe(false)
    })

    it('stops on a 402 nested limit and keeps the funnel id', async () => {
        const client = fakeClient((call) => {
            if (call.method === 'POST' && call.path === '/project-funnels') {
                return createHandler(call)
            }

            if (call.method === 'POST' && call.path.endsWith('/restrictions')) {
                return {
                    response: false,
                    message: 'step_restriction_max_limit_exceeded',
                    object_type: 'step_restriction',
                    limit: 0,
                    usage: 0,
                }
            }

            return createHandler(call)
        })

        await expect(saveProjectFunnelRest(createGraph(), null, client)).rejects.toMatchObject({
            message: 'step_restriction_max_limit_exceeded',
            savedFunnelId: 50,
        })
    })
})
