#!/bin/sh
# Menu Finalize (autor → QA/CR): commitlint + gh PR + checklist + forms + move → artefato.
# Problema: handoff mecânico no chat do agente gastava tokens e pedia MCP/gh à mão.

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")/.." && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"

DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/project-card-manager"
CARDS_FILE="$DATA_DIR/cards.tsv"
HOST_CARD_PRE_QA_CMD="${HOST_CARD_PRE_QA_CMD:-$SCRIPT_DIR/bin/workvm-host-card-pre-qa}"

PROJECT_MENU=$(mktemp)
CARD_MENU=$(mktemp)
MODE_MENU=$(mktemp)

trap 'rm -f "$PROJECT_MENU" "$CARD_MENU" "$MODE_MENU"; terminal_cleanup' EXIT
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

if [ ! -f "$HOST_CARD_PRE_QA_CMD" ] && [ ! -x "$HOST_CARD_PRE_QA_CMD" ]; then
    terminal_normal
    printf "Wrapper Finalize não encontrado: %s\n" "$HOST_CARD_PRE_QA_CMD"
    read -r _
    exit 1
fi

printf 'olie\nBack\n' > "$PROJECT_MENU"
menu "$PROJECT_MENU" "Finalize - Select project"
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
menu "$CARD_MENU" "Finalize - Select card"
CODE="$MENU_RESULT"
[ "$CODE" = "Back" ] && exit 0

printf 'Apply (PR+checklist+move)\nDry-run (plan only)\nBack\n' > "$MODE_MENU"
menu "$MODE_MENU" "Finalize - Mode"
MODE="$MENU_RESULT"
[ "$MODE" = "Back" ] && exit 0

SAFE_CODE=$(printf '%s' "$CODE" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9._-' '_')
ART_JSON="$DATA_DIR/pre-qa/$PROJECT/$SAFE_CODE/latest.json"
ART_MD="$DATA_DIR/pre-qa/$PROJECT/$SAFE_CODE/latest.md"

EXTRA=""
case "$MODE" in
    Dry-run*) EXTRA="--dry-run" ;;
esac

# Docs (Postman) vêm do pre-qa-docs.json que o agente grava no "i run" do Pest
# (olie/prompts/tests-parallel.md). Sem o arquivo o Finalize não roda: antes, a
# opção "unknown" pulava o docs e obrigava a rodar o Finalize duas vezes.
DOCS_FILE="$HOME/git/olie/cards/$(printf '%s' "$CODE" | tr '[:lower:]' '[:upper:]')/pre-qa-docs.json"
if [ ! -f "$DOCS_FILE" ]; then
    terminal_normal
    printf 'pre-qa-docs.json ausente:\n  %s\n\n' "$DOCS_FILE"
    printf 'No chat: rode Pest full e mande "i run". O agente grava o arquivo.\n'
    printf 'Depois rode Finalize uma vez.\n\n'
    printf 'Pressione Enter para continuar.'
    read -r _
    exit 1
fi

terminal_normal
manager_banner "$PROJECT" "$CODE"
printf 'Projeto:  %s\n' "$PROJECT"
printf 'Card:     %s\n' "$CODE"
printf 'Docs:     %s\n' "$DOCS_FILE"
printf 'Mode:     %s\n' "$MODE"
printf 'Artefato: %s\n\n' "$ART_JSON"
printf 'Rodando Finalize (autor → QA/CR)...\n\n'

# shellcheck disable=SC2086
bash "$HOST_CARD_PRE_QA_CMD" \
    --project "$PROJECT" \
    --code "$CODE" \
    $EXTRA
STATUS=$?
manager_done_sound

printf '\n========================================\n'
if [ "$STATUS" -eq 0 ]; then
    printf 'Finalize OK.\n'
else
    printf 'Finalize precisa de trabalho (exit %s).\n' "$STATUS"
fi

if [ -f "$ART_MD" ]; then
    printf '\n--- latest.md ---\n'
    cat "$ART_MD"
    printf '\n-----------------\n'
fi

printf '\nJSON: %s\n' "$ART_JSON"
printf 'Cole no chat (finalize.md) — agente posta evidência / fecha gaps do artefato.\n'
printf '========================================\n\n'
printf 'Pressione Enter para continuar.'
read -r _
exit 0
