import { type Locator, type Page, expect } from '@playwright/test'
import { requireVisible } from './feature'

/** Opens Frame → Automations and starts a new automation modal. */
export async function openNewAutomationModal(page: Page) {
    await page.goto('/frame/automations?create=true')

    const picker = page.locator('.new-component-selector')
    const opened = await picker
        .waitFor({ state: 'visible', timeout: 10_000 })
        .then(() => true)
        .catch(() => false)

    // `?create=true` is occasionally ignored while the list is still booting — fall back to CTA.
    if (!opened) {
        // A leftover PrimeVue mask intercepts the CTA and burns the full actionTimeout.
        const mask = page.locator('.p-dialog-mask, .p-overlay-mask')
        if (await mask.first().isVisible().catch(() => false)) {
            await page.keyboard.press('Escape')
            await mask.first().waitFor({ state: 'hidden', timeout: 5_000 }).catch(() => {})
        }
        await expect(
            page.getByRole('button', { name: /Nova automação|New automation/i }).first()
        ).toBeVisible({ timeout: 30_000 })
        const cta = page.getByRole('button', { name: /Nova automação|New automation/i }).first()
        try {
            await cta.click({ timeout: 5_000 })
        } catch {
            // Mask still intercepting after Escape — force the CTA so we fail on picker, not 15s click.
            await cta.click({ force: true })
        }
    }

    await expect(picker).toBeVisible({ timeout: 20_000 })
}

/** Pick a flow component card by its visible label (trigger/action/condition). */
export async function pickFlowComponent(page: Page, label: string | RegExp) {
    const card = page.locator('.new-component-selector .component-layout').filter({
        hasText: label,
    })
    await expect(card.first()).toBeVisible({ timeout: 15_000 })
    await card.first().click()
}

/**
 * After a trigger is configured, reopen the component palette
 * (sidebar "Adicionar ação ou condição" — always present; footer tip may be dismissed).
 */
export async function openActionOrConditionPicker(page: Page) {
    const add = page.getByText(/Adicionar ação ou condição|Add action or condition/i).first()
    await expect(add).toBeVisible({ timeout: 15_000 })
    await add.click()
    await expect(page.locator('.new-component-selector')).toBeVisible({ timeout: 15_000 })
}

/**
 * DOP-1121 gate: after a trigger exists, the action palette must list
 * "Preencher formulário dinâmico". Skips on fronts that lack the feature.
 */
export async function requireUpdateDynamicFormAction(page: Page) {
    const search = page.locator('.new-component-selector input.form-control')
    await expect(search).toBeVisible()
    await search.fill('Preencher formulário dinâmico')

    await requireVisible(
        page,
        'DOP-1121',
        page
            .locator('.new-component-selector .component-layout')
            .filter({ hasText: /Preencher formulário dinâmico/i }),
        5_000
    )
}

/**
 * New automation → trigger → action palette → open "Preencher formulário dinâmico".
 * Skips when the action is absent on the front under test.
 */
export async function openUpdateDynamicFormAction(page: Page) {
    await openNewAutomationModal(page)
    await pickFlowComponent(page, /Projeto movido de etapa|Project moved/i)
    await openActionOrConditionPicker(page)
    await requireUpdateDynamicFormAction(page)
    await pickFlowComponent(page, /Preencher formulário dinâmico/i)

    await expect(
        page.getByText(/Onde está o formulário\?|Where is the form\?/i)
    ).toBeVisible({ timeout: 15_000 })
}

/** Block wrapping the "Onde está o formulário?" Select. */
export function locationModeBlock(page: Page): Locator {
    return page
        .locator('.mb-4')
        .filter({ has: page.getByText(/Onde está o formulário\?|Where is the form\?/i) })
        .first()
}

/** Location mode Select (project / funnel / step / loose / advanced). */
export function locationModeSelect(page: Page): Locator {
    return locationModeBlock(page).locator('.p-select').first()
}

