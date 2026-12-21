import fs from 'node:fs'
import path from 'node:path'
import { describe, expect, it } from 'vitest'
import { managementSrcRoot, resolveOlieFrontsRoot } from '../../resolve-fronts'

function src(relativePath: string): string {
    return fs.readFileSync(path.join(managementSrcRoot(), relativePath), 'utf8')
}

function ui(relativePath: string): string {
    return fs.readFileSync(path.join(resolveOlieFrontsRoot(), 'packages/ui', relativePath), 'utf8')
}

describe('other consumers still call the shared funnel APIs the way they did', () => {
    it('onboarding still counts GetProjectFunnels().project_funnels', () => {
        const source = src('modules/project/views/ProjectFunnelOnboarding.vue')
        expect(source).toContain('const { project_funnels } = await GetProjectFunnels()')
        expect(source).toContain('funnelCount.value = project_funnels?.length || 0')
    })

    it('kanban still loads the full list and the show payload with automations', () => {
        const source = src('modules/project/views/ProjectFunnelKanban.vue')
        expect(source).toContain('GetProjectFunnel(id, true)')
        expect(source).toContain('.then( ({ project_funnel, funnel_view_configs }) => {')
        expect(source).toContain('this.GetProjectFunnels()')
        expect(source).toContain('.then(({project_funnels}) => {')
        expect(source).toContain('if ( project_funnels.length === 0 )')
    })

    it('fast-link still reads project_funnel.steps from GetProjectFunnel(id)', () => {
        const source = src('modules/project/views/components/modals/ProjectFunnelFastLinkModal.vue')
        expect(source).toContain('GetProjectFunnel(idFunnel).then(({project_funnel}) => {')
        expect(source).toContain('this.steps = project_funnel.steps')
    })

    it('funnel edit still loads GetProjectFunnel(id, true, true) and reads project_funnel', () => {
        const source = src('modules/funnel/views/project_funnel/forms/ProjectFunnelEdit.vue')
        expect(source).toContain('this.funnel = await GetProjectFunnel(id, true, true)')
        expect(source).toContain('.then(({project_funnel}) => {')
    })

    it('funnel index still lists, archives, restores and reorders through the shared helpers', () => {
        const source = src('modules/funnel/views/project_funnel/ProjectFunnelIndex.vue')
        expect(source).toContain('GetProjectFunnels(paramsBuilder.queryString.value)')
        expect(source).toContain('project_funnels.value = data.project_funnels')
        expect(source).toContain("await confirmAction(item, t('modules.funnel.project_funnel.archive_funnel_question_message'), DeleteFunnel)")
        expect(source).toContain("await confirmAction(item, t('modules.funnel.project_funnel.unarchive_funnel_question_message'), RestoreFunnel);")
        expect(source).toContain('ReorderFunnels(project_funnels.value.map(f => f.id))')
    })

    it('project store still commits the project_funnels array other screens read', () => {
        const source = src('store/project/actions.js')
        expect(source).toContain('return ServiceGetProjectFunnels(payload)')
        expect(source).toContain("commit('UPDATE_PROJECT_FUNNELS', data.project_funnels)")
    })

    it('project tab and invites still load funnels through the store action', () => {
        expect(src('modules/project/views/components/details/funnel/ProjectFunnelTab.vue'))
            .toContain("...mapActions('project', ['GetProjectFunnels'])")
        expect(src('modules/frame/views/components/tabs/users/FrameUsersInvites.vue'))
            .toContain("store.dispatch('project/GetProjectFunnels')")
    })

    it('SetProjectTerm still finds the funnel inside the full GetProjectFunnels list', () => {
        const source = src('store/system/actions.js')
        expect(source).toContain('const response = await GetProjectFunnels()')
        expect(source).toContain('projectFunnels = response.project_funnels')
        expect(source).toContain('projectFunnels.find((project_funnel) => project_funnel.id == projectFunnelId)')
    })
})

describe('attachment, assistant and limit consumers keep their call shapes', () => {
    it('automation content picker still loads linked funnel attachments in one call', () => {
        const source = src('modules/automation/views/form/components/flow_components/actions/ProjectContentAddAction.vue')
        expect(source).toContain('funnelService.getLinkedAttachments()')
        expect(source).toContain('GetStepAttachments(true)')
        expect(source).toContain('GetAvailableSteps()')
        expect(source).not.toContain('funnelService.getAttachments(')
    })

    it('frame AI tab still lists assistants with all(query) and opens the shared modal', () => {
        const source = src('modules/frame/views/components/tabs/ai/FrameStepAssistant.vue')
        expect(source).toContain('const response = await stepAssistantService.all(paramsBuilder.queryString.value)')
        expect(source).toContain('stepAssistants.value = response.data')
        expect(source).toContain('<StepAssistantModal')
        expect(source).not.toContain('explicit-step')
        expect(source).not.toContain('explicitStep')
    })

    it('logs modal and kanban manual execution keep the operational assistant calls', () => {
        expect(src('modules/funnel/views/project_funnel/components/StepAssistantLogsModal.vue'))
            .toContain('stepAssistantService.getExecutionLogs(props.stepId, paramsBuilder.queryString.value)')
        expect(src('modules/project/views/components/funnel_kanban/StepAssistantManualExecution.vue'))
            .toContain('service.executeManually(')
        expect(src('modules/automation/views/form/components/flow_components/actions/StepAssistantExecuteManuallyAction.vue'))
            .toContain('const response = await stepAssistantService.all();')
    })

    it('shared assistant modal resolves the funnel for both the form step and the frame tab', () => {
        const source = src('modules/funnel/views/project_funnel/components/StepAssistantModal.vue')
        expect(source).toContain('stepAssistantService.create(nextFunnelId, nextStepId, stepAssistant.value)')
        expect(source).toContain('stepAssistantService.delete(originalFunnelId, original.funnel_step_id, original.id)')
        expect(source).toContain('const { funnels: funnelsResponse } = await GetAvailableSteps()')
        expect(source).toContain('if (!props.explicitStep)')
    })

    it('funnel attachments modal passes the funnel id the nested helpers now require', () => {
        const source = src('modules/funnel/views/project_funnel/forms/components/FunnelAttachmentsModal.vue')
        expect(source).toContain('await DeleteFunnelAttachment(this.funnelId, item.file.id)')
        expect(source).toContain('AddFunnelAttachment(this.funnelId, payload')
        expect(source).toContain('await EditLinkAttachment(this.funnelId, payload)')
        expect(source).toContain('await AddFunnelAttachment(this.funnelId, urlData)')
    })

    it('automation modal still calls objectLimitsAlert with a single argument', () => {
        const source = src('modules/automation/views/modal/AutomationModal.vue')
        expect(source).toContain('await objectLimitsAlert(saveResult.objects_above_limit)')
        expect(source).not.toContain('titleKey')
    })

    it('funnel form is the only caller that overrides the limit title', () => {
        const source = src('modules/funnel/views/project_funnel/forms/ProjectFunnelForm.vue')
        expect(source).toContain("titleKey: 'ui.alerts.object_limits.refused_title'")
        expect(ui('src/utils/helper.js')).toContain("const { titleKey, ...alertConfig } = swalConfig")
        expect(ui('src/utils/helper.js')).toContain("t(titleKey || 'ui.alerts.object_limits.title', objects.length)")
    })
})
