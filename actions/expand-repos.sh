#!/bin/sh
# Menu Expand Repos (Olie): clona + rebind pastas do .code-workspace a partir de
# olie/cards/<CODE>/repos.json (+ repos extras). Open/ensure já inferem PRs/branch;
# use isto quando o prompt descobrir backoffice/docs/landing/… depois do Open.

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")/.." && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"

DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/project-card-manager"
CARDS_FILE="$DATA_DIR/cards.tsv"
HOST_CARD_CMD="${HOST_CARD_CMD:-$SCRIPT_DIR/bin/workvm-host-card}"

PROJECT_MENU=$(mktemp)
CARD_MENU=$(mktemp)
REPO_MENU=$(mktemp)

trap 'rm -f "$PROJECT_MENU" "$CARD_MENU" "$REPO_MENU"; terminal_cleanup' EXIT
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
menu "$PROJECT_MENU" "Expand Repos - Select project"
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
menu "$CARD_MENU" "Expand Repos - Select card"
CODE="$MENU_RESULT"
[ "$CODE" = "Back" ] && exit 0
CODE=$(printf '%s' "$CODE" | tr '[:lower:]' '[:upper:]')

cat > "$REPO_MENU" <<'EOF'
(none — só re-inferir)
olie-fronts
backoffice
landing
docs
websocket
docker-workspace
Back
EOF
menu "$REPO_MENU" "Expand Repos - extra repo (optional)"
EXTRA="$MENU_RESULT"
[ "$EXTRA" = "Back" ] && exit 0

terminal_normal
manager_banner "$PROJECT" "$CODE"
printf 'Projeto: %s\n' "$PROJECT"
printf 'Card:    %s\n' "$CODE"
if [ "$EXTRA" != "(none — só re-inferir)" ]; then
    printf 'Extra:   %s\n' "$EXTRA"
fi
printf '\n'

set -- --project "$PROJECT" --code "$CODE"
if [ "$EXTRA" != "(none — só re-inferir)" ]; then
    set -- "$@" --repo "$EXTRA"
fi

"$HOST_CARD_CMD" expand-repos "$@"
STATUS=$?
manager_done_sound

printf '\n========================================\n'
if [ "$STATUS" -eq 0 ]; then
    printf 'Expand Repos OK. Recarregue a janela do Cursor se pastas novas não aparecerem.\n'
else
    printf 'Expand Repos falhou (exit %s).\n' "$STATUS"
fi
printf '========================================\n\n'
printf 'Pressione Enter para continuar.'
read -r _
exit "$STATUS"
