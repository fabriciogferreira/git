#!/usr/bin/env bash
# Collect Chromium JS coverage while running Playwright specs.
# Writes test-results/coverage/{latest.json,latest.md,html/,lcov.info}.
#
# Usage (same args as ./run.sh):
#   ./run-coverage.sh tests/features/funnel-configuration-screen.baseline.spec.ts
#   ./run-coverage.sh --project=chromium tests/features/channels.baseline.spec.ts
#
# Then tell the agent: i run
# (it reads test-results/coverage/latest.json)

set -euo pipefail

cd "$(dirname "$0")"

if [[ -f .env ]]; then
    set -a
    # shellcheck disable=SC1091
    source .env
    set +a
fi

mkdir -p test-results/.auth playwright-report test-results/coverage
# Fresh dump dir so latest.json reflects this run only.
rm -rf test-results/coverage/raw test-results/coverage/html
mkdir -p test-results/coverage/raw test-results/coverage/html
chmod -R a+rwX test-results playwright-report 2>/dev/null || true

WORKSPACE_DIR="${OLIE_WORKSPACE_DIR:-$(cd .. && pwd)}"
WORKSPACE_COMPOSE="$WORKSPACE_DIR/docker-compose.yml"
NETWORK="${OLIE_DOCKER_NETWORK:-docker-workspace_olie-network}"

export E2E_COVERAGE=1

ensure_coverage_deps() {
    local compose_file=$1
    # Image built before these deps → install once into the running container.
    if ! docker compose -f "$compose_file" exec -T -u pwuser e2e \
        node -e "require('v8-to-istanbul'); require('istanbul-lib-coverage')" \
        >/dev/null 2>&1; then
        echo "Installing coverage npm deps in olie-e2e container..."
        docker compose -f "$compose_file" exec -T -u pwuser e2e \
            npm install --no-fund --no-audit \
            v8-to-istanbul istanbul-lib-coverage istanbul-lib-report istanbul-reports
    fi
}

run_in_e2e() {
    local compose_file=$1
    ensure_coverage_deps "$compose_file"
    docker compose -f "$compose_file" exec -T -u pwuser \
        -e E2E_COVERAGE=1 \
        -e E2E_COVERAGE_INCLUDE="${E2E_COVERAGE_INCLUDE:-}" \
        -e E2E_COVERAGE_EXCLUDE="${E2E_COVERAGE_EXCLUDE:-}" \
        e2e npx playwright test \
        --project=chromium --project=chromium-auth "$@"
}

if [[ -f "$WORKSPACE_COMPOSE" ]]; then
    if ! docker network inspect "$NETWORK" >/dev/null 2>&1; then
        echo "Starting workvm Olie stack (includes olie-e2e)..."
        docker compose -f "$WORKSPACE_COMPOSE" up -d
    else
        docker compose -f "$WORKSPACE_COMPOSE" up -d e2e --build
    fi
    run_in_e2e "$WORKSPACE_COMPOSE" "$@"
    echo ""
    echo "Coverage artifact: $(pwd)/test-results/coverage/latest.json"
    echo "HTML report:       $(pwd)/test-results/coverage/html/index.html"
    echo "Tell the agent: i run"
    exit 0
fi

if ! docker network inspect "$NETWORK" >/dev/null 2>&1; then
    echo "Docker network not found. Start the stack first:"
    echo "  cd .. && docker compose up -d"
    exit 1
fi

docker compose up -d --build
run_in_e2e "$(pwd)/docker-compose.yml" "$@"
echo ""
echo "Coverage artifact: $(pwd)/test-results/coverage/latest.json"
echo "HTML report:       $(pwd)/test-results/coverage/html/index.html"
echo "Tell the agent: i run"
