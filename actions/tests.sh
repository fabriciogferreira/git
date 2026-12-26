#!/bin/sh
# Tests / Test Changed: testes de todos os repos que o card alterou.
# Problema: o gate era só o Pest do api-main; mudança em fronts/backoffice/
# landing/websocket/e2e passava sem teste. O wrapper roda o runner de cada repo
# alterado e grava um artefato único (lib/tests/ARTIFACT.md).
#
# Também: no terminal integrado do Cursor o runner vive no cgroup
# app-cursor-*.scope. Pest(22)+Playwright(E2E_WORKERS=12) estoura RAM e o
# Electron morre → todas as janelas fecham e o docker exec do e2e morre junto.
# Por isso o menu lança o wrapper num transient systemd --user (fora do
# Cursor), com caps conservadores, a menos que WORKVM_TESTS_FOREGROUND=1.
#
#   tests.sh            suite dos repos alterados → latest.json (fecha o gate)
#   tests.sh --changed  só o que cobre o diff     → changed.json (smoke)

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")/.." && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"
. "$SCRIPT_DIR/lib/manager-projects.sh"

MODE=full
LABEL="Tests"
EXTRA=""
if [ "${1:-}" = "--changed" ]; then
    MODE=changed
    LABEL="Test Changed"
    EXTRA="--changed"
fi

DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/project-card-manager"
CARDS_FILE="$DATA_DIR/cards.tsv"
HOST_CARD_TESTS_CMD="${HOST_CARD_TESTS_CMD:-$SCRIPT_DIR/bin/workvm-host-card-tests}"

PROJECT_MENU=$(mktemp)
CARD_MENU=$(mktemp)

trap 'rm -f "$PROJECT_MENU" "$CARD_MENU"; terminal_cleanup' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

terminal_init

# Opbed não tem cards; o código padrão é o próprio projeto.
printf 'olie\nlocav\ntelevisao\nopbed\nBack\n' > "$PROJECT_MENU"
menu "$PROJECT_MENU" "$LABEL - Select project"
PROJECT="$MENU_RESULT"
[ "$PROJECT" = "Back" ] && exit 0

if manager_project_has_cards "$PROJECT"; then
    if [ ! -f "$CARDS_FILE" ]; then
        terminal_normal
        printf "Nenhum card registrado.\n"
        printf "Pressione Enter para continuar."
        read -r _
        exit 0
    fi

    awk -F '\t' -v project="$PROJECT" '
        $1 == project && $2 != "" { print $2 }
    ' "$CARDS_FILE" > "$CARD_MENU"

    if [ ! -s "$CARD_MENU" ]; then
        terminal_normal
        printf "Nenhum card registrado para %s.\n" "$PROJECT"
        printf "Pressione Enter para continuar."
        read -r _
        exit 0
    fi

    printf 'Back\n' >> "$CARD_MENU"
    menu "$CARD_MENU" "$LABEL - Select card"
    CODE="$MENU_RESULT"
    [ "$CODE" = "Back" ] && exit 0

    # Mesmo código maiúsculo do Card Spec / cards.tsv do Open.
    CODE=$(printf '%s' "$CODE" | tr '[:lower:]' '[:upper:]')
else
    CODE=$(manager_project_default_code "$PROJECT") || {
        terminal_normal
        printf "Projeto sem Tests: %s\n" "$PROJECT"
        printf "Pressione Enter para continuar."
        read -r _
        exit 1
    }
