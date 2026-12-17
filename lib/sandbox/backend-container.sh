# Backend container: um compose project por sandbox (rede/volumes próprios;
# Olie: MySQL/Redis/Mongo via hc-olie-data + DB/prefixo — ver olie/sandbox/project.sh).
# Problema: container_name e portas fixas impediam N stacks no mesmo guest.

# shellcheck source=common.sh
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"

workvm_sandbox_container_project_name() {
    local id="$1"
    # Compose project names: [a-z0-9_-]
    local slug
    slug=$(printf '%s' "$id" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9_-' '-' | sed 's/-\+/-/g; s/^-//; s/-$//')
    printf 'sb-%s\n' "$slug"
}

workvm_sandbox_container_compose_dir() {
    printf '%s/compose\n' "$(workvm_sandbox_dir "$1")"
}

# App com NetworkID de sb_net/hc-*-data já recriada → "network … not found".
# Usado no create e no ensure (Docker reiniciado troca os IDs das redes).
workvm_sandbox_container_heal_networks() {
    local project="$1"
    local project_name="$2"
    # shellcheck source=../docker-stale-network.sh
    source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/docker-stale-network.sh"
    WORKVM_DOCKER_HEAL_LOG=workvm_sandbox_log
    case "$project" in
        olie) workvm_docker_heal_compose_stack_networks "$project_name" hc-olie-data || true ;;
        televisao) workvm_docker_heal_compose_stack_networks "$project_name" hc-televisao-data || true ;;
        locav) workvm_docker_heal_compose_stack_networks "$project_name" hc-locav-data || true ;;
        opbed) workvm_docker_heal_compose_stack_networks "$project_name" hc-opbed-data || true ;;
        boilerplate-laravel)
            workvm_docker_heal_compose_stack_networks "$project_name" hc-boilerplate-laravel-data || true
            ;;
        *) workvm_docker_heal_compose_stack_networks "$project_name" || true ;;
    esac
}

# Prune vive em lib/docker-stale-network.sh (host-card open + sandbox).
# Wrappers mantêm o nome antigo usado por create/ensure_running.
workvm_sandbox_container_prune_exited_sandbox_apps() {
    # shellcheck source=../docker-stale-network.sh
    source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/docker-stale-network.sh"
    workvm_docker_prune_exited_project_containers
}

workvm_sandbox_container_prune_unused_networks() {
    # shellcheck source=../docker-stale-network.sh
    source "$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/docker-stale-network.sh"
    workvm_docker_prune_unused_project_networks
}

workvm_sandbox_container_create() {
    local id="$1"
    local project="$2"
    local profile="$3"
    local from_commit="$4"
    local backend_mem="${5:-}"
    local backend_cpus="${6:-}"

    workvm_sandbox_load_project "$project" || return 1

    local wt compose_dir project_name port_base
    wt="$(workvm_sandbox_worktrees_dir "$id" "$project")"
    compose_dir="$(workvm_sandbox_container_compose_dir "$id")"
    project_name="$(workvm_sandbox_container_project_name "$id")"
    port_base="$(workvm_sandbox_port_base "$id")"

    workvm_assert_safe_destructive_path "$wt" || return 1
    workvm_assert_safe_destructive_path "$compose_dir" || return 1
    mkdir -p "$wt" "$compose_dir"

    if declare -F workvm_sandbox_project_prepare_worktrees >/dev/null; then
        workvm_sandbox_project_prepare_worktrees "$id" "$wt" "$from_commit" || return 1
    fi

    if ! declare -F workvm_sandbox_project_render_compose >/dev/null; then
        workvm_sandbox_log "project.sh sem workvm_sandbox_project_render_compose"
        return 1
    fi

    workvm_sandbox_project_render_compose \
        "$id" "$compose_dir" "$wt" "$profile" "$port_base" \
        "${backend_mem}" "${backend_cpus}" || return 1

    case "${backend_mem:-0}" in
        ''|0|0g|0m|0M)
            case "${backend_cpus:-0}" in
                ''|0|0.0)
                    workvm_sandbox_strip_compose_resource_limits "$compose_dir"
                    workvm_sandbox_log "sandbox $id sem cpus/mem_limit (uncapped)"
                    ;;
            esac
            ;;
    esac

    workvm_sandbox_log "compose up ($project_name profile=$profile)"
    workvm_sandbox_container_compose_up_with_subnet_retry "$id" "$project" "$project_name" "$profile" || return 1

    workvm_sandbox_meta_set "$id" compose_project "$project_name"
    workvm_sandbox_meta_set "$id" port_base "$port_base"
    workvm_sandbox_meta_set "$id" worktrees "$wt"
    workvm_sandbox_meta_set "$id" compose_dir "$compose_dir"
    workvm_sandbox_meta_set "$id" profile "$profile"

    if declare -F workvm_sandbox_project_after_up >/dev/null; then
        # Olie testing-db-cache: falha aqui = create inválido (não engolir Pest frio).
        workvm_sandbox_project_after_up "$id" "$wt" || return 1
    fi
}

