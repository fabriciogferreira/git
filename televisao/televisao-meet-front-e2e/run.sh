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

# Manager Tests may set E2E_SKIP_COMPOSE=1 after ensure already brought the runner up.
if [[ "${E2E_SKIP_COMPOSE:-0}" != "1" ]]; then
    docker compose up -d --build
fi
docker compose exec -T -u pwuser e2e npx playwright test --project=chromium "$@"