/** Choose a PrimeVue Select option by accessible name (page-level options). */
export async function pickSelectOption(page: Page, select: Locator, optionName: string | RegExp) {
    await expect(select).toBeVisible()
    await select.click()
    const option = page.getByRole('option', { name: optionName }).first()
    await expect(option).toBeVisible({ timeout: 10_000 })
    await option.click()
}

export async function selectLocationMode(page: Page, optionName: string | RegExp) {
    await pickSelectOption(page, locationModeSelect(page), optionName)
}

/** "Qual formulário?" Select (loose / advanced modes). */
export function formSelect(page: Page): Locator {
    return page
        .locator('.mb-4')
        .filter({ has: page.getByText(/Qual formulário\?|Which form\?/i) })
        .locator('.p-select')
        .first()
}

/**
 * Pick the first option of a filtered PrimeVue Select, scoped via aria-controls
 * so page chrome options (filters, phone country, …) are ignored.
 * Prefer an already-open overlay (location change auto-opens the form Select).
 */
export async function pickFirstFilteredSelectOption(page: Page, select: Locator) {
    await expect(select).toBeVisible()
    const combobox = select.locator('[role="combobox"]').first()

    const alreadyOpen = (await combobox.getAttribute('aria-expanded')) === 'true'
    if (!alreadyOpen) {
        await combobox.click()
    }

    await expect(combobox).toHaveAttribute('aria-expanded', 'true', { timeout: 10_000 })
    const listId = await combobox.getAttribute('aria-controls')
    if (!listId) throw new Error('Select has no aria-controls listbox id')

    const listbox = page.locator(`#${listId}`)
    const filter = listbox.locator('input').first()
    if (await filter.isVisible().catch(() => false)) {
        await filter.fill('')
    }

    const option = listbox.getByRole('option').first()
    await expect(option).toBeVisible({ timeout: 10_000 })
    const label = (await option.innerText()).trim().split('\n')[0].trim()
    await option.click()
    return label
}

/** Fields MultiSelect ("Campos a atualizar") when a form is resolved. */
export function fieldsMultiSelect(page: Page): Locator {
    return page
        .locator('.mb-4')
        .filter({ has: page.getByText(/Campos a atualizar|Fields to update/i) })
        .locator('.p-multiselect')
        .first()
}

// ---------------------------------------------------------------------------
// DOP-1154 — channel management via automation (trigger / condition / action)
// ---------------------------------------------------------------------------

/** Picker title for the channel-state trigger (vue-i18n resolves project_term → projeto). */
export const DOP_1154_CHANNEL_STATE_TRIGGER =
    /Estado da conversa do projeto alterado|Project conversation state changed/i

/** Picker title for the channel-state condition. */
export const DOP_1154_CHANNEL_STATE_CONDITION =
    /Estado da conversa do projeto(?! alterado)|Project conversation state(?! changed)/i

/** Picker title for the channel-manage action. */
export const DOP_1154_CHANNEL_MANAGE_ACTION =
    /Gerenciar canal do projeto|Manage project channel/i

async function searchComponentPicker(page: Page, term: string) {
    const search = page.locator('.new-component-selector input.form-control')
    await expect(search).toBeVisible()
    await search.fill(term)
}

/** Skip unless the channel-state trigger is listed in the (trigger) palette. */
export async function requireChannelStateTrigger(page: Page) {
    await searchComponentPicker(page, 'Estado da conversa')
    await requireVisible(
        page,
        'DOP-1154',
        page
            .locator('.new-component-selector .component-layout')
            .filter({ hasText: DOP_1154_CHANNEL_STATE_TRIGGER }),
        5_000
    )
}

/** Skip unless the channel-state condition is listed after a trigger exists. */
export async function requireChannelStateCondition(page: Page) {
    await searchComponentPicker(page, 'Estado da conversa')
    await requireVisible(
        page,
        'DOP-1154',
        page
            .locator('.new-component-selector .component-layout')
            .filter({ hasText: DOP_1154_CHANNEL_STATE_CONDITION }),
        5_000
    )
}

