#!/bin/sh
# Menu Mutation do project-card manager.
# Problema: medir mutation no chat do agente gasta tokens; aqui o usuário dispara
# a medição e o artefato vai para o agente só implementar (ARTIFACT.md).

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")/.." && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"
. "$SCRIPT_DIR/lib/manager-projects.sh"

DATA_DIR="${XDG_DATA_HOME:-$HOME/.local/share}/project-card-manager"
CARDS_FILE="$DATA_DIR/cards.tsv"
# Default live; depois do CODE, rebind para worktree/git do card se existir.
HOST_CARD_MUTATION_CMD="${HOST_CARD_MUTATION_CMD:-$SCRIPT_DIR/bin/workvm-host-card-mutation}"
IGNORE_LEDGER=0
for arg in "$@"; do
    case "$arg" in
        --ignore-ledger) IGNORE_LEDGER=1 ;;
        -h|--help)
            printf 'uso: actions/mutation.sh [--ignore-ledger]\n'
            printf '  --ignore-ledger / WORKVM_IGNORE_LEDGER=1: mede como primeira vez (sem skip_sha).\n'
            exit 0
            ;;
        *)
            printf 'arg desconhecido: %s\n' "$arg" >&2
            exit 2
            ;;
    esac
done
if [ "${WORKVM_IGNORE_LEDGER:-0}" = "1" ]; then
    IGNORE_LEDGER=1
fi

PROJECT_MENU=$(mktemp)
CARD_MENU=$(mktemp)

trap 'rm -f "$PROJECT_MENU" "$CARD_MENU"; terminal_cleanup' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

terminal_init

# Mesmo escopo do bin: contexto host-card auto-responde se estiver na lista.
# Opbed não tem cards; o código padrão é o próprio projeto.
printf 'olie\nlocav\ntelevisao\nopbed\nBack\n' > "$PROJECT_MENU"
menu "$PROJECT_MENU" "Mutation - Select project"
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
    menu "$CARD_MENU" "Mutation - Select card"
    CODE="$MENU_RESULT"
    [ "$CODE" = "Back" ] && exit 0
else
    CODE=$(manager_project_default_code "$PROJECT") || {
        terminal_normal
        printf "Projeto sem Mutation: %s\n" "$PROJECT"
        printf "Pressione Enter para continuar."
        read -r _
        exit 1
    }
fi

# Preferir bin do meta worktree do card (score.py que o agente edita).
# host-card.sh é bash — não source direto neste #!/bin/sh.
HOST_CARD_MUTATION_CMD=$(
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
            "bin/workvm-host-card-mutation" "$FALLBACK"
    ' _ "$SCRIPT_DIR" "$PROJECT" "$CODE" "$HOST_CARD_MUTATION_CMD"
) || HOST_CARD_MUTATION_CMD="${HOST_CARD_MUTATION_CMD:-$SCRIPT_DIR/bin/workvm-host-card-mutation}"

if [ ! -f "$HOST_CARD_MUTATION_CMD" ]; then
    terminal_normal
    printf "Wrapper Mutation não encontrado: %s\n" "$HOST_CARD_MUTATION_CMD"
    read -r _
    exit 1
fi

SAFE_CODE=$(printf '%s' "$CODE" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9._-' '_')
ART_JSON="$DATA_DIR/mutation/$PROJECT/$SAFE_CODE/latest.json"
ART_MD="$DATA_DIR/mutation/$PROJECT/$SAFE_CODE/latest.md"

terminal_normal
manager_banner "$PROJECT" "$CODE"

printf 'Projeto:  %s\n' "$PROJECT"
printf 'Card:     %s\n' "$CODE"
printf 'Bin:      %s\n' "$HOST_CARD_MUTATION_CMD"
printf 'Artefato: %s\n\n' "$ART_JSON"
printf 'Medindo mutation (warm pool por arquivo; pode demorar na 1ª vez)...\n\n'

# Default do bin: --jobs auto (min(restantes, 4) sandboxes). Override:
# WORKVM_MUTATION_JOBS=2  HOST_CARD_MUTATION_CMD=… --jobs 1 (serial host-card)
if [ "$IGNORE_LEDGER" -eq 1 ]; then
    printf 'ignore-ledger: medindo como primeira vez (sem skip_sha).\n\n'
    bash "$HOST_CARD_MUTATION_CMD" --project "$PROJECT" --code "$CODE" --ignore-ledger
else
    bash "$HOST_CARD_MUTATION_CMD" --project "$PROJECT" --code "$CODE"
fi
STATUS=$?
manager_done_sound

printf '\n========================================\n'

if [ "$STATUS" -eq 0 ]; then
    printf 'Mutation OK (pass/empty).\n'
else
    printf 'Mutation precisa de trabalho (exit %s).\n' "$STATUS"
fi

if [ -f "$ART_MD" ]; then
    printf '\n--- latest.md ---\n'
    cat "$ART_MD"
    printf '\n-----------------\n'
fi

printf '\nJSON: %s\n' "$ART_JSON"
printf 'Cole esse path no chat (ou peça para o agente olhar a mutation).\n'
printf '========================================\n\n'

printf 'Pressione Enter para continuar.'
read -r _

exit 0
