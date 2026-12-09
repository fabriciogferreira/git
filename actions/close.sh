#!/bin/sh
# Menu Close: down do card (libera rede), destroy mut/cov do código, fecha
# Cursor; se último meta do projeto, para também o hc-*-data. Não apaga
# worktree (≠ Destroy).

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")/.." && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"
. "$SCRIPT_DIR/lib/manager-projects.sh"

PROJECTS_FILE="$SCRIPT_DIR/config/projects.conf"
DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/project-card-manager"
CARDS_FILE="$DATA_DIR/cards.tsv"
HOST_CARD_CMD="${HOST_CARD_CMD:-$SCRIPT_DIR/bin/workvm-host-card}"

PROJECT_MENU=$(mktemp)
CARD_MENU=$(mktemp)
CONFIRM_MENU=$(mktemp)

trap 'rm -f "$PROJECT_MENU" "$CARD_MENU" "$CONFIRM_MENU"; terminal_cleanup' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

terminal_init

if [ ! -f "$PROJECTS_FILE" ]; then
    terminal_normal
    printf "Arquivo de projetos não encontrado: %s\n" "$PROJECTS_FILE"
    read -r _
    exit 1
fi

if [ ! -x "$HOST_CARD_CMD" ] && [ ! -f "$HOST_CARD_CMD" ]; then
    terminal_normal
    printf "workvm-host-card não encontrado: %s\n" "$HOST_CARD_CMD"
    read -r _
    exit 1
fi

while IFS= read -r PROJECT || [ -n "$PROJECT" ]; do
    [ -n "$PROJECT" ] && printf '%s\n' "$PROJECT"
done < "$PROJECTS_FILE" > "$PROJECT_MENU"
printf 'Back\n' >> "$PROJECT_MENU"

menu "$PROJECT_MENU" "Close - Select project"
PROJECT="$MENU_RESULT"
[ "$PROJECT" = "Back" ] && exit 0

if manager_project_has_cards "$PROJECT"; then
    awk -F '\t' -v project="$PROJECT" '
        $1 == project && $2 != "" { print $2 }
    ' "$CARDS_FILE" 2>/dev/null > "$CARD_MENU"

    if [ ! -s "$CARD_MENU" ]; then
        terminal_normal
        printf "Nenhum card registrado para %s.\n" "$PROJECT"
        printf "Pressione Enter para continuar."
        read -r _
        exit 0
    fi

    printf 'Back\n' >> "$CARD_MENU"
    menu "$CARD_MENU" "Close - Select card"
    CODE="$MENU_RESULT"
    [ "$CODE" = "Back" ] && exit 0
else
    CODE="$(manager_project_default_code "$PROJECT" || true)"
fi

[ -n "$CODE" ] || exit 0

cat > "$CONFIRM_MENU" <<'EOF'
No
Yes
EOF

menu "$CONFIRM_MENU" "Close card $PROJECT / $CODE?"
[ "$MENU_RESULT" != "Yes" ] && exit 0

terminal_normal
manager_banner "$PROJECT" "$CODE"
printf 'Fechando card %s / %s...\n' "$PROJECT" "$CODE"
printf '(compose down + mut/cov destroy + Cursor; shared data só se for o último runtime Up)\n\n'

if bash "$HOST_CARD_CMD" close --project "$PROJECT" --code "$CODE"; then
    STATUS=0
else
    STATUS=$?
fi

printf '\n========================================\n'
if [ "$STATUS" -eq 0 ]; then
    printf 'Card fechado.\n'
    printf 'Meta/worktree preservados (Open retoma). Teardown apaga no Finalize→Concluído / purge do login.\n'
else
    printf 'Falha ao fechar o card (exit %s).\n' "$STATUS"
fi
printf '========================================\n\n'
printf 'Pressione Enter para continuar.'
read -r _

exit 0