/** Skip unless the channel-manage action is listed after a trigger exists. */
export async function requireChannelManageAction(page: Page) {
    await searchComponentPicker(page, 'Gerenciar canal')
    await requireVisible(
        page,
        'DOP-1154',
        page
            .locator('.new-component-selector .component-layout')
            .filter({ hasText: DOP_1154_CHANNEL_MANAGE_ACTION }),
        5_000
    )
}

/** New automation → open "Estado da conversa do projeto alterado" trigger. */
export async function openChannelStateTrigger(page: Page) {
    await openNewAutomationModal(page)
    await requireChannelStateTrigger(page)
    await pickFlowComponent(page, DOP_1154_CHANNEL_STATE_TRIGGER)

    await expect(
        page.getByText(/Quando disparar|When to fire|When to trigger/i).first()
    ).toBeVisible({ timeout: 15_000 })
}

/**
 * New automation → any trigger → condition palette →
 * open "Estado da conversa do projeto".
 */
export async function openChannelStateCondition(page: Page) {
    await openNewAutomationModal(page)
    await pickFlowComponent(page, /Projeto movido de etapa|Project moved/i)
    await openActionOrConditionPicker(page)
    await requireChannelStateCondition(page)
    await pickFlowComponent(page, DOP_1154_CHANNEL_STATE_CONDITION)

    await expect(
        page.getByText(/O que verificar|What to check/i).first()
    ).toBeVisible({ timeout: 15_000 })
}

/**
 * New automation → any trigger → action palette →
 * open "Gerenciar canal do projeto".
 */
export async function openChannelManageAction(page: Page) {
    await openNewAutomationModal(page)
    await pickFlowComponent(page, /Projeto movido de etapa|Project moved/i)
    await openActionOrConditionPicker(page)
    await requireChannelManageAction(page)
    await pickFlowComponent(page, DOP_1154_CHANNEL_MANAGE_ACTION)

    await expect(
        page.getByText(/Tipo de ação|Action type/i).first()
    ).toBeVisible({ timeout: 15_000 })
}

/** Label + Select block for a form-label field inside the editing panel. */
function labeledSelectBlock(page: Page, label: RegExp): Locator {
    return page
        .locator('.col-12')
        .filter({ has: page.getByText(label) })
        .first()
}

export function channelManageOperationSelect(page: Page): Locator {
    return labeledSelectBlock(page, /Tipo de ação|Action type/i).locator('.p-select').first()
}

export function channelManageAudienceSelect(page: Page): Locator {
    return labeledSelectBlock(page, /Tipo de canal|Channel type/i).locator('.p-select').first()
}

export function channelStateEventSelect(page: Page): Locator {
    return labeledSelectBlock(page, /Quando disparar|When to fire|When to trigger/i)
        .locator('.p-select')
        .first()
}

export function channelStateCheckSelect(page: Page): Locator {
    return labeledSelectBlock(page, /O que verificar|What to check/i).locator('.p-select').first()
}

/**
 * Resolve the open listbox for a PrimeVue Select (including append-to="self").
 * Prefer aria-controls so page chrome options are ignored.
 */
async function openSelectListbox(page: Page, select: Locator): Promise<Locator> {
    await expect(select).toBeVisible()
    const combobox = select.locator('[role="combobox"]').first()

    const alreadyOpen = (await combobox.getAttribute('aria-expanded')) === 'true'
    if (!alreadyOpen) {
        await combobox.click({ force: true })
    }

    await expect(combobox).toHaveAttribute('aria-expanded', 'true', { timeout: 10_000 })
    const listId = await combobox.getAttribute('aria-controls')
    if (listId) {
        return page.locator(`#${listId}`)
    }

    // append-to="self" sometimes keeps the list inside the select without aria-controls.
    return select.locator('[role="listbox"]').first()
}

/**
 * Open a PrimeVue Select (including append-to="self") and assert option texts.
 * Matches by visible text — option accessible names are often the raw object.
 */
