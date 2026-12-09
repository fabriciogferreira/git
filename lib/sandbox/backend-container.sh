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

    workvm_sandbox_container_prune_unused_networks
    workvm_sandbox_container_heal_networks "$project" "$project_name"

    workvm_sandbox_log "compose up ($project_name profile=$profile)"
    workvm_sandbox_container_compose "$id" --profile "$profile" up -d --remove-orphans || return 1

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

# Docker reiniciado (restart=no) deixa o sandbox "idle" no meta com o app parado.
# Religa antes do job; se o pool de subnets do Docker estiver esgotado, libera
# redes de apps exited e tenta o `up` de novo uma vez.
workvm_sandbox_container_ensure_running() {
    local id="$1"
    local service running project project_name profile up_out up_rc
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
    workvm_sandbox_container_prune_unused_networks
    workvm_sandbox_container_heal_networks "$project" "$project_name"
    set +e
    up_out="$(workvm_sandbox_container_compose "$id" --profile "$profile" up -d --remove-orphans 2>&1)"
    up_rc=$?
    set -e
    if [ "$up_rc" -eq 0 ]; then
        return 0
    fi
    if printf '%s\n' "$up_out" | grep -qi 'address pools have been fully subnetted'; then
        workvm_sandbox_log "sandbox $id: subnet pool esgotado — prune exited + retry up"
        WORKVM_SANDBOX_NET_MIN_AGE_S=0 workvm_sandbox_container_prune_unused_networks
        workvm_sandbox_container_heal_networks "$project" "$project_name"
        workvm_sandbox_container_compose "$id" --profile "$profile" up -d --remove-orphans
        return $?
    fi
    printf '%s\n' "$up_out" >&2
    return "$up_rc"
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

    workvm_sandbox_container_compose "$id" --profile "$profile" up -d --remove-orphans
}
