# Heal Docker containers with NetworkID pointing at a deleted/recreated bridge.
# Problema: compose up only starts the old container → "network … not found"
# (shared-data hc-*-data **or** card/sandbox ${pname}_sb_net — DOP-1138).
# Sourced by host-card.sh, sandbox backend-container.sh and */sandbox/host-card-shared-data.sh.
# Log: set WORKVM_DOCKER_HEAL_LOG to a function name, or messages go to stderr.

workvm_docker_heal_log() {
    if [ -n "${WORKVM_DOCKER_HEAL_LOG:-}" ] && declare -F "${WORKVM_DOCKER_HEAL_LOG}" >/dev/null 2>&1; then
        "${WORKVM_DOCKER_HEAL_LOG}" "$@"
    else
        printf 'workvm-docker-heal: %s\n' "$*" >&2
    fi
}

# Recreate concorrente interrompido ("removal … already in progress") deixa o
# container vivo como <12hex>_<nome>: o compose ainda o acha pelo label, mas
# `docker exec <nome>` falha e o wait de healthy nunca passa (DOP-1136).
# Devolve o nome canônico, sem derrubar o container.
# Uso: workvm_docker_heal_renamed_containers <container>…
workvm_docker_heal_renamed_containers() {
    local c stray
    for c in "$@"; do
        [ -n "$c" ] || continue
        docker inspect "$c" >/dev/null 2>&1 && continue
        stray="$(
            docker ps -a --format '{{.Names}}' 2>/dev/null \
                | grep -E "^[0-9a-f]{12}_${c}\$" | head -n1 || true
        )"
        [ -n "$stray" ] || continue
        workvm_docker_heal_log "heal rename: $stray → $c (recreate interrompido)"
        docker rename "$stray" "$c" >/dev/null 2>&1 || true
    done
}

# Uso: workvm_docker_heal_stale_network_endpoints <net_name> <container>…
workvm_docker_heal_stale_network_endpoints() {
    local net_name="$1"
    shift
    local live_id c stored
    [ -n "$net_name" ] || return 0
    workvm_docker_heal_renamed_containers "$@"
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

# Wrappers estáveis chamados pelos */sandbox/host-card-shared-data.sh. Vivem
# aqui (não em host-card.sh) porque o contexto sandbox carrega shared-data sem
# lib/host-card.sh — antes dava "command not found" e o heal nunca rodava.
# Uso: workvm_host_card_heal_stale_network_endpoints <net_name> <container>…
workvm_host_card_heal_stale_network_endpoints() {
    workvm_docker_heal_stale_network_endpoints "$@"
}

# Uso: workvm_host_card_heal_card_stack_networks <compose_project> [shared_net…]
workvm_host_card_heal_card_stack_networks() {
    workvm_docker_heal_compose_stack_networks "$@"
}