export async function expectSelectOptions(
    page: Page,
    select: Locator,
    optionTexts: Array<string | RegExp>
) {
    const listbox = await openSelectListbox(page, select)

    for (const text of optionTexts) {
        await expect(
            listbox.locator('[role="option"]').filter({ hasText: text }).first()
        ).toBeVisible({ timeout: 10_000 })
    }

    await page.keyboard.press('Escape')
}

/** Pick a PrimeVue Select option by visible text (works with append-to="self"). */
export async function pickSelectOptionByText(
    page: Page,
    select: Locator,
    optionText: string | RegExp
) {
    const listbox = await openSelectListbox(page, select)
    const option = listbox.locator('[role="option"]').filter({ hasText: optionText }).first()
    await expect(option).toBeVisible({ timeout: 10_000 })
    await option.click({ force: true })
}

// ---------------------------------------------------------------------------
// DOP-1132 — send step/funnel attachments via "Envia conteúdo do projeto"
// ---------------------------------------------------------------------------

/** Picker title for the project-content-add action. */
export const DOP_1132_PROJECT_CONTENT_ADD_ACTION =
    /Envia conteúdo do projeto|Send project content/i

/** Skip unless "Envia conteúdo do projeto" is listed after a trigger exists. */
export async function requireProjectContentAddAction(page: Page) {
    await searchComponentPicker(page, 'Envia conteúdo')
    await requireVisible(
        page,
        'DOP-1132',
        page
            .locator('.new-component-selector .component-layout')
            .filter({ hasText: DOP_1132_PROJECT_CONTENT_ADD_ACTION }),
        5_000
    )
}

/**
 * New automation → any trigger → action palette →
 * open "Envia conteúdo do projeto".
 */
export async function openProjectContentAddAction(page: Page) {
    await openNewAutomationModal(page)
    await pickFlowComponent(page, /Projeto movido de etapa|Project moved/i)
    await openActionOrConditionPicker(page)
    await requireProjectContentAddAction(page)
    await pickFlowComponent(page, DOP_1132_PROJECT_CONTENT_ADD_ACTION)

    await expect(projectContentAddAttachmentsBlock(page)).toBeVisible({ timeout: 15_000 })
}

/** Block with the optional step/funnel attachment MultiSelect (DOP-1132). */
export function projectContentAddAttachmentsBlock(page: Page): Locator {
    return page.locator('#project_content_add_attachments')
}

export function projectContentAddAttachmentsMultiSelect(page: Page): Locator {
    return projectContentAddAttachmentsBlock(page).locator('.p-multiselect').first()
}

/** "Onde está o formulário?" on Envia conteúdo do projeto. Shown only after a form attachment field is chosen. */
export function projectContentAddFormLocationSelect(page: Page): Locator {
    return page
        .locator('.col-12')
        .filter({ has: page.getByText('Onde está o formulário?', { exact: true }) })
        .locator('.p-select')
        .first()
}

export function automationSaveButton(page: Page): Locator {
    return page.locator('.p-dialog-footer').getByRole('button', { name: /^(Salvar|Save)$/ })
}

/**
 * Create a form with one attachment field on the logged-in frame.
 * The automation editor loads forms on the next full navigation.
 */
export async function createE2EAttachmentForm(
    page: Page,
    fieldLabel: string,
    attempt = 1
): Promise<number> {
    const apiUrl = `${process.env.E2E_API_URL || 'http://api.olie.localhost'}/api/management/save-form`
    const title = `e2e dop1132 ${fieldLabel}`

    const result = await page.evaluate(
        async ({ apiUrl, title, fieldLabel }) => {
            const token = localStorage.getItem('token')
            if (!token) {
                return { ok: false, status: 0, error: 'missing token', formId: null as number | null, waitSeconds: 0 }
            }

            const res = await fetch(apiUrl, {
                method: 'POST',
                headers: {
                    Authorization: `Bearer ${token}`,
                    'Content-Type': 'application/json',
                    Accept: 'application/json',
                },
                body: JSON.stringify({
                    title,
                    edges: [
                        { label: fieldLabel, type: 'attachment', required: false, index: 0 },
                    ],
                }),
            })

            const body = (await res.json().catch(() => null)) as {
                form?: { id?: number }
                wait_seconds?: number
            } | null
            return {
                ok: res.ok && Boolean(body?.form?.id),
                status: res.status,
                error: body ? JSON.stringify(body).slice(0, 300) : res.statusText,
                formId: body?.form?.id ?? null,
                waitSeconds: Number(body?.wait_seconds ?? 0),
            }
        },
        { apiUrl, title, fieldLabel }
    )

    if (result.status === 429 && attempt < 5) {
        const waitSeconds = Number.isFinite(result.waitSeconds) && result.waitSeconds > 0
            ? Math.min(60, result.waitSeconds)
            : 5
        await page.waitForTimeout((waitSeconds + 1) * 1000)
        return createE2EAttachmentForm(page, fieldLabel, attempt + 1)
    }

    if (!result.ok || result.formId == null) {
        throw new Error(`save-form failed (status=${result.status}): ${result.error ?? 'unknown'}`)
    }

    return result.formId
}