workvm_sandbox_container_compose() {
    local id="$1"
    shift
    local compose_dir project_name
    compose_dir="$(workvm_sandbox_meta_get "$id" compose_dir 2>/dev/null || true)"
    if [ -z "$compose_dir" ] || [ ! -d "$compose_dir" ]; then
        compose_dir="$(workvm_sandbox_container_compose_dir "$id")"
    fi
    project_name="$(workvm_sandbox_meta_get "$id" compose_project 2>/dev/null || true)"
    if [ -z "$project_name" ]; then
        project_name="$(workvm_sandbox_container_project_name "$id")"
    fi
    (
        cd "$compose_dir"
        set -a
        # shellcheck disable=SC1091
        [ -f .env ] && source .env
        set +a
        export COMPOSE_PROJECT_NAME="$project_name"
        docker compose "$@"
    )
}

# Código do warm pool a partir do id (mut-dop-1137-0 → dop-1137; cov-tv-41-1 → tv-41).
workvm_sandbox_warm_pool_code() {
    printf '%s' "$1" | sed -E 's/^(mut|cov)-//; s/-[0-9]+$//'
}

# KEEP_POOL deixa mut-/cov-* Up de outros cards prendendo *_sb_net. Prune de
# Exited não basta. Destroy dos pools estrangeiros (não running_job), mais
# antigos primeiro — o gate do card atual recria o próprio pool.
# Uso: workvm_sandbox_reclaim_foreign_warm_pools <keep_sandbox_id>
workvm_sandbox_reclaim_foreign_warm_pools() {
    local keep_id="$1"
    local keep_code max destroyed=0 root id state updated line
    local -a candidates=()
    keep_code="$(workvm_sandbox_warm_pool_code "$keep_id")"
    max="${WORKVM_SANDBOX_RECLAIM_MAX:-8}"
    case "$max" in
        ''|*[!0-9]*) max=8 ;;
    esac
    [ "$max" -ge 1 ] || return 0
    root="$(workvm_sandbox_root)"
    [ -d "$root" ] || return 0

    while IFS= read -r id; do
        [ -n "$id" ] || continue
        case "$id" in
            mut-*|cov-*) ;;
            *) continue ;;
        esac
        case "$id" in
            "mut-${keep_code}-"*|"cov-${keep_code}-"*) continue ;;
        esac
        state="$(workvm_sandbox_meta_get "$id" state 2>/dev/null || true)"
        case "$state" in
            running_job|creating|destroying) continue ;;
        esac
        updated="$(workvm_sandbox_meta_get "$id" updated_at 2>/dev/null || true)"
        [ -n "$updated" ] || updated="1970-01-01T00:00:00Z"
        # 0 = tem container Up (libera *_sb_net de verdade); 1 = só meta.
        local live=1
        if docker ps --format '{{.Names}}' 2>/dev/null | grep -qE "^sb-${id}-"; then
            live=0
        fi
        candidates+=("${live}|${updated}|${id}")
    done < <(find "$root" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' 2>/dev/null | sort)

    [ "${#candidates[@]}" -gt 0 ] || return 0
    # Ordena sem pipe→while: destroy/docker leem stdin e esvaziavam o feed
    # (só 1 pool destruído → subnet ainda esgotado).
    mapfile -t candidates < <(printf '%s\n' "${candidates[@]}" | LC_ALL=C sort)
    for line in "${candidates[@]}"; do
        [ -n "$line" ] || continue
        # live|updated_at|id — pegar só o id (último campo).
        id="${line##*|}"
        [ -n "$id" ] || continue
        workvm_sandbox_log "subnet reclaim: destroy foreign warm pool $id (keep=${keep_code})"
        if declare -F workvm_sandbox_destroy >/dev/null 2>&1; then
            workvm_sandbox_destroy "$id" </dev/null || true
        else
            workvm_sandbox_container_destroy "$id" </dev/null || true
            if workvm_assert_safe_destructive_path "$(workvm_sandbox_dir "$id")"; then
                rm -rf "$(workvm_sandbox_dir "$id")"
            fi
        fi
        destroyed=$((destroyed + 1))
        [ "$destroyed" -ge "$max" ] && break
    done

    workvm_sandbox_log "subnet reclaim: destroyed $destroyed foreign mut/cov (max=$max keep=${keep_code})"
    WORKVM_SANDBOX_NET_MIN_AGE_S=0 workvm_sandbox_container_prune_unused_networks
    return 0
}

