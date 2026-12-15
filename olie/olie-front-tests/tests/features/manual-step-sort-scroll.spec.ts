import { expect, type Request } from '@playwright/test'
import { test } from '../fixtures/isolated'
import {
    createE2EProject,
    getFirstFunnelStepId,
    openProjectFunnelKanban,
    purgeE2EProjects,
} from '../helpers/project'

/**
 * DOP-1239 — visual sort on a kanban column was dropped on lazy scroll.
 *
 * The column id comes from dataset.stepId (string). The in-memory sort stores
 * a numeric step_id. Strict equality made the next page post sorting: null,
 * so the API ignored the order the user had just chosen.
 *
 * Isolated work frame per worker — creates a funnel when the frame is empty.
 */

const PROJECT_PREFIX = 'e2e-dop-1239-'

type StepPayload = {
    id: number | string
    offset?: number
    sorting?: { field?: string; direction?: string } | null
}

function stepFromRequest(request: Request, stepId: number): StepPayload | null {
    if (request.method() !== 'POST' || !request.url().includes('/get-step-data')) {
        return null
    }

    let body: { steps?: StepPayload[] }
    try {
        body = request.postDataJSON()
    } catch {
        return null
    }

    return body.steps?.find(step => Number(step.id) === stepId) ?? null
}

test('kanban scroll keeps the visual step sort', { tag: '@ux' }, async ({ page }) => {
    test.setTimeout(120_000)

    const projectName = `${PROJECT_PREFIX}${Date.now()}`
    let created = false

    try {
        const target = await getFirstFunnelStepId(page)

        await createE2EProject(page, {
            name: projectName,
            prefix: 'E2E',
            funnel_step_id: target.stepId,
        })
        created = true

        await openProjectFunnelKanban(page, target.funnelId)

        const column = page.locator(`[data-step-id="${target.stepId}"]`)
        await column.waitFor({ state: 'attached', timeout: 20_000 })
        // The list is height: calc(100% - 50px). A collapsed board parent makes that 0,
        // so the scroll listener never sees a bottom.
        await column.evaluate(el => {
            const root = el.closest('.kanban-column') as HTMLElement | null
            if (root) {
                root.style.height = '420px'
                root.style.minHeight = '420px'
            }
            el.style.height = '320px'
            el.style.minHeight = '320px'
        })

        await expect(column.getByText(projectName).first()).toBeVisible({ timeout: 20_000 })

        const columnRoot = page.locator('.kanban-column').filter({ has: column })
        await columnRoot.hover()
        await columnRoot.locator('.sort-btn button').click()
        // Each column keeps the label in the DOM. Only the open menu is visible.
        await page
            .getByText('Ordenar etapa', { exact: true })
            .filter({ visible: true })
            .click()

        const propertySelect = page
            .locator('.p-select')
            .filter({ hasText: 'Selecione a propriedade', visible: true })
        await expect(propertySelect).toBeVisible({ timeout: 10_000 })
        await propertySelect.click()
        await page.getByRole('option', { name: 'Nome', exact: true }).click()

        await page.waitForRequest(
            request => {
                const step = stepFromRequest(request, target.stepId)
                return step?.sorting?.field === 'name' && Number(step.offset) === 0
            },
            { timeout: 20_000 }
        )

        const lazyRequest = page.waitForRequest(
            request => {
                const step = stepFromRequest(request, target.stepId)
                return Boolean(step && Number(step.offset) > 0)
            },
            { timeout: 20_000 }
        )

        await column.evaluate(el => {
            el.style.maxHeight = '80px'
            el.scrollTop = el.scrollHeight
            el.dispatchEvent(new Event('scroll'))
        })

        const step = stepFromRequest(await lazyRequest, target.stepId)
        expect(step, 'lazy get-step-data for the sorted column').toBeTruthy()
        expect(typeof step?.id).toBe('number')
        expect(step?.id).toBe(target.stepId)
        expect(step?.offset).toBeGreaterThan(0)
        expect(step?.sorting).toMatchObject({ field: 'name', direction: 'asc' })
    } finally {
        if (created) {
            await purgeE2EProjects(page, projectName).catch(() => undefined)
        }
    }
})
