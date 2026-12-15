import '@testing-library/jest-dom/vitest'
import { config } from '@vue/test-utils'
import { afterEach } from 'vitest'
import { cleanup } from '@testing-library/vue'

config.global.mocks = {
    $t: (key: string) => key,
}

config.global.stubs = {
    'router-link': true,
    'router-view': true,
}

afterEach(() => {
    cleanup()
})