# compose up com prune; se subnetted → prune exited → reclaim foreign warm pools → retry.
# Uso: workvm_sandbox_container_compose_up_with_subnet_retry <id> <project> <project_name> <profile>
workvm_sandbox_container_compose_up_with_subnet_retry() {
    local id="$1" project="$2" project_name="$3" profile="$4"
    local up_out up_rc

    workvm_sandbox_container_prune_unused_networks
    workvm_sandbox_container_heal_networks "$project" "$project_name"
    set +e
    up_out="$(workvm_sandbox_container_compose "$id" --profile "$profile" up -d --remove-orphans 2>&1)"
    up_rc=$?
    set -e
    if [ "$up_rc" -eq 0 ]; then
        return 0
    fi
    if ! printf '%s\n' "$up_out" | grep -qi 'address pools have been fully subnetted'; then
        printf '%s\n' "$up_out" >&2
        return "$up_rc"
    fi

    workvm_sandbox_log "sandbox $id: subnet pool esgotado — prune exited + retry up"
    WORKVM_SANDBOX_NET_MIN_AGE_S=0 workvm_sandbox_container_prune_unused_networks
    workvm_sandbox_container_heal_networks "$project" "$project_name"
    set +e
    up_out="$(workvm_sandbox_container_compose "$id" --profile "$profile" up -d --remove-orphans 2>&1)"
    up_rc=$?
    set -e
    if [ "$up_rc" -eq 0 ]; then
        return 0
    fi
    if ! printf '%s\n' "$up_out" | grep -qi 'address pools have been fully subnetted'; then
        printf '%s\n' "$up_out" >&2
        return "$up_rc"
    fi

    # Vários rounds: reclaim (até RECLAIM_MAX por round) até o up passar ou
    # não destruir mais nada (N cards KEEP_POOL podem precisar >1 onda).
    local round=0 max_rounds="${WORKVM_SANDBOX_RECLAIM_ROUNDS:-4}"
    case "$max_rounds" in
        ''|*[!0-9]*) max_rounds=4 ;;
    esac
    while [ "$round" -lt "$max_rounds" ]; do
        round=$((round + 1))
        workvm_sandbox_log "sandbox $id: subnet ainda esgotado — reclaim foreign mut/cov (round $round/$max_rounds)"
        workvm_sandbox_reclaim_foreign_warm_pools "$id"
        workvm_sandbox_container_heal_networks "$project" "$project_name"
        set +e
        up_out="$(workvm_sandbox_container_compose "$id" --profile "$profile" up -d --remove-orphans 2>&1)"
        up_rc=$?
        set -e
        if [ "$up_rc" -eq 0 ]; then
            return 0
        fi
        if ! printf '%s\n' "$up_out" | grep -qi 'address pools have been fully subnetted'; then
            printf '%s\n' "$up_out" >&2
            return "$up_rc"
        fi
    done
    printf '%s\n' "$up_out" >&2
    return "$up_rc"
}

# Docker reiniciado (restart=no) deixa o sandbox "idle" no meta com o app parado.
# Religa antes do job; se o pool de subnets do Docker estiver esgotado, libera
# redes de apps exited, depois warm pools estrangeiros, e tenta o `up` de novo.
workvm_sandbox_container_ensure_running() {
    local id="$1"
    local service running project project_name profile
    service="$(workvm_sandbox_container_default_service "$id")"
    running="$(workvm_sandbox_container_compose "$id" ps -q --status running "$service" 2>/dev/null || true)"
    if [ -n "$running" ]; then
        return 0
    fi

    project="$(workvm_sandbox_meta_get "$id" project 2>/dev/null || true)"
    project_name="$(workvm_sandbox_meta_get "$id" compose_project 2>/dev/null || true)"
    profile="$(workvm_sandbox_meta_get "$id" profile 2>/dev/null || true)"
    [ -n "$project_name" ] || project_name="$(workvm_sandbox_container_project_name "$id")"
    [ -n "$profile" ] || profile="tests"

    workvm_sandbox_log "sandbox $id: service $service parado → compose up ($project_name profile=$profile)"
    workvm_sandbox_container_compose_up_with_subnet_retry "$id" "$project" "$project_name" "$profile"
}

