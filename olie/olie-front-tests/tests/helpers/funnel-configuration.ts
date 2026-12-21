import { expect, type Locator, type Page, type Response } from '@playwright/test'

/** Routes for the project-funnel create/edit screen. */
export const FUNNEL_NEW_PATH = '/funnels/project-funnels/new'

export function funnelEditPath(funnelId: number | string) {
    return `/funnels/project-funnels/${funnelId}/edit`
}

export const CREATE_TITLE = /Criar funil de|Create .+ funnel/i
export const EDIT_TITLE = /Editar funil de|Edit .+ funnel/i
export const CREATE_BTN = /^(Criar funil|Create funnel)$/i
export const SAVE_EDIT_BTN = /^(Salvar edição|Save edit)$/i
export const SUCCESS_SAVED = /salvo com sucesso|saved successfully/i
export const ADD_TAG_BTN = /Adicionar etiqueta|Add label/i
export const ADD_STEP_PLACEHOLDER = /Adicionar etapa|Add step/i
/** Generic validation toast when save returns validation_errors (aligned to execute()). */
export const VALIDATION_ERRORS_TOAST =
    /Houve erros de validação|There were validation errors/i
/** @deprecated Prefer VALIDATION_ERRORS_TOAST — screen save no longer returns repeated_tags slug. */
export const REPEATED_TAGS = VALIDATION_ERRORS_TOAST
export const RESTRICTIONS_BTN = /Restrições|Restrictions/i
export const RESTRICTIONS_MODAL = /Editar restrições da etapa|Edit .+ restrictions/i
export const OBJECT_LIMIT_ALERT = /limite do plano foi atingido|não foi criado|atingindo o limite|atingido o limite|object limit/i
export const DELETE_STEP_BTN = /^(Deletar|Delete)$/i

function responsePath(response: Response): string {
    try {
        return new URL(response.url()).pathname
    } catch {
        return ''
    }
}

/** POST `/project-funnels` — REST create header. */
export function isProjectFunnelCreate(response: Response) {
    return (
        response.request().method() === 'POST' &&
        /\/project-funnels\/?$/.test(responsePath(response))
    )
}

/** PATCH `/project-funnels/{id}` — REST edit header (not reorder or nested). */
export function isProjectFunnelHeaderUpdate(response: Response) {
    return (
        response.request().method() === 'PATCH' &&
        /\/project-funnels\/\d+$/.test(responsePath(response))
    )
}

/**
 * Header create/update of the configuration save. Nested writes (tags, steps)
 * happen after this response; use saveNewFunnel / saveEditedFunnel for the
 * full sequence.
 */
export function isProjectFunnelSave(response: Response) {
    return isProjectFunnelCreate(response) || isProjectFunnelHeaderUpdate(response)
}

function isFunnelRestWrite(response: Response) {
    const method = response.request().method()
    if (!['POST', 'PATCH', 'PUT', 'DELETE'].includes(method)) {
        return false
    }
    const path = responsePath(response)
    return path.includes('/project-funnels')
}

export async function openFunnelCreateScreen(page: Page) {
    await page.goto(FUNNEL_NEW_PATH, { waitUntil: 'domcontentloaded' })
    await expect(page.getByText(CREATE_TITLE).first()).toBeVisible({ timeout: 30_000 })
}

export async function openFunnelEditScreen(page: Page, funnelId: number | string) {
    const path = funnelEditPath(funnelId)
    for (let attempt = 1; attempt <= 3; attempt++) {
        await page.goto(path, { waitUntil: 'domcontentloaded' })
        try {
            await expect(page).toHaveURL(new RegExp(`/funnels/project-funnels/${funnelId}/edit`), {
                timeout: 15_000,
            })
            await expect(page.getByText(EDIT_TITLE).first()).toBeVisible({ timeout: 20_000 })
            // Title renders before GetProjectFunnel resolves — wait for the form body.
            await expect(funnelNameInput(page)).toBeVisible({ timeout: 30_000 })
            await expect(page.locator('#steps_draggable')).toBeVisible({ timeout: 30_000 })
            return
        } catch (error) {
            if (attempt === 3) {
                throw error
            }
            await page.waitForTimeout(1_500 * attempt)
        }
    }
}

/** Name input on ProjectFunnelForm (required field next to prefix). */
export function funnelNameInput(page: Page): Locator {
    return page
        .locator('.card-body label.required')
        .filter({ hasText: /^(Nome|Name)$/i })
        .locator('xpath=following-sibling::input[1]')
}

export async function fillFunnelName(page: Page, name: string) {
    const input = funnelNameInput(page)
    await expect(input).toBeVisible({ timeout: 15_000 })
    await input.fill(name)
}

export async function addFunnelStep(page: Page, stepName: string) {
    // Header control scrolls the steps strip and focuses the footer input.
    const focusAdd = page.locator('button.btn-link, button.btn').filter({
        hasText: /^(Adicionar etapa|Add step)$/i,
    }).first()
    if (await focusAdd.isVisible().catch(() => false)) {
        await focusAdd.click()
    }

    const stepInput = page.getByPlaceholder(ADD_STEP_PLACEHOLDER)
    await expect(stepInput).toBeVisible({ timeout: 15_000 })
    await stepInput.scrollIntoViewIfNeeded()
    await stepInput.click()
    await stepInput.fill(stepName)

    // Header "Adicionar etapa" only focuses; the green btn-success commits (mousedown
    // before blur — blur would clear new_step).
    const addBtn = page.locator('button.btn-success', {
        hasText: /Adicionar etapa|Add step/i,
    })
    await expect(addBtn).toBeVisible({ timeout: 5_000 })
    await addBtn.dispatchEvent('mousedown')
    await addBtn.click()

    // Step name is a Vue v-model input — assert among cards (not only .first()).
    await expect
        .poll(
            async () =>
                page
                    .locator('#steps_draggable .handle input.form-control')
                    .evaluateAll(els => els.map(el => (el as HTMLInputElement).value)),
            { timeout: 10_000 }
        )
        .toContain(stepName)
}

