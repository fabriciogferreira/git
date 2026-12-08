#!/bin/sh
# Tests / Test Changed: testes de todos os repos que o card alterou.
# Problema: o gate era só o Pest do api-main; mudança em fronts/backoffice/
# landing/websocket/e2e passava sem teste. O wrapper roda o runner de cada repo
# alterado e grava um artefato único (lib/tests/ARTIFACT.md).
#
#   tests.sh            suite dos repos alterados → latest.json (fecha o gate)
#   tests.sh --changed  só o que cobre o diff     → changed.json (smoke)

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")/.." && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"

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

if [ ! -f "$CARDS_FILE" ]; then
    terminal_normal
    printf "Nenhum card registrado.\n"
    printf "Pressione Enter para continuar."
    read -r _
    exit 0
fi

printf 'olie\nBack\n' > "$PROJECT_MENU"
menu "$PROJECT_MENU" "$LABEL - Select project"
PROJECT="$MENU_RESULT"
[ "$PROJECT" = "Back" ] && exit 0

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
SAFE_CODE=$(printf '%s' "$CODE" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9._-' '_')
ART_JSON="$DATA_DIR/tests/$PROJECT/$SAFE_CODE/latest.json"
[ "$MODE" = "changed" ] && ART_JSON="$DATA_DIR/tests/$PROJECT/$SAFE_CODE/changed.json"

# Preferir bin do meta worktree do card (pest/config:clear unpushed).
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

terminal_normal
manager_banner "$PROJECT" "$CODE"
printf 'Projeto:  %s\n' "$PROJECT"
printf 'Card:     %s\n' "$CODE"
printf 'Modo:     %s\n' "$MODE"
printf 'Bin:      %s\n' "$HOST_CARD_TESTS_CMD"
printf 'Artefato: %s\n\n' "$ART_JSON"
printf 'Executando %s (repos alterados pelo card)...\n\n' "$LABEL"

# shellcheck disable=SC2086
bash "$HOST_CARD_TESTS_CMD" \
    --project "$PROJECT" \
    --code "$CODE" \
    $EXTRA
STATUS=$?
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