workvm_sandbox_container_destroy() {
    local id="$1"
    local compose_dir project_name wt profile

    compose_dir="$(workvm_sandbox_meta_get "$id" compose_dir 2>/dev/null || true)"
    project_name="$(workvm_sandbox_meta_get "$id" compose_project 2>/dev/null || true)"
    wt="$(workvm_sandbox_meta_get "$id" worktrees 2>/dev/null || true)"
    profile="$(workvm_sandbox_meta_get "$id" profile 2>/dev/null || true)"
    profile="${profile:-tests}"

    if [ -n "$compose_dir" ] && [ -d "$compose_dir" ]; then
        workvm_sandbox_log "compose down -v ($project_name)"
        workvm_sandbox_container_compose "$id" --profile "$profile" down -v --remove-orphans 2>/dev/null \
            || workvm_sandbox_container_compose "$id" down -v --remove-orphans 2>/dev/null \
            || true
    elif [ -n "$project_name" ]; then
        docker compose -p "$project_name" down -v --remove-orphans 2>/dev/null || true
    fi

    # Remove leftover networks named after the project.
    if [ -n "$project_name" ]; then
        docker network ls --format '{{.Name}}' | grep -E "^${project_name}" \
            | while read -r net; do
                docker network rm "$net" 2>/dev/null || true
            done
    fi

    if [ -n "$wt" ] && [ -d "$wt" ]; then
        local project
        project="$(workvm_sandbox_meta_get "$id" project 2>/dev/null || true)"
        if ! workvm_assert_safe_destructive_path "$wt"; then
            workvm_sandbox_log "skip remove worktrees: path inseguro ($wt)"
            return 0
        fi
        if declare -F workvm_sandbox_load_project >/dev/null && [ -n "$project" ]; then
            workvm_sandbox_load_project "$project" 2>/dev/null || true
        fi
        if declare -F workvm_sandbox_project_remove_worktrees >/dev/null; then
            workvm_sandbox_project_remove_worktrees "$id" "$wt" || true
        else
            rm -rf "$wt"
        fi
    fi
}

workvm_sandbox_container_default_service() {
    local id="$1"
    local service
    service="${WORKVM_SANDBOX_SERVICE:-}"
    if [ -z "$service" ]; then
        service="$(workvm_sandbox_meta_get "$id" default_service 2>/dev/null || true)"
    fi
    printf '%s\n' "${service:-app}"
}

workvm_sandbox_container_exec() {
    local id="$1"
    shift
    local service
    service="$(workvm_sandbox_container_default_service "$id")"
    workvm_sandbox_container_compose "$id" exec -T "$service" "$@"
}

workvm_sandbox_container_run() {
    local id="$1"
    shift
    local service
    service="$(workvm_sandbox_container_default_service "$id")"
    workvm_sandbox_container_compose "$id" run --rm --no-deps "$service" "$@"
}

workvm_sandbox_container_publish_gui() {
    local id="$1"
    local attach="$2" # 1 attach, 0 detach
    local compose_dir project_name port_base profile

    compose_dir="$(workvm_sandbox_meta_get "$id" compose_dir)" || return 1
    project_name="$(workvm_sandbox_meta_get "$id" compose_project)" || return 1
    port_base="$(workvm_sandbox_meta_get "$id" port_base)" || return 1
    profile="$(workvm_sandbox_meta_get "$id" profile)" || true
    profile="${profile:-tests}"

    local project
    project="$(workvm_sandbox_meta_get "$id" project)"
    workvm_sandbox_load_project "$project" || return 1

    if ! declare -F workvm_sandbox_project_render_compose >/dev/null; then
        return 1
    fi

    local wt
    wt="$(workvm_sandbox_meta_get "$id" worktrees)"
    local mem cpus
    mem="$(workvm_sandbox_meta_get "$id" mem_limit 2>/dev/null || true)"
    cpus="$(workvm_sandbox_meta_get "$id" cpus 2>/dev/null || true)"

    WORKVM_SANDBOX_GUI="$attach" \
        workvm_sandbox_project_render_compose \
        "$id" "$compose_dir" "$wt" "$profile" "$port_base" \
        "${mem}" "${cpus}" || return 1

    case "${mem:-0}" in
        ''|0|0g|0m|0M)
            case "${cpus:-0}" in
                ''|0|0.0)
                    workvm_sandbox_strip_compose_resource_limits "$compose_dir"
                    ;;
            esac
            ;;
    esac

    workvm_sandbox_container_compose "$id" --profile "$profile" up -d --remove-orphans
}
