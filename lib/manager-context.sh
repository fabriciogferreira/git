# Contexto do manager: em qual card/projeto o terminal está.
# Problema: toda ação (tests, coverage, close…) pedia "Select project" + "Select
# card" mesmo com o manager aberto dentro do card (ex.: olie/DOP-1877). Aqui o
# cwd vira a resposta; `menu` (lib/terminal.sh) usa MANAGER_CONTEXT_* para
# responder esses dois menus sozinho. Fora de um card nada muda.
#
# Desligar numa sessão: MANAGER_CONTEXT=off ~/git/manager.sh

manager_context_hosts_root() {
    printf '%s\n' "${WORKVM_HOST_CARD_ROOT:-${XDG_DATA_HOME:-$HOME/.local/share}/workvm/host-cards}"
}

manager_context_cards_file() {
    printf '%s\n' "${XDG_DATA_HOME:-$HOME/.local/share}/project-card-manager/cards.tsv"
}

# Imprime "<project>\t<code>" do card que contém o cwd; status 1 se não houver.
manager_context_detect() {
    root=$(CDPATH= cd "$(manager_context_hosts_root)" 2>/dev/null && pwd -P) || return 1
    cwd=$(pwd -P) || return 1

    case "$cwd" in
        "$root"/*) ;;
        *) return 1 ;;
    esac

    rel=${cwd#"$root"/}
    project_dir=${rel%%/*}
    rest=${rel#*/}
    [ "$rest" != "$rel" ] || return 1
    id_dir=${rest%%/*}

    case "$project_dir" in
        _*|.*) return 1 ;;
    esac

    meta="$root/$project_dir/$id_dir/meta.json"
    [ -f "$meta" ] || return 1

    # project/code vêm do meta.json (o nome do diretório é só o id do card).
    info=$(python3 -c '
import json, sys
d = json.load(open(sys.argv[1]))
print(d.get("project", ""))
print(d.get("code", ""))
' "$meta" 2>/dev/null) || return 1

    project=$(printf '%s\n' "$info" | sed -n 1p)
    code=$(printf '%s\n' "$info" | sed -n 2p)
    [ -n "$project" ] && [ -n "$code" ] || return 1

    printf '%s\t%s\n' "$project" "$code"
}

# Card aberto fora do manager (CLI) não está em cards.tsv; sem isso as ações
# falham em "Nenhum card registrado" antes de chegar no menu de card.
manager_context_register_card() {
    project=$1
    code=$2

    manager_project_has_cards "$project" || return 0

    code=$(printf '%s' "$code" | tr '[:lower:]' '[:upper:]')
    file=$(manager_context_cards_file)
    mkdir -p "$(dirname "$file")"
    touch "$file"

    if ! awk -F '\t' -v p="$project" -v c="$code" \
        '$1 == p && toupper($2) == c { found = 1 } END { exit !found }' "$file"; then
        printf '%s\t%s\n' "$project" "$code" >> "$file"
    fi
}

# Pasta de onde o menu dispara actions/.
# Problema: o Finalize→Concluído apaga o clone meta do card, e o manager
# que já estava aberto ainda chama "$SCRIPT_DIR/actions/close.sh" nesse
# caminho. O Close então não executa. Se o clone sumiu, usa o checkout vivo.
manager_action_root() {
    preferred=$1
    if [ -n "$preferred" ] && [ -f "$preferred/actions/close.sh" ]; then
        printf '%s\n' "$preferred"
        return 0
    fi
    live=${GIT_ROOT:-$HOME/git}
    if [ -f "$live/actions/close.sh" ]; then
        printf '%s\n' "$live"
        return 0
    fi
    printf '%s\n' "$preferred"
}

# Exporta MANAGER_CONTEXT_PROJECT / MANAGER_CONTEXT_CODE (vazios sem contexto).
manager_context_load() {
    MANAGER_CONTEXT_PROJECT=
    MANAGER_CONTEXT_CODE=

    if [ "${MANAGER_CONTEXT:-}" != "off" ]; then
        found=$(manager_context_detect) || found=
        if [ -n "$found" ]; then
            MANAGER_CONTEXT_PROJECT=$(printf '%s' "$found" | cut -f1)
            MANAGER_CONTEXT_CODE=$(printf '%s' "$found" | cut -f2)
            manager_context_register_card "$MANAGER_CONTEXT_PROJECT" "$MANAGER_CONTEXT_CODE"
        fi
    fi

    export MANAGER_CONTEXT_PROJECT MANAGER_CONTEXT_CODE
}
