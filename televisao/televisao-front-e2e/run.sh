#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

# .env is optional — defaults: super@super.super / password (UserSeeder local)
if [[ -f .env ]]; then
    set -a
    # shellcheck disable=SC1091
    source .env
    set +a
fi

# Playwright image runs as pwuser (uid 1000). Bind-mounted report dirs must be writable.
mkdir -p test-results playwright-report
chmod -R a+rwX test-results playwright-report 2>/dev/null || true

if ! curl -fsS --connect-timeout 2 "${E2E_BASE_URL:-http://localhost:3000}/login" >/dev/null 2>&1; then
    echo "televisao-front not reachable at ${E2E_BASE_URL:-http://localhost:3000}."
    echo "Start the stack first:"
    echo "  cd \"\${GIT_ROOT:-\$HOME/git}/televisao/televisao-api\" && docker compose up -d"
    exit 1
fi

# Fresh ended consultations for checkout E2E (smoke/TV-203 vs mutating flow).
if [[ -z "${E2E_CHECKOUT_CONSULTATION_ID:-}" ]] || [[ "${E2E_SEED_CHECKOUT:-1}" == "1" ]]; then
    echo "→ seeding ended consultation for doctor checkout smoke/TV-203 E2E"
    E2E_CHECKOUT_CONSULTATION_ID="$(./scripts/seed-ended-consultation.sh)"
    export E2E_CHECKOUT_CONSULTATION_ID
    echo "  consultation: ${E2E_CHECKOUT_CONSULTATION_ID}"
fi
if [[ -z "${E2E_CHECKOUT_FLOW_CONSULTATION_ID:-}" ]] || [[ "${E2E_SEED_CHECKOUT:-1}" == "1" ]]; then
    echo "→ seeding ended consultation for TV-205 checkout flow E2E"
    E2E_CHECKOUT_FLOW_CONSULTATION_ID="$(./scripts/seed-ended-consultation.sh)"
    export E2E_CHECKOUT_FLOW_CONSULTATION_ID
    echo "  flow consultation: ${E2E_CHECKOUT_FLOW_CONSULTATION_ID}"
fi

# TV-232: in-progress consultation so "Nova receita" stays locked until ended_at is set.
if [[ -z "${E2E_OPEN_CONSULTATION_ID:-}" ]] || [[ "${E2E_SEED_OPEN_CONSULTATION:-1}" == "1" ]]; then
    echo "→ seeding open consultation for TV-232 locked prescription E2E"
    E2E_OPEN_CONSULTATION_ID="$(./scripts/seed-open-consultation.sh)"
    export E2E_OPEN_CONSULTATION_ID
    echo "  consultation: ${E2E_OPEN_CONSULTATION_ID}"
fi

# TV-201 join window: inside (now+5min) and outside (now+20min) for doctor1.
if [[ -z "${E2E_JOIN_MEETING_INSIDE_ID:-}" ]] || [[ -z "${E2E_JOIN_MEETING_OUTSIDE_ID:-}" ]] || [[ "${E2E_SEED_JOIN_MEETING:-1}" == "1" ]]; then
    echo "→ seeding join-window consultations for TV-201 E2E"
    join_seed="$(./scripts/seed-join-meeting-window.sh)"
    E2E_JOIN_MEETING_INSIDE_ID="${join_seed%% *}"
    E2E_JOIN_MEETING_OUTSIDE_ID="${join_seed##* }"
    export E2E_JOIN_MEETING_INSIDE_ID E2E_JOIN_MEETING_OUTSIDE_ID
    echo "  inside: ${E2E_JOIN_MEETING_INSIDE_ID}"
    echo "  outside: ${E2E_JOIN_MEETING_OUTSIDE_ID}"
fi

# TV-190 Autentique signed-document link on consultation view.
if [[ -z "${E2E_AUTENTIQUE_LINK_CONSULTATION_ID:-}" ]] || [[ -z "${E2E_AUTENTIQUE_LINK_PRESCRIPTION_ID:-}" ]] || [[ "${E2E_SEED_AUTENTIQUE_LINK:-1}" == "1" ]]; then
    echo "→ seeding signed prescription for TV-190 Autentique link E2E"
    autentique_seed="$(./scripts/seed-signed-prescription-autentique.sh)"
    E2E_AUTENTIQUE_LINK_CONSULTATION_ID="${autentique_seed%% *}"
    E2E_AUTENTIQUE_LINK_PRESCRIPTION_ID="${autentique_seed##* }"
    export E2E_AUTENTIQUE_LINK_CONSULTATION_ID E2E_AUTENTIQUE_LINK_PRESCRIPTION_ID
    echo "  consultation: ${E2E_AUTENTIQUE_LINK_CONSULTATION_ID}"
    echo "  prescription: ${E2E_AUTENTIQUE_LINK_PRESCRIPTION_ID}"
fi

