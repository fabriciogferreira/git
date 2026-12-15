import { execFileSync } from 'node:child_process'

/**
 * Run `php artisan tinker --execute` against the API container.
 *
 * Host-card compose names the CLI app `${COMPOSE_PROJECT_NAME}-app-1`.
 * Inside the e2e image this only works when docker.sock (+ docker binary)
 * are mounted (compose.e2e-host.yml); otherwise callers must pre-seed.
 */
export function runApiTinker(php: string): boolean {
    const containers = [
        process.env.E2E_API_CONTAINER,
        process.env.E2E_HOST_CARD_APP,
        process.env.COMPOSE_PROJECT_NAME
            ? `${process.env.COMPOSE_PROJECT_NAME}-app-1`
            : undefined,
        'olie-api-main',
    ].filter((name): name is string => Boolean(name && name.trim()))

    const execute = php.replace(/\n/g, ' ')
    const errors: string[] = []

    for (const container of containers) {
        try {
            execFileSync(
                'docker',
                ['exec', container, 'php', 'artisan', 'tinker', '--execute', execute],
                { stdio: ['ignore', 'pipe', 'pipe'], timeout: 60_000 }
            )
            return true
        } catch (err) {
            const detail =
                err && typeof err === 'object' && 'stderr' in err
                    ? String((err as { stderr?: Buffer | string }).stderr ?? '')
                    : String(err)
            errors.push(`${container}: ${detail.trim() || 'exec failed'}`)
        }
    }

    if (errors.length > 0) {
        console.error(
            `[runApiTinker] failed for ${containers.join(', ') || '(no containers)'}:\n${errors.join('\n')}`
        )
    }

    return false
}
