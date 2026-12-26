#!/usr/bin/env bash
# Official worker defaults: mutation min(nproc-1, 22), coverage nproc-1, Pest 31, e2e 12.
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/../.." && pwd)"

fail() {
    echo "FAIL: $*" >&2
    exit 1
}

need() {
    local file="$1" pattern="$2"
    grep -Eq -- "$pattern" "$ROOT/$file" || fail "$file missing /$pattern/"
}

forbid() {
    local file="$1" pattern="$2"
    if grep -Eq -- "$pattern" "$ROOT/$file"; then
        fail "$file still has /$pattern/"
    fi
}

need bin/workvm-host-card-mutation 'min\(nproc-1, 22\)'
need bin/workvm-host-card-mutation 'n" -gt 22'
forbid bin/workvm-host-card-mutation 'n" -gt 24'
need bin/workvm-host-card-coverage 'nproc-1, sem teto'
forbid bin/workvm-host-card-mutation 'nproc-1, sem teto'
forbid bin/workvm-host-card-mutation 'n" -gt 18'
forbid bin/workvm-host-card-coverage 'n" -gt 18'
need bin/workvm-host-card-pest 'default_procs=31'
need lib/tests/run.py 'min\(os.cpu_count\(\) or 1, 31\)'
need olie/sandbox/host-card-pest-db.sh 'n" -gt 31'
need actions/tests.sh 'E2E_WORKERS=12'
need actions/tests.sh 'WORKVM_HOST_CARD_PEST_PROCESSES=31'
forbid actions/tests.sh 'WORKVM_HOST_CARD_PEST_PROCESSES=22'
forbid bin/workvm-host-card-pest 'default_procs=22'
forbid lib/tests/run.py 'min\(os.cpu_count\(\) or 1, 22\)'
forbid actions/tests.sh 'E2E_WORKERS=6'

need olie/sandbox/compose.e2e-host.yml 'E2E_WORKERS:-12'
need televisao/sandbox/compose.e2e-host.yml 'E2E_WORKERS:-12'
# Private suites are clones (not versioned in meta). Check the files when the clone exists.
need_if_present() {
    local file="$1" pattern="$2"
    [ -f "$ROOT/$file" ] || return 0
    need "$file" "$pattern"
}
forbid_if_present() {
    local file="$1" pattern="$2"
    [ -f "$ROOT/$file" ] || return 0
    forbid "$file" "$pattern"
}
need_if_present televisao/televisao-front-e2e/run.sh 'E2E_WORKERS:-12'
forbid_if_present televisao/televisao-front-e2e/run.sh 'E2E_WORKERS:-1[^0-9]'
need_if_present televisao/televisao-meet-front-e2e/run.sh 'E2E_WORKERS:-12'
need_if_present televisao/televisao-front-e2e/playwright.config.ts ': 12'
need_if_present televisao/televisao-meet-front-e2e/playwright.config.ts ': 12'
forbid_if_present televisao/televisao-front-e2e/playwright.config.ts ': 3,'
forbid_if_present televisao/televisao-meet-front-e2e/playwright.config.ts ': 3,'

need olie/prompts/workflow-policy/host.md 'E2E_WORKERS=12'
forbid olie/prompts/workflow-policy/host.md 'E2E_WORKERS=6'
need olie/prompts/mutation-testing.md 'min\(nproc-1, 22\)'
need olie/sandbox/ORCHESTRATION.md 'nproc-1`, sem teto'
need olie/sandbox/ORCHESTRATION.md 'OMP_NUM_THREADS=min\(nproc-1, 22\)'
need televisao/sandbox/ORCHESTRATION.md 'nproc-1, sem teto'
need televisao/sandbox/ORCHESTRATION.md 'min\(nproc-1, 22\)'
forbid olie/sandbox/ORCHESTRATION.md 'teto \*\*18\*\*'
forbid televisao/sandbox/ORCHESTRATION.md 'teto \*\*18\*\*'

# Locav host-card Pest is serial: sandbox has one test DB.
need lib/tests/run.py 'Serial: o banco de teste do sandbox é um só'

echo "ok worker defaults mutation-min-nproc-1-22/coverage-nproc-1/pest-31/e2e-12"
