#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

# .env is optional
if [[ -f .env ]]; then
    set -a
    # shellcheck disable=SC1091
    source .env
    set +a
fi

# Playwright image runs as pwuser (uid 1000). Bind-mounted report dirs must be writable.
mkdir -p test-results playwright-report
chmod -R a+rwX test-results playwright-report 2>/dev/null || true

if ! curl -fsS --connect-timeout 2 "${E2E_BASE_URL:-http://localhost:3001}/" >/dev/null 2>&1; then
    echo "televisao-meet-front not reachable at ${E2E_BASE_URL:-http://localhost:3001}."
    echo "Start the stack first:"
    echo "  cd \"\${GIT_ROOT:-\$HOME/git}/televisao/televisao-api\" && docker compose up -d"
    exit 1
fi

# Host-card: E2E_COMPOSE_PROJECT=hc-<id> → hc-<id>-televisao-meet-front-e2e-1.
compose_project="${E2E_COMPOSE_PROJECT:-}"
if [[ -n "$compose_project" ]]; then
    compose_service="${E2E_COMPOSE_SERVICE:-televisao-meet-front-e2e}"
else
    compose_service="${E2E_COMPOSE_SERVICE:-e2e}"
fi

if [[ -n "$compose_project" ]]; then
    # docker exec has no -T (that flag is compose exec). Docker 29 rejects -T.
    docker exec -u pwuser \
        -e E2E_BASE_URL \
        -e E2E_MEET_ROOM \
        -e E2E_WORKERS="${E2E_WORKERS:-12}" \
        "${compose_project}-${compose_service}-1" \
        npx playwright test --project=chromium "$@"
else
    if [[ "${E2E_SKIP_COMPOSE:-0}" != "1" ]]; then
        docker compose up -d --build
    fi
    docker compose exec -T -u pwuser \
        -e E2E_WORKERS="${E2E_WORKERS:-12}" \
        "$compose_service" npx playwright test --project=chromium "$@"
fi
