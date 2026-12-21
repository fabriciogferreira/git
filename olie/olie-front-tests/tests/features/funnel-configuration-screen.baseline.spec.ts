import { expect, type Page } from '@playwright/test'
import { test } from '../fixtures/isolated'
import { requireFeature } from '../helpers/feature'
import {
    addFunnelStep,
    addFunnelTag,
    CREATE_TITLE,
    EDIT_TITLE,
    expectFunnelSavedToast,
    fillFunnelName,
    funnelNameInput,
    OBJECT_LIMIT_ALERT,
    openFunnelCreateScreen,
    openFunnelEditScreen,
    removeFunnelStep,
    VALIDATION_ERRORS_TOAST,
    RESTRICTIONS_BTN,
    RESTRICTIONS_MODAL,
    saveEditedFunnel,
    saveNewFunnel,
    setTagNameAndFirstColor,
    stepNamesOnForm,
} from '../helpers/funnel-configuration'
import { createE2EFunnelWithStepFormFlags } from '../helpers/project'

/**
 * Create/edit project-funnel configuration screen — contract aligned to REST
 * execute() rules (DOP-1140 correction). Domain depth stays in api-main Pest;
 * see workflow-policy/frontend-testing.md.
 *
 * Tier: @essential (critical path — save/tags/restrictions).
 *
 * One test creates via the UI; others seed via API then exercise the edit screen
 * to avoid magic-link / project-funnels rate limits on the isolated company.
 */

async function requireFunnelConfigScreen(page: Page) {
    await requireFeature(page, {
        id: 'funnel-configuration-screen',
        probe: async () => {
            try {
                await openFunnelCreateScreen(page)
                return true
            } catch {
                return false
            }
        },
    })
}

async function createFunnelViaUi(page: Page, funnelName: string, stepName: string) {
    await openFunnelCreateScreen(page)
    await fillFunnelName(page, funnelName)
    await addFunnelStep(page, stepName)

    const response = await saveNewFunnel(page)
    expect(response.status(), await response.text()).toBe(200)
    const body = (await response.json()) as {
        response?: boolean
        project_funnel?: { id?: number; name?: string }
    }
    expect(body.response).toBe(true)
    expect(body.project_funnel?.id).toBeTruthy()
    await expectFunnelSavedToast(page)
    return {
        funnelId: body.project_funnel!.id as number,
        funnelName: body.project_funnel?.name ?? funnelName,
    }
}