export async function deleteE2EForm(page: Page, formId: number) {
    const apiUrl = `${process.env.E2E_API_URL || 'http://api.olie.localhost'}/api/management/delete-form`
    await page.evaluate(
        async ({ apiUrl, formId }) => {
            const token = localStorage.getItem('token')
            if (!token) return
            await fetch(apiUrl, {
                method: 'POST',
                headers: {
                    Authorization: `Bearer ${token}`,
                    'Content-Type': 'application/json',
                    Accept: 'application/json',
                },
                body: JSON.stringify({ form_id: formId }),
            })
        },
        { apiUrl, formId }
    )
}

/**
 * Upload a PDF funnel file and link it to a new disposable funnel.
 * Used so the PCA MultiSelect can assert the Funil: group from all_linked=1.
 */
export async function createE2ELinkedFunnelFile(
    page: Page,
    fileName = `e2e-funnel-${Date.now()}.pdf`,
): Promise<{ funnelId: number, funnelName: string, attachmentId: number, fileName: string }> {
    const apiUrl = process.env.E2E_API_URL || 'http://api.olie.localhost'
    const funnelName = `e2e-pca-att-${Date.now()}`

    const result = await page.evaluate(
        async ({ apiUrl, funnelName, fileName }) => {
            const token = localStorage.getItem('token')
            if (!token) {
                return { ok: false as const, error: 'missing token' }
            }

            const headers = {
                Authorization: `Bearer ${token}`,
                Accept: 'application/json',
            }

            const createRes = await fetch(`${apiUrl}/api/management/project-funnel`, {
                method: 'POST',
                headers: { ...headers, 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    name: funnelName,
                    steps: [{ name: 'e2e-step', order: 1 }],
                    attachments: [],
                    tags: [],
                }),
            })
            const createData = (await createRes.json().catch(() => null)) as {
                response?: boolean
                project_funnel?: { id?: number, name?: string }
                message?: string
            } | null
            const funnelId = createData?.project_funnel?.id
            if (!createRes.ok || !funnelId) {
                return {
                    ok: false as const,
                    error: createData?.message ?? `create funnel status=${createRes.status}`,
                }
            }

            const form = new FormData()
            form.append('type', 'file')
            form.append(
                'file',
                new Blob(['%PDF-1.1 e2e'], { type: 'application/pdf' }),
                fileName,
            )
            const uploadRes = await fetch(`${apiUrl}/api/management/funnel-attachments`, {
                method: 'POST',
                headers,
                body: form,
            })
            const uploadData = (await uploadRes.json().catch(() => null)) as {
                response?: boolean
                attachment?: { id?: number, name?: string }
                message?: string
            } | null
            const attachmentId = uploadData?.attachment?.id
            if (!uploadRes.ok || !attachmentId) {
                return {
                    ok: false as const,
                    error: uploadData?.message ?? `upload status=${uploadRes.status}`,
                }
            }

            const findRes = await fetch(`${apiUrl}/api/management/get-project-funnels`, {
                method: 'POST',
                headers: { ...headers, 'Content-Type': 'application/json' },
                body: JSON.stringify({ project_funnel_id: funnelId }),
            })
            const findData = (await findRes.json().catch(() => null)) as {
                project_funnel?: Record<string, unknown> & {
                    id?: number
                    name?: string
                    steps?: unknown[]
                    attachments?: unknown[]
                    tags?: unknown[]
                }
                message?: string
            } | null
            const funnel = findData?.project_funnel
            if (!findRes.ok || !funnel?.id) {
                return {
                    ok: false as const,
                    error: findData?.message ?? `reload funnel status=${findRes.status}`,
                }
            }

            const saveRes = await fetch(`${apiUrl}/api/management/project-funnel`, {
                method: 'POST',
                headers: { ...headers, 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    ...funnel,
                    attachments: [{ id: attachmentId }],
                    tags: funnel.tags ?? [],
                    steps: funnel.steps ?? [],
                }),
            })
            const saveData = (await saveRes.json().catch(() => null)) as {
                response?: boolean
                message?: string
            } | null
            if (!saveRes.ok || !saveData?.response) {
                return {
                    ok: false as const,
                    error: saveData?.message ?? `link attachment status=${saveRes.status}`,
                }
            }

            return {
                ok: true as const,
                funnelId,
                funnelName: funnel.name ?? funnelName,
                attachmentId,
                fileName: uploadData.attachment?.name ?? fileName,
            }
        },
        { apiUrl, funnelName, fileName },
    )

    if (!result.ok) {
        throw new Error(`createE2ELinkedFunnelFile failed: ${result.error}`)
    }

    return {
        funnelId: result.funnelId,
        funnelName: result.funnelName,
        attachmentId: result.attachmentId,
        fileName: result.fileName,
    }
}

