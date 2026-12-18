#!/bin/sh
# Menu Prepare: primeira ação. Deixa o card pronto para o prompt e roda Card Spec.
# Problema: Corrigir, Em progresso e QA/CR pediam move ou timer dentro do paste;
# depois ainda faltava Card Spec manual antes do prompt.
# Assignee vazio: o wrapper preenche com o usuário autenticado antes de agir.
# Locav/TV em QA/CR: se não sou assignee e não estou em Revisor(es), adiciona-me.

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")/.." && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"

DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/project-card-manager"
CARDS_FILE="$DATA_DIR/cards.tsv"
HOST_CARD_PREPARE_CMD="${HOST_CARD_PREPARE_CMD:-$SCRIPT_DIR/bin/workvm-host-card-prepare}"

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

if [ ! -f "$HOST_CARD_PREPARE_CMD" ] && [ ! -x "$HOST_CARD_PREPARE_CMD" ]; then
    terminal_normal
    printf "Wrapper Prepare não encontrado: %s\n" "$HOST_CARD_PREPARE_CMD"
    read -r _
    exit 1
fi

# Mesmo escopo do bin / Card Spec: contexto host-card auto-responde se estiver na lista.
printf 'olie\nlocav\ntelevisao\nBack\n' > "$PROJECT_MENU"
menu "$PROJECT_MENU" "Prepare - Select project"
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
menu "$CARD_MENU" "Prepare - Select card"
CODE="$MENU_RESULT"
[ "$CODE" = "Back" ] && exit 0

CODE=$(printf '%s' "$CODE" | tr '[:lower:]' '[:upper:]')

terminal_normal
manager_banner "$PROJECT" "$CODE"
printf 'Projeto: %s\n' "$PROJECT"
printf 'Card:    %s\n\n' "$CODE"

bash "$HOST_CARD_PREPARE_CMD" \
    --project "$PROJECT" \
    --code "$CODE"
STATUS=$?
manager_done_sound

printf '\n========================================\n'
if [ "$STATUS" -eq 0 ]; then
    printf 'Prepare OK (Card Spec atualizado em seguida).\n'
elif [ "$STATUS" -eq 2 ]; then
    printf 'Prepare não age nesta etapa (Card Spec atualizado em seguida).\n'
else
    printf 'Prepare falhou (exit %s); Card Spec ainda tentou atualizar.\n' "$STATUS"
fi
printf '========================================\n\n'
printf 'Pressione Enter para continuar.'
read -r _
exit "$STATUS"
