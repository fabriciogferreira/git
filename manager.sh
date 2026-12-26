
#!/bin/sh

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")" && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"
. "$SCRIPT_DIR/lib/manager-projects.sh"
. "$SCRIPT_DIR/lib/manager-context.sh"

# Dentro de um card, as ações usam esse card sem perguntar (ver manager-context.sh).
manager_context_load

for arg in "$@"; do
    case "$arg" in
        --ignore-ledger) WORKVM_IGNORE_LEDGER=1 ;;
        -h|--help)
            printf 'uso: manager.sh [--ignore-ledger]\n'
            printf '  --ignore-ledger / WORKVM_IGNORE_LEDGER=1: Coverage e Mutation medem como primeira vez.\n'
            exit 0
            ;;
    esac
done
if [ "${WORKVM_IGNORE_LEDGER:-0}" = "1" ]; then
    export WORKVM_IGNORE_LEDGER=1
fi

MAIN_TITLE="Project Card Manager"
if [ -n "$MANAGER_CONTEXT_PROJECT" ]; then
    MAIN_TITLE="$MAIN_TITLE | $MANAGER_CONTEXT_PROJECT / $MANAGER_CONTEXT_CODE"
fi

MAIN_MENU=$(mktemp)

trap 'rm -f "$MAIN_MENU"; terminal_cleanup' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

terminal_init

# Ordem: Prepare primeiro (etapa/timer + Card Spec), depois o fluxo até Finalize.
# Format saiu do menu — Finalize roda o style commit (actions/format.sh) sozinho.
# Card Spec: manual ainda; Prepare e Open já rodam workvm_host_card_refresh_card_spec.
# Expand Repos (Olie): clona/rebind a partir de repos.json quando o Spec/prompt pede mais repos.
# Opbed (sem cards): manager_write_main_menu omite Prepare / Card Spec / Expand Repos.
manager_write_main_menu "$MAIN_MENU" "$MANAGER_CONTEXT_PROJECT"

while true; do
    menu "$MAIN_MENU" "$MAIN_TITLE"
    ACTION_ROOT=$(manager_action_root "$SCRIPT_DIR")

    case "$MENU_RESULT" in
        Prepare)
            "$ACTION_ROOT/actions/prepare.sh"
            terminal_raw
            ;;
        Open)
            # Open serve para abrir outro card: sem contexto, escolhe na lista.
            MANAGER_CONTEXT_PROJECT= MANAGER_CONTEXT_CODE= "$ACTION_ROOT/actions/open.sh"
            terminal_raw
            ;;
        "Expand Repos")
            "$ACTION_ROOT/actions/expand-repos.sh"
            terminal_raw
            ;;
        Close)
            "$ACTION_ROOT/actions/close.sh"
            terminal_raw
            ;;
        Stop)
            "$ACTION_ROOT/actions/stop.sh"
            terminal_raw
            ;;
        "Card Spec")
            "$ACTION_ROOT/actions/card-spec.sh"
            terminal_raw
            ;;
        Gap)
            "$ACTION_ROOT/actions/gap.sh"
            terminal_raw
            ;;
        Tests)
            "$ACTION_ROOT/actions/tests.sh"
            terminal_raw
            ;;
        "Test Changed")
            "$ACTION_ROOT/actions/tests.sh" --changed
            terminal_raw
            ;;
        Coverage)
            "$ACTION_ROOT/actions/coverage.sh"
            terminal_raw
            ;;
        Mutation)
            "$ACTION_ROOT/actions/mutation.sh"
            terminal_raw
            ;;
        Typecheck)
            "$ACTION_ROOT/actions/typecheck.sh"
            terminal_raw
            ;;
        Finalize)
            "$ACTION_ROOT/actions/pre-qa.sh"
            terminal_raw
            ;;
        Exit)
            exit 0
            ;;
    esac
done
