#!/bin/sh
# Menu Card Spec: dump project/Caderno/media/PRs → cards/<CODE>/ do card aberto.
# Problema: o menu gravava em ~/git/<project>/cards e chamava
# workvm_host_card_mirror_card_spec, removida do host-card.sh. O || true
# engolia o erro e a janela do card ficava com o dump antigo.
# Com o host-card aberto, grava direto em worktree/git/<project>/cards
# (o mesmo destino do open). Sem card aberto, cai em ~/git.

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")/.." && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"
# shellcheck source=../lib/host-card.sh
. "$SCRIPT_DIR/lib/host-card.sh"

DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/project-card-manager"
CARDS_FILE="$DATA_DIR/cards.tsv"
DUMP_CMD="${DUMP_CMD:-$SCRIPT_DIR/bin/workvm-olie-card-dump}"
GIT_ROOT="${GIT_ROOT:-$HOME/git}"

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

if [ ! -x "$DUMP_CMD" ] && [ ! -f "$DUMP_CMD" ]; then
    terminal_normal
    printf "Dump não encontrado: %s\n" "$DUMP_CMD"
    read -r _
    exit 1
fi

# Projetos com funil no board Olie (mesmo MCP; pasta cards por produto).
{
    printf 'olie\n'
    printf 'locav\n'
    printf 'televisao\n'
    printf 'Back\n'
} > "$PROJECT_MENU"
menu "$PROJECT_MENU" "Card Spec - Select project"
PROJECT="$MENU_RESULT"
[ "$PROJECT" = "Back" ] && exit 0

case "$PROJECT" in
    olie|locav|televisao) ;;
    *)
        terminal_normal
        printf "Projeto sem Card Spec: %s\n" "$PROJECT"
        read -r _
        exit 1
        ;;
esac

CARDS_ROOT="$GIT_ROOT/$PROJECT/cards"

awk -F '\t' -v project="$PROJECT" '
    $1 == project && $2 != "" { print $2 }
' "$CARDS_FILE" > "$CARD_MENU"

if [ ! -s "$CARD_MENU" ]; then
    terminal_normal
    printf "Nenhum card registrado para %s.\n" "$PROJECT"
    printf "(Open o card no manager antes, ou rode o dump com --code à mão.)\n"
    printf "Pressione Enter para continuar."
    read -r _
    exit 0
fi

printf 'Back\n' >> "$CARD_MENU"
menu "$CARD_MENU" "Card Spec - Select card"
CODE="$MENU_RESULT"
[ "$CODE" = "Back" ] && exit 0

CODE=$(printf '%s' "$CODE" | tr '[:lower:]' '[:upper:]')
card_id=$(workvm_host_card_id "$PROJECT" "$CODE")
card_dir=$(workvm_host_card_dir "$PROJECT" "$card_id")
if [ -d "${card_dir}/worktree/git" ]; then
    CARDS_ROOT="${card_dir}/worktree/git/${PROJECT}/cards"
fi
OUT_DIR="$CARDS_ROOT/$CODE"

terminal_normal
manager_banner "$PROJECT" "$CODE"
printf 'Projeto: %s\n' "$PROJECT"
printf 'Card:    %s\n' "$CODE"
printf 'Destino: %s\n\n' "$OUT_DIR"
printf 'Baixando slim project + Caderno + media (+ parent se houver)...\n\n'

bash "$DUMP_CMD" --code "$CODE" --project "$PROJECT" --cards-root "$CARDS_ROOT"
STATUS=$?
# Skills may have left cards/<code> lowercase; fold into UPPER dump dir.
workvm_host_card_coalesce_card_spec_case "$CARDS_ROOT" "$CODE"

printf '\n========================================\n'
if [ "$STATUS" -eq 0 ]; then
    printf 'Card Spec OK.\n'
    printf 'Abra: %s/README.md\n' "$OUT_DIR"
else
    printf 'Card Spec falhou (exit %s).\n' "$STATUS"
fi
printf '========================================\n\n'
printf 'Pressione Enter para continuar.'
read -r _
exit 0
