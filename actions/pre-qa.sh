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

if [ ! -f "$HOST_CARD_PRE_QA_CMD" ] && [ ! -x "$HOST_CARD_PRE_QA_CMD" ]; then
    terminal_normal
    printf "Wrapper Finalize não encontrado: %s\n" "$HOST_CARD_PRE_QA_CMD"
    read -r _
    exit 1
fi

printf 'olie\nlocav\ntelevisao\nBack\n' > "$PROJECT_MENU"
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

SAFE_CODE=$(printf '%s' "$CODE" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9._-' '_')
ART_JSON="$DATA_DIR/pre-qa/$PROJECT/$SAFE_CODE/latest.json"
ART_MD="$DATA_DIR/pre-qa/$PROJECT/$SAFE_CODE/latest.md"

# Docs do Olie: o Python recusa a saída do autor se faltar pre-qa-docs.json.
# Review (QA/CR, produção) não depende desse arquivo.
DOCS_FILE=""
if [ "$PROJECT" = "olie" ]; then
    CODE_UPPER=$(printf '%s' "$CODE" | tr '[:lower:]' '[:upper:]')
    for candidate in \
        "$SCRIPT_DIR/olie/cards/$CODE_UPPER/pre-qa-docs.json" \
        "$HOME/git/olie/cards/$CODE_UPPER/pre-qa-docs.json"
    do
        if [ -f "$candidate" ]; then
            DOCS_FILE=$candidate
            break
        fi
    done
fi

terminal_normal
manager_banner "$PROJECT" "$CODE"
printf 'Projeto:  %s\n' "$PROJECT"
printf 'Card:     %s\n' "$CODE"
if [ "$PROJECT" = "olie" ]; then
    printf 'Docs:     %s\n' "$DOCS_FILE"
fi
printf 'Artefato: %s\n\n' "$ART_JSON"
printf 'Rodando Finalize...\n\n'

bash "$HOST_CARD_PRE_QA_CMD" \
    --project "$PROJECT" \
    --code "$CODE"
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
PROMPT_FILE="finalize.md"
if [ "$PROJECT" != "olie" ]; then
    PROMPT_FILE="pre-qa.md"
fi
printf 'Cole no chat (%s/prompts/%s) — agente posta evidência / fecha gaps do artefato.\n' "$PROJECT" "$PROMPT_FILE"
printf '========================================\n\n'
printf 'Pressione Enter para continuar.'
read -r _
exit 0
