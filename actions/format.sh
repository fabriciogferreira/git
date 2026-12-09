#!/bin/sh
# Menu Format: Pint ou PHP CS Fixer e o commit de estilo.
# Problema: o prompt formatava o PHP e gastava token.

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")/.." && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"

DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/project-card-manager"
CARDS_FILE="$DATA_DIR/cards.tsv"
HOST_CARD_FORMAT_CMD="${HOST_CARD_FORMAT_CMD:-$SCRIPT_DIR/bin/workvm-host-card-format}"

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

printf 'olie\nlocav\ntelevisao\nBack\n' > "$PROJECT_MENU"
menu "$PROJECT_MENU" "Format - Select project"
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
menu "$CARD_MENU" "Format - Select card"
CODE="$MENU_RESULT"
[ "$CODE" = "Back" ] && exit 0

CODE=$(printf '%s' "$CODE" | tr '[:lower:]' '[:upper:]')

# Prefer bin do meta do card (TV backend vs Olie app).
HOST_CARD_FORMAT_CMD=$(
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
            "bin/workvm-host-card-format" "$FALLBACK"
    ' _ "$SCRIPT_DIR" "$PROJECT" "$CODE" "$HOST_CARD_FORMAT_CMD"
) || HOST_CARD_FORMAT_CMD="${HOST_CARD_FORMAT_CMD:-$SCRIPT_DIR/bin/workvm-host-card-format}"

if [ ! -f "$HOST_CARD_FORMAT_CMD" ] && [ ! -x "$HOST_CARD_FORMAT_CMD" ]; then
    terminal_normal
    printf "Wrapper Format não encontrado: %s\n" "$HOST_CARD_FORMAT_CMD"
    read -r _
    exit 1
fi

terminal_normal
manager_banner "$PROJECT" "$CODE"
printf 'Projeto: %s\n' "$PROJECT"
printf 'Card:    %s\n\n' "$CODE"

bash "$HOST_CARD_FORMAT_CMD" \
    --project "$PROJECT" \
    --code "$CODE"
STATUS=$?
manager_done_sound

printf '\n========================================\n'
if [ "$STATUS" -eq 0 ]; then
    printf 'Format OK.\n'
else
    printf 'Format falhou (exit %s).\n' "$STATUS"
fi
printf '========================================\n\n'
printf 'Pressione Enter para continuar.'
read -r _
exit "$STATUS"