fi
SAFE_CODE=$(printf '%s' "$CODE" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9._-' '_')
ART_JSON="$DATA_DIR/tests/$PROJECT/$SAFE_CODE/latest.json"
[ "$MODE" = "changed" ] && ART_JSON="$DATA_DIR/tests/$PROJECT/$SAFE_CODE/changed.json"

# Preferir bin do meta worktree do card (pest/config:clear+route:clear unpushed).
# host-card.sh é bash — não source direto neste #!/bin/sh.
HOST_CARD_TESTS_CMD=$(
    bash -c '
        set -euo pipefail
        ROOT="$1"; PROJECT="$2"; CODE="$3"; FALLBACK="$4"
        source "$ROOT/lib/host-card.sh"
        if ! declare -F workvm_host_card_prefer_meta_file >/dev/null 2>&1; then
            printf "%s\n" "$FALLBACK"
            exit 0
        fi
        ID="$(workvm_host_card_id "$PROJECT" "$CODE")"
        workvm_host_card_prefer_meta_file "$PROJECT" "$ID" \
            "bin/workvm-host-card-tests" "$FALLBACK"
    ' _ "$SCRIPT_DIR" "$PROJECT" "$CODE" "$HOST_CARD_TESTS_CMD"
) || HOST_CARD_TESTS_CMD="${HOST_CARD_TESTS_CMD:-$SCRIPT_DIR/bin/workvm-host-card-tests}"

if [ ! -f "$HOST_CARD_TESTS_CMD" ]; then
    terminal_normal
    printf "Wrapper Tests não encontrado: %s\n" "$HOST_CARD_TESTS_CMD"
    printf "Pressione Enter para continuar."
    read -r _
    exit 1
fi

# Caps oficiais quando a env está vazia: e2e 12, Pest 31. Override livre.
# Pest 31 = teto do workvm-host-card-pest (i9-13900K, nproc=32).
# e2e 12 = default do compose.e2e-host.yml (Olie e Televisão).
if [ -z "${E2E_WORKERS:-}" ]; then
    E2E_WORKERS=12
fi
if [ -z "${WORKVM_HOST_CARD_PEST_PROCESSES:-}" ]; then
    WORKVM_HOST_CARD_PEST_PROCESSES=31
fi
export E2E_WORKERS
export WORKVM_HOST_CARD_PEST_PROCESSES

ART_DIR="$DATA_DIR/tests/$PROJECT/$SAFE_CODE"
mkdir -p "$ART_DIR"
RUN_LOG="$ART_DIR/manager-run.log"
RUN_EXIT="$ART_DIR/manager-run.exit"
UNIT="workvm-pcm-tests-${PROJECT}-${SAFE_CODE}"
# systemd unit: só [a-z0-9._@-]
UNIT=$(printf '%s' "$UNIT" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9._@-' '-')

terminal_normal
manager_banner "$PROJECT" "$CODE"
printf 'Projeto:  %s\n' "$PROJECT"
printf 'Card:     %s\n' "$CODE"
printf 'Modo:     %s\n' "$MODE"
printf 'Bin:      %s\n' "$HOST_CARD_TESTS_CMD"
printf 'Artefato: %s\n' "$ART_JSON"
printf 'E2E_WORKERS=%s  WORKVM_HOST_CARD_PEST_PROCESSES=%s\n\n' \
    "$E2E_WORKERS" "$WORKVM_HOST_CARD_PEST_PROCESSES"

run_tests_foreground() {
    # shellcheck disable=SC2086
    bash "$HOST_CARD_TESTS_CMD" \
        --project "$PROJECT" \
        --code "$CODE" \
        $EXTRA
}

run_tests_detached() {
    if systemctl --user is-active --quiet "$UNIT.service" 2>/dev/null \
        || systemctl --user is-activating --quiet "$UNIT.service" 2>/dev/null; then
        printf 'Já há um Tests neste card (%s).\n' "$UNIT"
        printf 'Aguarde ou: systemctl --user stop %s.service\n' "$UNIT"
        return 1
    fi
    systemctl --user reset-failed "$UNIT.service" 2>/dev/null || true
    rm -f "$RUN_EXIT"
    : > "$RUN_LOG"

    # Transient service no user.slice — sobrevive se o Cursor (app-cursor-*.scope) morrer.
    systemd-run --user \
        --unit="$UNIT" \
        --collect \
        --working-directory="$SCRIPT_DIR" \
        --setenv=HOME="$HOME" \
        --setenv=USER="${USER:-}" \
        --setenv=PATH="$PATH" \
        --setenv=XDG_RUNTIME_DIR="${XDG_RUNTIME_DIR:-}" \
        --setenv=XDG_DATA_HOME="${XDG_DATA_HOME:-$HOME/.local/share}" \
        --setenv=E2E_WORKERS="$E2E_WORKERS" \
        --setenv=WORKVM_HOST_CARD_PEST_PROCESSES="$WORKVM_HOST_CARD_PEST_PROCESSES" \
        --setenv=E2E_SUITE="${E2E_SUITE:-}" \
        /bin/bash -c '
            set +e
            cmd=$1; project=$2; code=$3; extra=$4; log=$5; exitf=$6
            if [ -n "$extra" ]; then
                bash "$cmd" --project "$project" --code "$code" "$extra" >>"$log" 2>&1
            else
                bash "$cmd" --project "$project" --code "$code" >>"$log" 2>&1
            fi
            ec=$?
            printf "%s\n" "$ec" >"$exitf"
            exit "$ec"
        ' bash "$HOST_CARD_TESTS_CMD" "$PROJECT" "$CODE" "$EXTRA" "$RUN_LOG" "$RUN_EXIT" \
        || true

    printf 'Executando %s fora do cgroup do Cursor (unit %s).\n' "$LABEL" "$UNIT"
    printf 'Se o Cursor fechar, o gate continua. Log: %s\n\n' "$RUN_LOG"

    # Espelha o log no terminal do manager enquanto a unit roda.
    tail -n +1 -F "$RUN_LOG" 2>/dev/null &
    TAIL_PID=$!
    # shellcheck disable=SC2064
    trap "kill $TAIL_PID 2>/dev/null || true; rm -f \"$PROJECT_MENU\" \"$CARD_MENU\"; terminal_cleanup" EXIT

    waited=0
    while [ ! -f "$RUN_EXIT" ]; do
        if ! systemctl --user is-active --quiet "$UNIT.service" 2>/dev/null \
            && ! systemctl --user is-activating --quiet "$UNIT.service" 2>/dev/null; then
            # Unit sumiu (--collect) ou falhou ao subir — dá um tempo ao .exit
            slept=0
            while [ ! -f "$RUN_EXIT" ] && [ "$slept" -lt 20 ]; do
                sleep 0.25
                slept=$((slept + 1))
            done
            break
        fi
        sleep 1
        waited=$((waited + 1))
        # Evita hang infinito se a unit travar sem gravar .exit
        if [ "$waited" -ge 7200 ]; then
            printf '\nTimeout (2h) aguardando %s — confira: systemctl --user status %s.service\n' \
                "$UNIT" "$UNIT"
            kill "$TAIL_PID" 2>/dev/null || true
            return 124
        fi
    done

    kill "$TAIL_PID" 2>/dev/null || true
    wait "$TAIL_PID" 2>/dev/null || true
    # Restaura trap original do script
    trap 'rm -f "$PROJECT_MENU" "$CARD_MENU"; terminal_cleanup' EXIT

    if [ -f "$RUN_EXIT" ]; then
        read -r STATUS < "$RUN_EXIT" || STATUS=1
    else
        STATUS=1
        printf '\nSem %s — a unit provavelmente não subiu (systemd-run / journalctl --user -u %s).\n' \
            "$RUN_EXIT" "$UNIT"
    fi
    return "${STATUS:-1}"
}

printf 'Executando %s (repos alterados pelo card)...\n\n' "$LABEL"

if [ "${WORKVM_TESTS_FOREGROUND:-0}" = "1" ]; then
    printf '(WORKVM_TESTS_FOREGROUND=1 — no cgroup do terminal atual)\n\n'
    run_tests_foreground
    STATUS=$?
elif ! command -v systemd-run >/dev/null 2>&1; then
    printf '(systemd-run ausente — foreground)\n\n'
    run_tests_foreground
    STATUS=$?
else
    run_tests_detached
    STATUS=$?
fi

manager_done_sound

printf '\n========================================\n'
if [ "$STATUS" -eq 0 ]; then
    printf '%s OK.\n' "$LABEL"
    if [ "$MODE" = "full" ]; then
        printf 'Próximo: Typecheck no menu. O pre-qa-docs.json espera os dois verdes.\n'
    fi
else
    printf '%s precisa de trabalho (exit %s).\n' "$LABEL" "$STATUS"
    printf 'Cole o JSON no chat se precisar que o agente arrume os fails.\n'
fi
printf 'JSON: %s\n' "$ART_JSON"
printf '========================================\n\n'

printf 'Pressione Enter para continuar.'
read -r _

exit 0
