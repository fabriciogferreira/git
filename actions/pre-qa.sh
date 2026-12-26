#!/bin/sh
# Menu Finalize (autor → QA/CR): commitlint + gh PR + checklist + forms + move → artefato.
# Problema: handoff mecânico no chat do agente gastava tokens e pedia MCP/gh à mão.

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")/.." && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"
. "$SCRIPT_DIR/lib/manager-projects.sh"

DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/project-card-manager"
CARDS_FILE="$DATA_DIR/cards.tsv"
HOST_CARD_PRE_QA_CMD="${HOST_CARD_PRE_QA_CMD:-$SCRIPT_DIR/bin/workvm-host-card-pre-qa}"
HOST_CARD_OPBED_FINALIZE_CMD="${HOST_CARD_OPBED_FINALIZE_CMD:-$SCRIPT_DIR/bin/workvm-host-card-opbed-finalize}"

PROJECT_MENU=$(mktemp)
CARD_MENU=$(mktemp)

trap 'rm -f "$PROJECT_MENU" "$CARD_MENU"; terminal_cleanup' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

terminal_init

# Opbed não tem cards; Finalize commita e faz push em main.
printf 'olie\nlocav\ntelevisao\nopbed\nBack\n' > "$PROJECT_MENU"
menu "$PROJECT_MENU" "Finalize - Select project"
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
    menu "$CARD_MENU" "Finalize - Select card"
    CODE="$MENU_RESULT"
    [ "$CODE" = "Back" ] && exit 0
else
    CODE=$(manager_project_default_code "$PROJECT") || {
        terminal_normal
        printf "Projeto sem Finalize: %s\n" "$PROJECT"
        printf "Pressione Enter para continuar."
        read -r _
        exit 1
    }
fi

if [ "$PROJECT" = "opbed" ]; then
    HOST_CARD_PRE_QA_CMD="$HOST_CARD_OPBED_FINALIZE_CMD"
fi

# Preferir bin/lib do meta worktree do card (Finalize L/T + Em andamento unpushed).
# host-card.sh é bash — não source direto neste #!/bin/sh.
HOST_CARD_PRE_QA_CMD=$(
    bash -c '
        set -euo pipefail
        ROOT="$1"; PROJECT="$2"; CODE="$3"; FALLBACK="$4"
        source "$ROOT/lib/host-card.sh"
        if ! declare -F workvm_host_card_prefer_meta_file >/dev/null 2>&1; then
            printf "%s\n" "$FALLBACK"
            exit 0
        fi
        ID="$(workvm_host_card_id "$PROJECT" "$CODE")"
        REL="bin/workvm-host-card-pre-qa"
        if [ "$PROJECT" = "opbed" ]; then
            REL="bin/workvm-host-card-opbed-finalize"
        fi
        workvm_host_card_prefer_meta_file "$PROJECT" "$ID" \
            "$REL" "$FALLBACK"
    ' _ "$SCRIPT_DIR" "$PROJECT" "$CODE" "$HOST_CARD_PRE_QA_CMD"
) || {
    if [ "$PROJECT" = "opbed" ]; then
        HOST_CARD_PRE_QA_CMD="${HOST_CARD_OPBED_FINALIZE_CMD:-$SCRIPT_DIR/bin/workvm-host-card-opbed-finalize}"
    else
        HOST_CARD_PRE_QA_CMD="${HOST_CARD_PRE_QA_CMD:-$SCRIPT_DIR/bin/workvm-host-card-pre-qa}"
    fi
}

if [ ! -f "$HOST_CARD_PRE_QA_CMD" ] && [ ! -x "$HOST_CARD_PRE_QA_CMD" ]; then
    terminal_normal
    printf "Wrapper Finalize não encontrado: %s\n" "$HOST_CARD_PRE_QA_CMD"
    read -r _
    exit 1
fi

if manager_project_has_cards "$PROJECT"; then
    CODE=$(printf '%s' "$CODE" | tr '[:lower:]' '[:upper:]')
fi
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
if [ "$PROJECT" = "opbed" ]; then
    printf 'Mande "i run" no chat (finalize.md) — o agente confirma commit/push.\n'
else
    printf 'Cole no chat (%s/prompts/finalize.md) — agente posta evidência / fecha gaps do artefato.\n' "$PROJECT"
fi
printf '========================================\n\n'
printf 'Pressione Enter para continuar.'
read -r _
exit 0
