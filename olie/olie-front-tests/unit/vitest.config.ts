import path from 'node:path'
import { defineConfig } from 'vitest/config'
import vue from '@vitejs/plugin-vue'
import { managementSrcRoot, resolveOlieFrontsRoot, suiteRoot } from './resolve-fronts'

const frontsRoot = resolveOlieFrontsRoot()
const managementSrc = managementSrcRoot()

/**
 * Private Vitest suite — imports sources from olie-fronts, never commits into that repo.
 */
export default defineConfig({
    root: suiteRoot,
    plugins: [vue()],
    resolve: {
        extensions: ['.ts', '.js', '.vue'],
        alias: {
            '@': path.join(frontsRoot, 'packages/management'),
            '@src': managementSrc,
            '@modules': path.join(managementSrc, 'modules'),
            '@components': path.join(managementSrc, 'components'),
            '@utils': path.join(managementSrc, 'utils'),
            '@helpers': path.join(managementSrc, 'helpers'),
            '@services': path.join(managementSrc, 'services'),
            '@store': path.join(managementSrc, 'store'),
            '@interfaces': path.join(managementSrc, 'interfaces'),
            '@locales': path.join(managementSrc, 'locales'),
            '@olie/ui': path.join(frontsRoot, 'packages/ui'),
            '@olie/management': path.join(frontsRoot, 'packages/management'),
            vue: path.join(suiteRoot, 'node_modules/vue'),
            'sweetalert2/src/sweetalert2': path.join(suiteRoot, 'unit/mocks/sweetalert2.ts'),
            'sweetalert2/src/sweetalert2.js': path.join(suiteRoot, 'unit/mocks/sweetalert2.ts'),
        },
    },
    server: {
        fs: {
            allow: [suiteRoot, frontsRoot],
        },
    },
    test: {
        environment: 'happy-dom',
        globals: false,
        setupFiles: [path.join(suiteRoot, 'unit/setup.ts')],
        include: ['unit/**/*.{test,spec}.{js,mjs,ts,tsx}'],
        exclude: ['node_modules', 'tests', 'test-results', 'playwright-report'],
        css: false,
        coverage: {
            provider: 'v8',
            reporter: ['text', 'html', 'lcov'],
            reportsDirectory: path.join(suiteRoot, 'unit/coverage'),
            include: [`${managementSrc}/**/*.{ts,js,vue}`],
            exclude: ['**/node_modules/**', '**/*.{test,spec}.*'],
        },
    },
    optimizeDeps: {
        include: ['vue'],
    },
})
