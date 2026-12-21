import { beforeEach, describe, expect, it, vi } from 'vitest'
import Swal, { fireCalls } from '../mocks/sweetalert2'
import ptBr from '@locales/content/pt-br.json'

vi.mock('sweetalert2', async () => {
    const mock = await import('../mocks/sweetalert2')

    return { default: mock.default }
})

import { FireErrorMessage } from '@olie/ui/src/utils/utilities'

const TAG_IN_USE = 'Não é possível remover esta etiqueta enquanto ela ainda estiver em uso.'
const STATUS_IN_USE = 'Não é possível remover este status enquanto ele ainda estiver em uso.'

describe('FireErrorMessage — funnel tag/status in use', () => {
    beforeEach(() => {
        fireCalls.length = 0
    })

    it('maps funnel_tag_in_use to a warning toast with the pt-BR request_errors text', async () => {
        expect(ptBr.request_errors.funnel_tag_in_use).toBe(TAG_IN_USE)

        await FireErrorMessage({
            response: false,
            message: 'funnel_tag_in_use',
        })

        expect(fireCalls).toHaveLength(1)
        const config = fireCalls[0] as Record<string, unknown>
        expect(config.toast).toBe(true)
        expect(config.icon).toBe('warning')
        expect(config.text).toBe(TAG_IN_USE)
        expect(Swal.fire).toBeTypeOf('function')
    })

    it('maps funnel_status_in_use to a warning toast with the pt-BR request_errors text', async () => {
        expect(ptBr.request_errors.funnel_status_in_use).toBe(STATUS_IN_USE)

        await FireErrorMessage({
            response: false,
            message: 'funnel_status_in_use',
        })

        expect(fireCalls).toHaveLength(1)
        const config = fireCalls[0] as Record<string, unknown>
        expect(config.toast).toBe(true)
        expect(config.icon).toBe('warning')
        expect(config.text).toBe(STATUS_IN_USE)
    })
})
