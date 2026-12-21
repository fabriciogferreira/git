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

    // Keep newlines: `//` comments would swallow the rest of a one-line script.
    const execute = php.trim()
    const errors: string[] = []

    for (const container of containers) {
        try {
            const stdout = execFileSync(
                'docker',
                ['exec', container, 'php', 'artisan', 'tinker', '--execute', execute],
                { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 60_000 }
            )
            // tinker can exit 0 after a PHP exception; fixtures echo `ok` on success.
            if (/\becho\s+['"]ok['"]/.test(php) && !/\bok\b/.test(stdout)) {
                errors.push(`${container}: tinker stdout missing ok (${stdout.trim() || 'empty'})`)
                continue
            }
            return true
        } catch (err) {
            const stderr =
                err && typeof err === 'object' && 'stderr' in err
                    ? String((err as { stderr?: Buffer | string }).stderr ?? '')
                    : ''
            const stdout =
                err && typeof err === 'object' && 'stdout' in err
                    ? String((err as { stdout?: Buffer | string }).stdout ?? '')
                    : ''
            const message = err instanceof Error ? err.message : String(err)
            errors.push(
                `${container}: ${stderr.trim() || stdout.trim() || message || 'exec failed'}`
            )
        }
    }

    if (errors.length > 0) {
        console.error(
            `[runApiTinker] failed for ${containers.join(', ') || '(no containers)'}:\n${errors.join('\n')}`
        )
    }

    return false
}