export async function removeFunnelStep(page: Page, stepName: string) {
    const inputs = page.locator('#steps_draggable .handle input.form-control')
    const inputCount = await inputs.count()
    let input = inputs.first()
    let found = false
    for (let index = 0; index < inputCount; index++) {
        if ((await inputs.nth(index).inputValue()) === stepName) {
            input = inputs.nth(index)
            found = true
            break
        }
    }
    expect(found, `step ${stepName} on the form`).toBe(true)
    await expect(input).toBeVisible({ timeout: 10_000 })
    const card = input.locator('xpath=ancestor::div[contains(@class,"w-250px")][1]')
    await card.locator('.dropdown button').click()
    // Menu text includes the trash icon, so the matcher cannot be anchored.
    const deleteItem = page
        .locator('.dropdown-menu')
        .filter({ hasText: /Deletar|Delete/i })
        .last()
        .locator('.dropdown-item')
        .filter({ hasText: /Deletar|Delete/i })
    await expect(deleteItem).toBeVisible({ timeout: 5_000 })
    await deleteItem.click()

    const confirm = page.locator('.swal2-container .swal2-confirm')
    if (await confirm.isVisible().catch(() => false)) {
        await confirm.click()
    }

    await expect
        .poll(
            async () =>
                page
                    .locator('#steps_draggable .handle input.form-control')
                    .evaluateAll(els => els.map(el => (el as HTMLInputElement).value)),
            { timeout: 10_000 }
        )
        .not.toContain(stepName)
}

export async function stepNamesOnForm(page: Page): Promise<string[]> {
    return page
        .locator('#steps_draggable .handle input.form-control')
        .evaluateAll(els => els.map(el => (el as HTMLInputElement).value))
}

export async function addFunnelTag(page: Page) {
    await page.getByRole('button', { name: ADD_TAG_BTN }).click()
}

/**
 * Open a tag badge dropdown and set name + first palette color so two tags can share them.
 * `badgeIndex` is 0-based among funnel tag badges currently rendered.
 */
export async function setTagNameAndFirstColor(page: Page, badgeIndex: number, name: string) {
    // Tag badges sit in the tags section; each is a flush dropdown toggle button.
    const badges = page.locator('.bg-gray-100 .btn.btn-flush')
    const badge = badges.nth(badgeIndex)
    await expect(badge).toBeVisible({ timeout: 10_000 })
    await badge.click()

    const menu = page.locator('.dropdown-menu.show').filter({ has: page.locator('input.form-control') })
    await expect(menu).toBeVisible({ timeout: 10_000 })

    const nameInput = menu.locator('input.form-control').first()
    // Tag name binds on @keyup — fill() alone does not update Vue state.
    await nameInput.click()
    await nameInput.fill('')
    await nameInput.pressSequentially(name, { delay: 15 })

    const firstColor = menu.locator('.tag-color-grid').first()
    await firstColor.click()

    // data-bs-auto-close=outside — toggle the same badge to close.
    await badge.click()
    await expect(menu).toBeHidden({ timeout: 5_000 })
}

async function successToastVisible(page: Page): Promise<boolean> {
    return page
        .locator('.swal2-container')
        .getByText(SUCCESS_SAVED)
        .first()
        .isVisible()
        .catch(() => false)
}

/**
 * REST save is many requests. Success returns the header create/update
 * response after the toast. Failure returns the first 4xx write (402/422).
 * 429 on a funnel write retries the click.
 */
async function clickSaveUntilSettled(
    page: Page,
    buttonName: RegExp,
    maxAttempts = 4
): Promise<Response> {
    for (let attempt = 1; attempt <= maxAttempts; attempt++) {
        const collected: Response[] = []
        const onResponse = (response: Response) => {
            if (isFunnelRestWrite(response)) {
                collected.push(response)
            }
        }
        page.on('response', onResponse)

        try {
            await page.getByRole('button', { name: buttonName }).click()

            const deadline = Date.now() + 45_000
            let retry = false
            while (Date.now() < deadline) {
                if (collected.some(response => response.status() === 429)) {
                    retry = true
                    break
                }

                const failed = collected.find(
                    response => response.status() >= 400 && response.status() !== 429
                )
                if (failed) {
                    return failed
                }

                const header = collected.find(isProjectFunnelSave)
                if (header?.ok() && (await successToastVisible(page))) {
                    return header
                }

                await page.waitForTimeout(100)
            }

            if (!retry) {
                throw new Error('project-funnels REST save did not settle')
            }
        } finally {
            page.off('response', onResponse)
        }

        await page.waitForTimeout(Math.min(5_000 * attempt, 20_000))
    }
    throw new Error('project-funnels REST save still 429 after retries')
}

export async function saveNewFunnel(page: Page) {
    return clickSaveUntilSettled(page, CREATE_BTN)
}

export async function saveEditedFunnel(page: Page) {
    return clickSaveUntilSettled(page, SAVE_EDIT_BTN)
}

export async function expectFunnelSavedToast(page: Page) {
    await expect(page.locator('.swal2-container').getByText(SUCCESS_SAVED).first()).toBeVisible({
        timeout: 20_000,
    })
}
