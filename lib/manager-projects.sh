# Project kinds for manager menus.
# Problema: alguns projetos usam o próprio nome como unidade (`--code`), não
# cards em cards.tsv. Sem isso o manager pedia "Select card" onde não existe.

manager_project_has_cards() {
    case "$1" in
        olie|locav|televisao) return 0 ;;
        *) return 1 ;;
    esac
}

manager_project_default_code() {
    case "$1" in
        opbed|boilerplate-laravel|boilerplate-next|use-url-query|fabriciogferreira)
            printf '%s\n' "$1"
            return 0
            ;;
        *)
            return 1
            ;;
    esac
}

# Menu principal: Opbed não tem cards — Prepare / Card Spec / Expand Repos
# não fazem sentido. Fora de contexto (ou projeto com cards) o menu completo fica.
manager_write_main_menu() {
    dest=$1
    project=${2:-}

    if [ -n "$project" ] && ! manager_project_has_cards "$project"; then
        cat > "$dest" <<'EOF'
Gap
Coverage
Mutation
Test Changed
Tests
Typecheck
Finalize
Close
Stop
Open
Exit
EOF
        return 0
    fi

    cat > "$dest" <<'EOF'
Prepare
Gap
Coverage
Mutation
Test Changed
Tests
Typecheck
Finalize
Close
Stop
Open
Expand Repos
Card Spec
Exit
EOF
}
