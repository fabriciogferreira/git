
#!/bin/sh

terminal_init() {
    if [ -z "${TERMINAL_OLD_STTY:-}" ]; then
        TERMINAL_OLD_STTY=$(stty -g) || return 1
        export TERMINAL_OLD_STTY
    fi

    stty -echo -icanon min 1 time 0
    printf '\033[?25l'
}

terminal_normal() {
    stty "$TERMINAL_OLD_STTY"
    printf '\033[?25h'
}

terminal_raw() {
    stty -echo -icanon min 1 time 0
    printf '\033[?25l'
}

terminal_cleanup() {
    terminal_normal
}

# Som ao terminar um job longo do menu (Prepare, Gap, Coverage, Mutation,
# Tests, Test Changed, Typecheck, Format, Finalize).
# Problema: o comando leva minutos e o fim passa batido se ninguém olha a tela.
# MANAGER_DONE_SOUND=0 desliga. MANAGER_DONE_SOUND_FILE troca o arquivo.
manager_done_sound() {
    if [ "${MANAGER_DONE_SOUND:-1}" = "0" ]; then
        return 0
    fi

    if [ -n "${MANAGER_DONE_SOUND_FILE:-}" ] && [ -f "$MANAGER_DONE_SOUND_FILE" ]; then
        if command -v pw-play >/dev/null 2>&1; then
            nohup pw-play "$MANAGER_DONE_SOUND_FILE" >/dev/null 2>&1 &
            return 0
        fi
        if command -v paplay >/dev/null 2>&1; then
            nohup paplay "$MANAGER_DONE_SOUND_FILE" >/dev/null 2>&1 &
            return 0
        fi
    fi

    if command -v canberra-gtk-play >/dev/null 2>&1; then
        nohup canberra-gtk-play -i complete >/dev/null 2>&1 &
        return 0
    fi

    _done_sound="/usr/share/sounds/freedesktop/stereo/complete.oga"
    if [ -f "$_done_sound" ] && command -v pw-play >/dev/null 2>&1; then
        nohup pw-play "$_done_sound" >/dev/null 2>&1 &
    fi
}

# Banner antes de rodar um comando: mostra em qual card/projeto ele vai rodar.
# Problema: as ações rodam em card errado sem ninguém perceber, porque o
# console só mostra o comando. Uso: manager_banner PROJECT CODE.
# Card: "Olie DOP-1182". Projeto sem card (CODE == PROJECT): só o nome.
manager_banner() {
    banner_project=$1
    banner_code=$2

    if [ -n "$banner_code" ] && [ "$banner_code" != "$banner_project" ]; then
        banner_first=${banner_project%"${banner_project#?}"}
        banner_rest=${banner_project#?}
        banner_label="$(printf '%s' "$banner_first" | tr '[:lower:]' '[:upper:]')$banner_rest $banner_code"
    else
        banner_label=$banner_project
    fi

    printf '==============================================\n'
    printf '=========== %s ============\n' "$banner_label"
    printf '==============================================\n\n'
}

# Contexto (lib/manager-context.sh): responde "Select project" / "Select card"
# com o card onde o manager foi aberto, se ele estiver nas opções do menu.
# Ação que não lista esse projeto/card (ex.: Tests só tem olie) mostra o menu.
menu_auto_answer() {
    case "$TITLE" in
        *"Select project"*)
            want="${MANAGER_CONTEXT_PROJECT:-}"
            ;;
        *"Select card"*)
            [ "${PROJECT:-}" = "${MANAGER_CONTEXT_PROJECT:-}" ] || return 1
            want="${MANAGER_CONTEXT_CODE:-}"
            ;;
        *)
            return 1
            ;;
    esac

    [ -n "$want" ] || return 1

    match=$(awk -v w="$want" 'tolower($0) == tolower(w) { print; exit }' "$MENU_FILE")
    [ -n "$match" ] || return 1

    MENU_RESULT="$match"
    clear
    return 0
}

menu() {
    MENU_FILE="$1"
    TITLE="$2"

    if menu_auto_answer; then
        return 0
    fi

    TOTAL=$(awk 'END { print NR+0 }' "$MENU_FILE")
    SELECTED=0

    while true; do
        clear
        printf "=== %s ===\n\n" "$TITLE"

        INDEX=0

        while [ "$INDEX" -lt "$TOTAL" ]; do
            OPTION=$(sed -n "$((INDEX + 1))p" "$MENU_FILE")

            if [ "$INDEX" -eq "$SELECTED" ]; then
                printf " > %s\n" "$OPTION"
            else
                printf "   %s\n" "$OPTION"
            fi

            INDEX=$((INDEX + 1))
        done

        KEY=$(dd bs=1 count=1 2>/dev/null |
            od -An -tu1 | tr -d '[:space:]')

        case "$KEY" in
            27)
                SEQUENCE=$(dd bs=1 count=2 2>/dev/null |
                    od -An -tx1 | tr -d '[:space:]')

                case "$SEQUENCE" in
                    5b41)
                        [ "$SELECTED" -gt 0 ] &&
                            SELECTED=$((SELECTED - 1))
                        ;;
                    5b42)
                        [ "$SELECTED" -lt $((TOTAL - 1)) ] &&
                            SELECTED=$((SELECTED + 1))
                        ;;
                esac
                ;;
            10|13)
                MENU_RESULT=$(sed -n "$((SELECTED + 1))p" "$MENU_FILE")
                return 0
                ;;
        esac
    done
}
