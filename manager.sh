
#!/bin/sh

SCRIPT_DIR=$(CDPATH= cd "$(dirname "$0")" && pwd)

. "$SCRIPT_DIR/lib/terminal.sh"
. "$SCRIPT_DIR/lib/manager-projects.sh"
. "$SCRIPT_DIR/lib/manager-context.sh"

# Dentro de um card, as ações usam esse card sem perguntar (ver manager-context.sh).
manager_context_load

MAIN_TITLE="Project Card Manager"
if [ -n "$MANAGER_CONTEXT_PROJECT" ]; then
    MAIN_TITLE="$MAIN_TITLE | $MANAGER_CONTEXT_PROJECT / $MANAGER_CONTEXT_CODE"
fi

MAIN_MENU=$(mktemp)

trap 'rm -f "$MAIN_MENU"; terminal_cleanup' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

terminal_init

# Ordem: Prepare primeiro (etapa/timer), depois o fluxo own-card até Format e Finalize.
# Card Spec: manual (o open também roda, workvm_host_card_refresh_card_spec).
cat > "$MAIN_MENU" <<'EOF'
Prepare
Gap
Coverage
Mutation
Test Changed
Tests
Typecheck
Format
Finalize
Close
Stop
Destroy
Open
Card Spec
Exit
EOF

while true; do
    menu "$MAIN_MENU" "$MAIN_TITLE"

    case "$MENU_RESULT" in
        Prepare)
            "$SCRIPT_DIR/actions/prepare.sh"
            terminal_raw
            ;;
        Open)
            # Open serve para abrir outro card: sem contexto, escolhe na lista.
            MANAGER_CONTEXT_PROJECT= MANAGER_CONTEXT_CODE= "$SCRIPT_DIR/actions/open.sh"
            terminal_raw
            ;;
        Close)
            "$SCRIPT_DIR/actions/close.sh"
            terminal_raw
            ;;
        Stop)
            "$SCRIPT_DIR/actions/stop.sh"
            terminal_raw
            ;;
        Destroy)
            "$SCRIPT_DIR/actions/destroy.sh"
            terminal_raw
            ;;
        "Card Spec")
            "$SCRIPT_DIR/actions/card-spec.sh"
            terminal_raw
            ;;
        Gap)
            "$SCRIPT_DIR/actions/gap.sh"
            terminal_raw
            ;;
        Tests)
            "$SCRIPT_DIR/actions/tests.sh"
            terminal_raw
            ;;
        "Test Changed")
            "$SCRIPT_DIR/actions/tests.sh" --changed
            terminal_raw
            ;;
        Coverage)
            "$SCRIPT_DIR/actions/coverage.sh"
            terminal_raw
            ;;
        Mutation)
            "$SCRIPT_DIR/actions/mutation.sh"
            terminal_raw
            ;;
        Typecheck)
            "$SCRIPT_DIR/actions/typecheck.sh"
            terminal_raw
            ;;
        Format)
            "$SCRIPT_DIR/actions/format.sh"
            terminal_raw
            ;;
        Finalize)
            "$SCRIPT_DIR/actions/pre-qa.sh"
            terminal_raw
            ;;
        Exit)
            exit 0
            ;;
    esac
done