/** Soft-delete a disposable e2e funnel created for attachment listing. */
export async function deleteE2EFunnel(page: Page, funnelId: number) {
    const apiUrl = process.env.E2E_API_URL || 'http://api.olie.localhost'
    await page.evaluate(
        async ({ apiUrl, funnelId }) => {
            const token = localStorage.getItem('token')
            if (!token) return
            await fetch(`${apiUrl}/api/management/delete-funnel`, {
                method: 'POST',
                headers: {
                    Authorization: `Bearer ${token}`,
                    'Content-Type': 'application/json',
                    Accept: 'application/json',
                },
                body: JSON.stringify({ project_funnel_id: funnelId }),
            })
        },
        { apiUrl, funnelId },
    )
}

/** Open the attachments MultiSelect. The combobox input is covered by the label, so the click goes there. */
export async function openProjectContentAddAttachments(page: Page): Promise<Locator> {
    const root = projectContentAddAttachmentsBlock(page).locator('.p-multiselect')
    const combobox = root.getByRole('combobox')
    await expect(root).toBeVisible()

    for (let attempt = 0; attempt < 3; attempt++) {
        if ((await combobox.getAttribute('aria-expanded')) === 'true') break
        await root.locator('.p-multiselect-label-container').click()
        const opened = await expect(combobox)
            .toHaveAttribute('aria-expanded', 'true', { timeout: 2_000 })
            .then(() => true)
            .catch(() => false)
        if (opened) break
        if (attempt === 2) {
            await expect(combobox).toHaveAttribute('aria-expanded', 'true')
        }
    }

    const panel = page.locator('.p-multiselect-overlay').last()
    await expect(panel).toBeVisible({ timeout: 10_000 })
    return panel
}

/** Choose one form attachment field in the content-add MultiSelect and close the panel. */
export async function pickProjectContentAddFormField(page: Page, fieldLabel: string) {
    const panel = await openProjectContentAddAttachments(page)

    const filter = panel.locator('input[type="text"]').first()
    await expect(filter).toBeVisible()
    await filter.fill(fieldLabel)

    const option = panel.getByRole('option', { name: fieldLabel, exact: true })
    await expect(option).toBeVisible({ timeout: 10_000 })
    await option.click()
    await page.keyboard.press('Escape')
    await expect(panel).toBeHidden({ timeout: 5_000 })
}
