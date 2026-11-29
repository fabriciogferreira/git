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