# TV-189 signature waiting UI + success toast (Autentique mocked in the spec).
if [[ -z "${E2E_TV189_CONSULTATION_ID:-}" ]] || [[ -z "${E2E_TV189_PRESCRIPTION_ID:-}" ]] || [[ "${E2E_SEED_TV189:-1}" == "1" ]]; then
    echo "→ seeding pending prescription signature for TV-189 E2E"
    tv189_seed="$(./scripts/seed-pending-prescription-signature.sh)"
    E2E_TV189_CONSULTATION_ID="${tv189_seed%% *}"
    E2E_TV189_PRESCRIPTION_ID="${tv189_seed##* }"
    export E2E_TV189_CONSULTATION_ID E2E_TV189_PRESCRIPTION_ID
    echo "  consultation: ${E2E_TV189_CONSULTATION_ID}"
    echo "  prescription: ${E2E_TV189_PRESCRIPTION_ID}"
fi


# TV-16 support chat: reset clinic-admin chat + isolation marker on another clinic.
if [[ -z "${E2E_SUPPORT_CHAT_ISOLATION_MARKER:-}" ]] || [[ "${E2E_SEED_SUPPORT_CHAT:-1}" == "1" ]]; then
    echo "→ resetting support chat for TV-16 E2E"
    E2E_SUPPORT_CHAT_ISOLATION_MARKER="$(./scripts/seed-support-chat-reset.sh)"
    export E2E_SUPPORT_CHAT_ISOLATION_MARKER
    echo "  isolation marker: ${E2E_SUPPORT_CHAT_ISOLATION_MARKER}"
fi

# TV-255 cancel prescription dialog + cancelled badge on consultation view.
if [[ -z "${E2E_CANCEL_PRESCRIPTION_CONSULTATION_ID:-}" ]] || [[ -z "${E2E_CANCEL_PRESCRIPTION_ID:-}" ]] || [[ "${E2E_SEED_CANCEL_PRESCRIPTION:-1}" == "1" ]]; then
    echo "→ seeding active prescription for TV-255 cancel E2E"
    cancel_seed="$(./scripts/seed-cancel-prescription.sh)"
    E2E_CANCEL_PRESCRIPTION_CONSULTATION_ID="${cancel_seed%% *}"
    E2E_CANCEL_PRESCRIPTION_ID="${cancel_seed##* }"
    export E2E_CANCEL_PRESCRIPTION_CONSULTATION_ID E2E_CANCEL_PRESCRIPTION_ID
    echo "  consultation: ${E2E_CANCEL_PRESCRIPTION_CONSULTATION_ID}"
    echo "  prescription: ${E2E_CANCEL_PRESCRIPTION_ID}"
fi

# Host-card: E2E_COMPOSE_PROJECT=hc-<id> → hc-<id>-televisao-front-e2e-1.
# Login: docker compose nesta pasta (container_name televisao-front-e2e).
compose_project="${E2E_COMPOSE_PROJECT:-}"
if [[ -n "$compose_project" ]]; then
    compose_service="${E2E_COMPOSE_SERVICE:-televisao-front-e2e}"
else
    compose_service="${E2E_COMPOSE_SERVICE:-e2e}"
fi
pw_env=(
    -e TZ=America/Sao_Paulo
    -e E2E_BASE_URL
    -e E2E_API_URL
    -e E2E_CHECKOUT_CONSULTATION_ID
    -e E2E_CHECKOUT_FLOW_CONSULTATION_ID
    -e E2E_OPEN_CONSULTATION_ID
    -e E2E_JOIN_MEETING_INSIDE_ID
    -e E2E_JOIN_MEETING_OUTSIDE_ID
    -e E2E_AUTENTIQUE_LINK_CONSULTATION_ID
    -e E2E_AUTENTIQUE_LINK_PRESCRIPTION_ID
    -e E2E_TV189_CONSULTATION_ID
    -e E2E_TV189_PRESCRIPTION_ID
    -e E2E_SUPPORT_CHAT_ISOLATION_MARKER
    -e E2E_CANCEL_PRESCRIPTION_CONSULTATION_ID
    -e E2E_CANCEL_PRESCRIPTION_ID
    -e E2E_DOCTOR_USER="${E2E_DOCTOR_USER:-doctor1@doctor.test}"
    -e E2E_DOCTOR_PASSWORD="${E2E_DOCTOR_PASSWORD:-password}"
    -e E2E_CLINIC_ADMIN_USER="${E2E_CLINIC_ADMIN_USER:-clinic-admin@clinic.com}"
    -e E2E_CLINIC_ADMIN_PASSWORD="${E2E_CLINIC_ADMIN_PASSWORD:-password}"
    -e E2E_WORKERS="${E2E_WORKERS:-12}"
)

if [[ -n "$compose_project" ]]; then
    # docker exec has no -T (that flag is compose exec). Docker 29 rejects -T.
    docker exec -u pwuser "${pw_env[@]}" \
        "${compose_project}-${compose_service}-1" \
        npx playwright test --project=chromium "$@"
else
    if [[ "${E2E_SKIP_COMPOSE:-0}" != "1" ]]; then
        docker compose up -d --build
    fi
    docker compose exec -T -u pwuser "${pw_env[@]}" \
        "$compose_service" npx playwright test --project=chromium "$@"
fi
