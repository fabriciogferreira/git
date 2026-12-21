import { test, expect, type Page } from '../fixtures/base'
import { openProjectDetailsTab } from '../helpers/project'
import {
    expectReadableContrast,
    setResolvedTheme,
} from '../helpers/theme'

/**
 * Unsaved markdown in a project form must survive a browser-tab return and a
 * tag toggle, and leaving the project tab must warn before discarding.
 */

const PROJECT_ID = '01a28451-677b-7319-aeec-44025838a3af'
const DRAFT = `OS575-e2e-draft-${Date.now()}`
const TAG_NAME = 'OS575-tag'

async function enableMarkdownForm(page: Page) {
    const trialClose = page.getByRole('button', { name: /^Fechar$/i })
    if (await trialClose.isVisible().catch(() => false)) {
        await trialClose.click()
    }

    const showAll = page.getByRole('button', { name: /Ver todos formulários/i })
    if (await showAll.isVisible().catch(() => false)) {
        await showAll.click()
    } else {
        const formToggle = page.getByRole('checkbox', {
            name: /OS-575 markdown/i,
        })
        if ((await formToggle.count()) && !(await formToggle.isChecked())) {
            await formToggle.click({ force: true })
        }
    }
    await expect(page.getByText('Doc MD').first()).toBeVisible({ timeout: 20_000 })
}

async function startMarkdownEdit(page: Page) {
    const item = page.locator('.form-answer-item').filter({ hasText: 'Doc MD' })
    await item.hover()
    await item.getByRole('button', { name: /^Editar$/i }).click()
    const editor = page.locator('.ProseMirror').first()
    await expect(editor).toBeVisible({ timeout: 10_000 })
    await editor.click()
    await page.keyboard.press('Control+A')
    await page.keyboard.type(DRAFT)
    await expect(editor).toContainText(DRAFT)
    return editor
}

async function startMarkdownEditImmediately(page: Page, draft: string) {
    const item = page.locator('.form-answer-item').filter({ hasText: 'Doc MD' })
    await item.hover()
    const started = Date.now()
    await item.getByRole('button', { name: /^Editar$/i }).click()
    const editor = page.locator('.ProseMirror').first()
    await editor.click({ timeout: 5_000 })
    await editor.pressSequentially(draft)
    const typedAfterMs = Date.now() - started
    await expect(editor).toContainText(draft)
    return { editor, typedAfterMs }
}

test.describe('form unsaved markdown', { tag: '@essential' }, () => {
    test.describe.configure({ timeout: 90_000, mode: 'serial' })

    test.beforeEach(async ({ page }) => {
        await openProjectDetailsTab(page, PROJECT_ID, 'forms')
        await enableMarkdownForm(page)
    })

    test.afterEach(async ({ page }) => {
        const continueEditing = page.getByRole('button', {
            name: /Continuar editando/i,
        })
        if (await continueEditing.isVisible().catch(() => false)) {
            await continueEditing.click()
        }
        const cancel = page.getByRole('button', { name: /^Cancelar$/i })
        if (await cancel.isVisible().catch(() => false)) {
            await cancel.click()
        }
    })

    test('keeps unsaved markdown after a real browser tab switch', async ({
        page,
        context,
    }) => {
        const editor = await startMarkdownEdit(page)

        const other = await context.newPage()
        await other.goto('about:blank')
        await other.bringToFront()
        await page.waitForTimeout(2_000)
        await page.bringToFront()
        await page.waitForTimeout(1_500)

        await expect(editor).toContainText(DRAFT)
        await other.close()
    })

    test('keeps unsaved markdown after adding a tag', async ({ page }) => {
        const editor = await startMarkdownEdit(page)

        await page.getByRole('button', { name: /^Etiquetas$/i }).click()
        const tagCheckbox = page.getByRole('checkbox', { name: TAG_NAME })
        await expect(tagCheckbox).toBeVisible({ timeout: 10_000 })
        if (await tagCheckbox.isChecked()) {
            await tagCheckbox.click()
            await page.waitForTimeout(800)
        }
        await tagCheckbox.click()
        await page.waitForTimeout(1_500)

        await expect(editor).toBeVisible()
        await expect(editor).toContainText(DRAFT)
        await expect(page.locator('.p-skeleton, .project-details-skeleton')).toHaveCount(0)
    })

    test('warns before leaving the forms tab with unsaved answers', async ({
        page,
    }) => {
        await startMarkdownEdit(page)

        await page.locator('a.nav-link').filter({ hasText: /^Caderno$/ }).click()
        await expect(
            page.getByRole('heading', { name: /Respostas não salvas/i })
        ).toBeVisible()
        await expect(page).toHaveURL(/\/details\/forms/)

        await page.getByRole('button', { name: /Continuar editando/i }).click()
        await expect(page.locator('.ProseMirror').first()).toContainText(DRAFT)
    })

    test('warns when markdown is typed immediately after opening the editor', async ({
        page,
    }) => {
        const draft = `IMMEDIATE-${Date.now()}`
        const { typedAfterMs } = await startMarkdownEditImmediately(page, draft)
        await page.waitForTimeout(300)

        await page.locator('a.nav-link').filter({ hasText: /^Caderno$/ }).click()
        await expect(
            page.getByRole('heading', { name: /Respostas não salvas/i }),
            `prompt missing after typing ${typedAfterMs}ms after Editar`
        ).toBeVisible()
        await expect(page).toHaveURL(/\/details\/forms/)
        await page.getByRole('button', { name: /Continuar editando/i }).click()
        await expect(page.locator('.ProseMirror').first()).toContainText(draft)
    })

    test('keeps immediately typed markdown after a real browser tab switch', async ({
        page,
        context,
    }) => {
        const draft = `TAB-IMMEDIATE-${Date.now()}`
        const { editor } = await startMarkdownEditImmediately(page, draft)
        await page.waitForTimeout(300)

        const other = await context.newPage()
        await other.goto('about:blank')
        await other.bringToFront()
        await page.waitForTimeout(2_000)
        await page.bringToFront()
        await page.waitForTimeout(1_500)

        await expect(editor).toContainText(draft)
        await other.close()
    })

    test('unsaved prompt stays readable in light and dark theme', async ({
        page,
    }) => {
        await startMarkdownEdit(page)
        await page.locator('a.nav-link').filter({ hasText: /^Caderno$/ }).click()

        const title = page.getByRole('heading', { name: /Respostas não salvas/i })
        await expect(title).toBeVisible()

        for (const theme of ['light', 'dark'] as const) {
            await setResolvedTheme(page, theme)
            await expectReadableContrast(title, `unsaved prompt ${theme} title`)
            await expectReadableContrast(
                page.getByText(/Você alterou respostas de um formulário/i),
                `unsaved prompt ${theme} body`
            )
        }

        await page.getByRole('button', { name: /Continuar editando/i }).click()
    })
})
