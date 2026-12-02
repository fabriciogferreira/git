# Heal Docker containers with NetworkID pointing at a deleted/recreated bridge.
# Problema: compose up only starts the old container → "network … not found"
# (shared-data hc-*-data **or** card/sandbox ${pname}_sb_net — DOP-1138).
# Sourced by host-card.sh and sandbox backend-container.sh.
# Log: set WORKVM_DOCKER_HEAL_LOG to a function name, or messages go to stderr.

workvm_docker_heal_log() {
    if [ -n "${WORKVM_DOCKER_HEAL_LOG:-}" ] && declare -F "${WORKVM_DOCKER_HEAL_LOG}" >/dev/null 2>&1; then
        "${WORKVM_DOCKER_HEAL_LOG}" "$@"
    else
        printf 'workvm-docker-heal: %s\n' "$*" >&2
    fi
}

# Uso: workvm_docker_heal_stale_network_endpoints <net_name> <container>…
workvm_docker_heal_stale_network_endpoints() {
    local net_name="$1"
    shift
    local live_id c stored
    [ -n "$net_name" ] || return 0
    live_id="$(docker network inspect "$net_name" --format '{{.Id}}' 2>/dev/null || true)"
    for c in "$@"; do
        [ -n "$c" ] || continue
        docker inspect "$c" >/dev/null 2>&1 || continue
        stored="$(
            docker inspect "$c" --format "{{ with index .NetworkSettings.Networks \"${net_name}\" }}{{ .NetworkID }}{{ end }}" 2>/dev/null || true
        )"
        [ -n "$stored" ] || continue
        if [ -z "$live_id" ] || [ "$stored" != "$live_id" ]; then
            workvm_docker_heal_log "heal network: $c endpoint órfão em ${net_name} — remove p/ recreate"
            docker rm -f "$c" >/dev/null 2>&1 || true
        fi
    done
}

# Antes do compose up: limpa containers do projeto com endpoint stale em
# `${pname}_sb_net` e redes shared opcionais (ex. hc-olie-data).
# Volumes nomeados sobrevivem ao rm; o up seguinte recria o container.
# Uso: workvm_docker_heal_compose_stack_networks <compose_project> [shared_net…]
workvm_docker_heal_compose_stack_networks() {
    local pname="$1"
    shift
    local -a containers=()
    local c net x found
    [ -n "$pname" ] || return 0

    while IFS= read -r c; do
        [ -n "$c" ] || continue
        containers+=("$c")
    done < <(
        docker ps -aq --filter "label=com.docker.compose.project=${pname}" \
            --format '{{.Names}}' 2>/dev/null || true
    )
    # Fallback por prefixo de nome (Compose V2: <project>-<service>-<n>)
    while IFS= read -r c; do
        [ -n "$c" ] || continue
        case "$c" in
            "${pname}"-*) ;;
            *) continue ;;
        esac
        found=0
        for x in "${containers[@]+"${containers[@]}"}"; do
            if [ "$x" = "$c" ]; then
                found=1
                break
            fi
        done
        [ "$found" -eq 0 ] && containers+=("$c")
    done < <(docker ps -aq --format '{{.Names}}' 2>/dev/null || true)

    [ "${#containers[@]}" -gt 0 ] || return 0

    workvm_docker_heal_stale_network_endpoints "${pname}_sb_net" "${containers[@]}"
    for net in "$@"; do
        [ -n "$net" ] || continue
        workvm_docker_heal_stale_network_endpoints "$net" "${containers[@]}"
    done
}
