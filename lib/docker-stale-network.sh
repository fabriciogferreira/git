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

# Address-pool prune (host-card open + sandbox create). Docker's default pools
# run out ("fully subnetted") when every idle card/sandbox keeps *_sb_net /
# *_hc_net. Exited containers still pin the network (len Containers > 0), so
# pruning "empty" nets alone never frees enough space.
workvm_docker_prune_log() {
    if declare -F workvm_host_card_log >/dev/null 2>&1; then
        workvm_host_card_log "$@"
    elif declare -F workvm_sandbox_log >/dev/null 2>&1; then
        workvm_sandbox_log "$@"
    else
        workvm_docker_heal_log "$@"
    fi
}

# Remove aged exited mut/cov apps and closed host-card stack containers so their
# bridges can be deleted. Skips shared-data projects (hc-*-data).
# WORKVM_SANDBOX_NET_MIN_AGE_S (default 600) — 0 = prune now (subnet retry).
workvm_docker_prune_exited_project_containers() {
    local min_age="${WORKVM_SANDBOX_NET_MIN_AGE_S:-600}"
    local cid name status finished finished_epoch project
    while IFS= read -r cid; do
        [ -n "$cid" ] || continue
        name="$(docker inspect -f '{{.Name}}' "$cid" 2>/dev/null | sed 's#^/##')" || continue
        project="$(docker inspect -f '{{index .Config.Labels "com.docker.compose.project"}}' "$cid" 2>/dev/null || true)"
        case "$project" in
            hc-*-data) continue ;;
        esac
        case "$name" in
            sb-mut-*|sb-cov-*|hc-*-*-*) ;;
            *) continue ;;
        esac
        # Shared data containers are named olie-hc-mysql / televisao-hc-pgsql, not hc-*-*.
        status="$(docker inspect -f '{{.State.Status}}' "$cid" 2>/dev/null || true)"
        [ "$status" = "exited" ] || [ "$status" = "dead" ] || continue
        finished="$(docker inspect -f '{{.State.FinishedAt}}' "$cid" 2>/dev/null || true)"
        finished_epoch="$(date -d "${finished%%.*}" +%s 2>/dev/null || true)"
        if [ -z "$finished_epoch" ] || [ "$finished_epoch" -lt 1 ]; then
            finished_epoch=0
        fi
        if [ "$finished_epoch" -gt 0 ] && [ $(( $(date +%s) - finished_epoch )) -lt "$min_age" ]; then
            continue
        fi
        if docker rm -f "$cid" >/dev/null 2>&1; then
            workvm_docker_prune_log "container exited removido (subnet): $name"
        fi
    done < <(docker ps -aq --filter status=exited --filter status=dead 2>/dev/null || true)
    return 0
}

# Unused card/sandbox bridges younger than MIN_AGE are kept (parallel create).
workvm_docker_prune_unused_project_networks() {
    local min_age="${WORKVM_SANDBOX_NET_MIN_AGE_S:-600}"
    local name in_use created created_epoch
    workvm_docker_prune_exited_project_containers
    while IFS= read -r name; do
        [ -n "$name" ] || continue
        in_use="$(docker network inspect "$name" -f '{{len .Containers}}' 2>/dev/null)" || continue
        [ "$in_use" = "0" ] || continue
        created="$(docker network inspect "$name" -f '{{.Created}}' 2>/dev/null)" || continue
        # Docker: "2026-12-04 10:37:32.962… -0300 -03" → keep YYYY-MM-DD HH:MM:SS.
        created_epoch="$(date -d "${created%%.*}" +%s 2>/dev/null)" || continue
        [ -n "$created_epoch" ] || continue
        [ $(( $(date +%s) - created_epoch )) -ge "$min_age" ] || continue
        if docker network rm "$name" >/dev/null 2>&1; then
            workvm_docker_prune_log "rede de projeto sem uso removida: $name"
        fi
    done < <(docker network ls --format '{{.Name}}' 2>/dev/null | grep -E '_sb_net$|_hc_net$' || true)
    return 0
}
