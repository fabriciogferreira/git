#!/bin/sh
# Menu Typecheck: checagem de tipo depois de Tests.
# Problema: o prompt rodava PHPStan/vue-tsc e gastava token.

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")/.." && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"
. "$SCRIPT_DIR/lib/manager-projects.sh"

DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/project-card-manager"
CARDS_FILE="$DATA_DIR/cards.tsv"
HOST_CARD_TYPECHECK_CMD="${HOST_CARD_TYPECHECK_CMD:-$SCRIPT_DIR/bin/workvm-host-card-typecheck}"

PROJECT_MENU=$(mktemp)
CARD_MENU=$(mktemp)

trap 'rm -f "$PROJECT_MENU" "$CARD_MENU"; terminal_cleanup' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

terminal_init

if [ ! -f "$HOST_CARD_TYPECHECK_CMD" ]; then
    terminal_normal
    printf "Wrapper Typecheck não encontrado: %s\n" "$HOST_CARD_TYPECHECK_CMD"
    printf "Pressione Enter para continuar."
    read -r _
    exit 1
fi

# Opbed não tem cards; o código padrão é o próprio projeto.
printf 'olie\nlocav\ntelevisao\nopbed\nBack\n' > "$PROJECT_MENU"
menu "$PROJECT_MENU" "Typecheck - Select project"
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
    menu "$CARD_MENU" "Typecheck - Select card"
    CODE="$MENU_RESULT"
    [ "$CODE" = "Back" ] && exit 0

    CODE=$(printf '%s' "$CODE" | tr '[:lower:]' '[:upper:]')
else
    CODE=$(manager_project_default_code "$PROJECT") || {
        terminal_normal
        printf "Projeto sem Typecheck: %s\n" "$PROJECT"
        printf "Pressione Enter para continuar."
        read -r _
        exit 1
    }
fi
SAFE_CODE=$(printf '%s' "$CODE" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9._-' '_')
ART_JSON="$DATA_DIR/typecheck/$PROJECT/$SAFE_CODE/latest.json"

terminal_normal
manager_banner "$PROJECT" "$CODE"
printf 'Projeto:  %s\n' "$PROJECT"
printf 'Card:     %s\n' "$CODE"
printf 'Artefato: %s\n\n' "$ART_JSON"
printf 'Checando tipos dos repos alterados...\n\n'

# Preferir o bin do meta do card, como o menu Tests, para correções ainda não publicadas.
HOST_CARD_TYPECHECK_CMD=$(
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
            "bin/workvm-host-card-typecheck" "$FALLBACK"
    ' _ "$SCRIPT_DIR" "$PROJECT" "$CODE" "$HOST_CARD_TYPECHECK_CMD"
) || HOST_CARD_TYPECHECK_CMD="${HOST_CARD_TYPECHECK_CMD:-$SCRIPT_DIR/bin/workvm-host-card-typecheck}"

bash "$HOST_CARD_TYPECHECK_CMD" \
    --project "$PROJECT" \
    --code "$CODE"
STATUS=$?
manager_done_sound

printf '\n========================================\n'
if [ "$STATUS" -eq 0 ]; then
    printf 'Typecheck OK.\n'
    if [ "$PROJECT" = "opbed" ]; then
        printf 'Mande "i run" no chat para seguir o fluxo (finalize).\n'
    else
        printf 'Cole typecheck.md no chat (ou mande "i run") para seguir.\n'
    fi
else
    printf 'Typecheck precisa de trabalho (exit %s).\n' "$STATUS"
    printf 'Cole typecheck.md no chat: o agente corrige o que o JSON listar.\n'
fi
printf 'JSON: %s\n' "$ART_JSON"
printf '========================================\n\n'
printf 'Pressione Enter para continuar.'
read -r _
exit "$STATUS"
