import { describe, expect, it } from 'vitest'
import {
    nestedStepAssistantCollectionPath,
    nestedStepAssistantConfigPayload,
    hasStepAssistantResultDestination,
    nestedStepAssistantPath,
    resolveStepAssistantFunnelId,
    shouldRecreateAssistantOnStepChange,
    stepAssistantExecutionLogsPath,
    stepAssistantsIndexAllPath,
} from '@modules/funnel/services/stepAssistantRest'

describe('step assistant REST paths', () => {
    it('builds the nested collection and item routes', () => {
        expect(nestedStepAssistantCollectionPath(27, 9)).toBe('/project-funnels/27/steps/9/assistants')
        expect(nestedStepAssistantPath(27, 9, 'asst-1')).toBe('/project-funnels/27/steps/9/assistants/asst-1')
    })

    it('keeps operational log and frame index routes', () => {
        expect(stepAssistantExecutionLogsPath(9)).toBe('steps/9/assistants/execution-logs')
        expect(stepAssistantsIndexAllPath()).toBe('step-assistants')
    })
})

describe('nestedStepAssistantConfigPayload', () => {
    it('sends only config fields and omits the immutable step id', () => {
        expect(nestedStepAssistantConfigPayload({
            id: 'asst-1',
            name: 'Resumo',
            active: true,
            funnel_step_id: 9,
            ai_agent_id: 'agent-1',
            prompt: 'Resuma o projeto',
            execute_on: 'moved',
            manual_execution_enabled: false,
            failure_funnel_step_id: 11,
            result_as_media: true,
            result_as_dynamic_form: null,
            created_at: '2026-01-01',
            funnel_step: { id: 9, name: 'Triagem', project_funnel_id: 27 },
            ai_agent: { id: 'agent-1', name: 'Agente' },
        })).toEqual({
            name: 'Resumo',
            active: true,
            ai_agent_id: 'agent-1',
            prompt: 'Resuma o projeto',
            execute_on: 'moved',
            manual_execution_enabled: false,
            failure_funnel_step_id: 11,
            result_as_media: true,
            result_as_dynamic_form: null,
        })
    })
})

describe('resolveStepAssistantFunnelId', () => {
    const funnels = [
        { id: 27, steps: [{ id: 9, project_funnel_id: 27 }] },
        { id: 36, steps: [{ id: 12, project_funnel_id: 36 }] },
    ]

    it('prefers the funnel already loaded on the assistant step', () => {
        expect(resolveStepAssistantFunnelId({
            funnelStepId: 9,
            funnelStep: { project_funnel_id: 27 },
            selectedStep: { project_funnel_id: 36 },
            funnels,
        })).toBe(27)
    })

    it('falls back to the selected funnel form step', () => {
        expect(resolveStepAssistantFunnelId({
            funnelStepId: 9,
            selectedStep: { id: 9, project_funnel_id: 27 },
            funnels,
        })).toBe(27)
    })

    it('finds the funnel that owns the chosen step on the frame tab', () => {
        expect(resolveStepAssistantFunnelId({
            funnelStepId: 12,
            funnels,
        })).toBe(36)
    })

    it('ignores the previous assistant step when the chosen step changed', () => {
        expect(resolveStepAssistantFunnelId({
            funnelStepId: 12,
            funnelStep: { id: 9, project_funnel_id: 27 },
            funnels,
        })).toBe(36)
    })

    it('returns null when the funnel cannot be resolved', () => {
        expect(resolveStepAssistantFunnelId({
            funnelStepId: 99,
            funnels,
        })).toBeNull()
    })
})

describe('shouldRecreateAssistantOnStepChange', () => {
    it('recreates only when an existing assistant moves to another step', () => {
        expect(shouldRecreateAssistantOnStepChange('asst-1', 9, 12)).toBe(true)
        expect(shouldRecreateAssistantOnStepChange('asst-1', 9, 9)).toBe(false)
        expect(shouldRecreateAssistantOnStepChange(null, 9, 12)).toBe(false)
    })
})

describe('hasStepAssistantResultDestination', () => {
    it('requires media or a dynamic form destination', () => {
        expect(hasStepAssistantResultDestination({
            result_as_media: false,
            result_as_dynamic_form: null,
        })).toBe(false)
        expect(hasStepAssistantResultDestination({
            result_as_media: true,
            result_as_dynamic_form: null,
        })).toBe(true)
        expect(hasStepAssistantResultDestination({
            result_as_media: false,
            result_as_dynamic_form: { form_id: 1 },
        })).toBe(true)
    })
})
