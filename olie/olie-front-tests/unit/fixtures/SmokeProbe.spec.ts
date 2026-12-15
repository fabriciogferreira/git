import { describe, expect, it } from 'vitest'
import { render, screen } from '@testing-library/vue'
import userEvent from '@testing-library/user-event'
import SmokeProbe from './SmokeProbe.vue'

/** Proves Vitest + Testing Library + happy-dom in this private suite. */
describe('SmokeProbe (component stack)', () => {
    it('renders the label and emits click', async () => {
        const user = userEvent.setup()
        const { emitted } = render(SmokeProbe, {
            props: { label: 'save funnel' },
        })

        const button = screen.getByTestId('smoke-probe')
        expect(button).toHaveTextContent('save funnel')

        await user.click(button)

        expect(button).toHaveTextContent('pressed')
        expect(emitted().click).toHaveLength(1)
    })
})