test.describe('funnel configuration screen baseline', { tag: '@essential' }, () => {
    test.describe.configure({ timeout: 180_000 })

    test('shows create screen with name, steps and create actions', async ({ page }) => {
        await requireFunnelConfigScreen(page)
        await openFunnelCreateScreen(page)
        await expect(page.getByText(CREATE_TITLE).first()).toBeVisible()
        await expect(funnelNameInput(page)).toBeVisible()
        await expect(page.getByPlaceholder(/Adicionar etapa|Add step/i)).toBeVisible()
        await expect(page.getByRole('button', { name: /^(Criar funil|Create funnel)$/i })).toBeVisible()
        await expect(
            page.getByRole('button', { name: /Criar e ver funil|Create and see/i })
        ).toBeVisible()
    })

    test('creates a funnel with one step and redirects after save', async ({ page }) => {
        await requireFunnelConfigScreen(page)
        const stamp = Date.now()
        const funnelName = `e2e-cfg-create-${stamp}`
        const stepName = `e2e-cfg-step-${stamp}`

        const { funnelId } = await createFunnelViaUi(page, funnelName, stepName)
        expect(funnelId).toBeGreaterThan(0)

        await expect(page).toHaveURL(/\/funnels|\/frame\/funnels|project_funnel/i, {
            timeout: 20_000,
        })
        await expect(page.getByText(funnelName).first()).toBeVisible({ timeout: 20_000 })
    })

    test('creates a funnel with one step and a tag', async ({ page }) => {
        await requireFunnelConfigScreen(page)
        const stamp = Date.now()
        const funnelName = `e2e-cfg-tag-${stamp}`
        const stepName = `e2e-cfg-tag-step-${stamp}`
        const tagName = `e2e-cfg-tag-label-${stamp}`

        await openFunnelCreateScreen(page)
        await fillFunnelName(page, funnelName)
        await addFunnelStep(page, stepName)
        await addFunnelTag(page)
        await setTagNameAndFirstColor(page, 0, tagName)

        const response = await saveNewFunnel(page)
        expect(response.status(), await response.text()).toBe(200)
        const body = (await response.json()) as {
            response?: boolean
            project_funnel?: { id?: number }
        }
        expect(body.response).toBe(true)
        expect(body.project_funnel?.id).toBeTruthy()

        await openFunnelEditScreen(page, body.project_funnel!.id as number)
        await expect(page.locator('.bg-gray-100 .btn.btn-flush').filter({ hasText: tagName })).toBeVisible({
            timeout: 15_000,
        })
        expect(await stepNamesOnForm(page)).toContain(stepName)
    })

    test('edits funnel name on the configuration screen and saves', async ({ page }) => {
        const stamp = Date.now()
        const seeded = await createE2EFunnelWithStepFormFlags(page, {
            name: `e2e-cfg-edit-${stamp}`,
            stepName: `e2e-cfg-edit-step-${stamp}`,
        })

        const renamed = `e2e-cfg-renamed-${stamp}`
        await openFunnelEditScreen(page, seeded.funnelId)
        await expect(page.getByText(EDIT_TITLE).first()).toBeVisible()
        await fillFunnelName(page, renamed)

        const response = await saveEditedFunnel(page)
        expect(response.status(), await response.text()).toBe(200)
        const body = (await response.json()) as {
            response?: boolean
            project_funnel?: { name?: string }
        }
        expect(body.response).toBe(true)
        expect(body.project_funnel?.name).toBe(renamed)
        await expectFunnelSavedToast(page)
    })

    test('edits a funnel by removing a step', async ({ page }) => {
        const stamp = Date.now()
        const keptStep = `e2e-cfg-keep-${stamp}`
        const removedStep = `e2e-cfg-drop-${stamp}`
        const seeded = await createE2EFunnelWithStepFormFlags(page, {
            name: `e2e-cfg-drop-step-${stamp}`,
            stepName: keptStep,
        })

        await openFunnelEditScreen(page, seeded.funnelId)
        await addFunnelStep(page, removedStep)
        expect((await saveEditedFunnel(page)).status()).toBe(200)
        await expectFunnelSavedToast(page)

        await openFunnelEditScreen(page, seeded.funnelId)
        expect(await stepNamesOnForm(page)).toEqual(expect.arrayContaining([keptStep, removedStep]))
        await removeFunnelStep(page, removedStep)

        const response = await saveEditedFunnel(page)
        expect(response.status(), await response.text()).toBe(200)
        await expectFunnelSavedToast(page)

        await openFunnelEditScreen(page, seeded.funnelId)
        const remaining = await stepNamesOnForm(page)
        expect(remaining).toContain(keptStep)
        expect(remaining).not.toContain(removedStep)
    })

    test('rejects creating a funnel when the plan limit returns 402', async ({ page }) => {
        await requireFunnelConfigScreen(page)
        const stamp = Date.now()

        await page.route(
            url => {
                try {
                    const path = new URL(typeof url === 'string' ? url : url.href).pathname
                    return /\/project-funnels\/?$/.test(path)
                } catch {
                    return false
                }
            },
            async route => {
                if (route.request().method() !== 'POST') {
                    await route.continue()
                    return
                }
                await route.fulfill({
                    status: 402,
                    contentType: 'application/json',
                    body: JSON.stringify({
                        response: false,
                        message: 'project_funnel_max_limit_exceeded',
                        error: 'Frame max limit exceeded',
                        object_type: 'project_funnel',
                        limit: 5,
                        usage: 5,
                    }),
                })
            }
        )

        await openFunnelCreateScreen(page)
        await fillFunnelName(page, `e2e-cfg-limit-${stamp}`)
        await addFunnelStep(page, `e2e-cfg-limit-step-${stamp}`)

        const response = await saveNewFunnel(page)
        expect(response.status(), await response.text()).toBe(402)
        const body = (await response.json()) as { message?: string; object_type?: string }
        expect(body.message).toBe('project_funnel_max_limit_exceeded')
        expect(body.object_type).toBe('project_funnel')
        await expect(page.locator('.swal2-container').getByText(OBJECT_LIMIT_ALERT).first()).toBeVisible({
            timeout: 15_000,
        })
        await expect(page).toHaveURL(/\/funnels\/project-funnels\/new/)
    })

    test('rejects two new identical tags on save with validation_errors', async ({ page }) => {
        const stamp = Date.now()
        const seeded = await createE2EFunnelWithStepFormFlags(page, {
            name: `e2e-cfg-dup-${stamp}`,
            stepName: `e2e-cfg-dup-step-${stamp}`,
        })

        await openFunnelEditScreen(page, seeded.funnelId)
        await addFunnelTag(page)
        await addFunnelTag(page)

        const sharedName = `e2e-dup-tag-${stamp}`
        await setTagNameAndFirstColor(page, 0, sharedName)
        await setTagNameAndFirstColor(page, 1, sharedName)

        const tagBadges = page.locator('.bg-gray-100 .btn.btn-flush')
        await expect(tagBadges).toHaveCount(2)

        const response = await saveEditedFunnel(page)

        expect(response.status(), await response.text()).toBe(422)
        const body = (await response.json()) as {
            response?: boolean
            message?: string
            validation?: { name?: string[] }
        }
        expect(body.response).toBe(false)
        expect(body.message).toBe('validation_errors')
        expect(body.validation?.name?.[0]).toMatch(/already exists|deleted funnel tag/i)
        await expect(page.getByText(VALIDATION_ERRORS_TOAST).first()).toBeVisible({
            timeout: 15_000,
        })
    })

    test('rejects renaming an existing tag onto another tag name+color', async ({ page }) => {
        const stamp = Date.now()
        const seeded = await createE2EFunnelWithStepFormFlags(page, {
            name: `e2e-cfg-renamedup-${stamp}`,
            stepName: `e2e-cfg-renamedup-step-${stamp}`,
        })

        await openFunnelEditScreen(page, seeded.funnelId)
        await addFunnelTag(page)
        await setTagNameAndFirstColor(page, 0, `e2e-tag-a-${stamp}`)
        expect((await saveEditedFunnel(page)).status()).toBe(200)

        await openFunnelEditScreen(page, seeded.funnelId)
        await addFunnelTag(page)
        await setTagNameAndFirstColor(page, 1, `e2e-tag-b-${stamp}`)
        expect((await saveEditedFunnel(page)).status()).toBe(200)

        await openFunnelEditScreen(page, seeded.funnelId)
        await setTagNameAndFirstColor(page, 1, `e2e-tag-a-${stamp}`)

        const response = await saveEditedFunnel(page)

        expect(response.status(), await response.text()).toBe(422)
        const body = (await response.json()) as { message?: string; response?: boolean }
        expect(body.response).toBe(false)
        expect(body.message).toBe('validation_errors')
        await expect(page.getByText(VALIDATION_ERRORS_TOAST).first()).toBeVisible({
            timeout: 15_000,
        })
    })

    test('opens step restrictions modal from the edit screen', async ({ page }) => {
        const stamp = Date.now()
        const seeded = await createE2EFunnelWithStepFormFlags(page, {
            name: `e2e-cfg-res-${stamp}`,
            stepName: `e2e-cfg-res-a-${stamp}`,
        })

        await openFunnelEditScreen(page, seeded.funnelId)

        const restrictions = page.getByRole('button', { name: RESTRICTIONS_BTN }).first()
        await expect(restrictions).toBeVisible({ timeout: 15_000 })
        await restrictions.scrollIntoViewIfNeeded()
        await restrictions.click()

        await expect(page.getByText(RESTRICTIONS_MODAL).first()).toBeVisible({
            timeout: 15_000,
        })
        await expect(
            page
                .locator('.modal.show, .modal.fade.show')
                .getByRole('button', { name: /Adicionar|Add/i })
                .first()
        ).toBeVisible({ timeout: 10_000 })

        await page.locator('.modal.show .btn-close, .modal.fade.show .btn-close').first().click()
        await expect(page.getByText(RESTRICTIONS_MODAL).first()).toBeHidden({ timeout: 10_000 })
    })
})

