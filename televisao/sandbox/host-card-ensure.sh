# Hook Televisão: sobe API Laravel + Next namespaced no host (sem WorkVM).
# Problema: o slim (php -S no meta-dir) respondia 404 em /; o card precisa
# do stack de login (pgsql + backend + front) com portas/DNS por código.
# Shared data: pgsql/redis em hc-televisao-data (DB/prefixo por card).
# Sourced by lib/host-card.sh — define workvm_host_card_ensure_hook.

workvm_host_card_ensure_hook() {
    local id="$1"
    local dir="$2"
    local meta_repo git_root compose_dir port_base wt api front
    local code dns_slug public_dns_slug front_env pname app_url front_url meet_front meet_url
    local host_uid host_gid db_suffix api_db testing_db redis_prefix

    meta_repo="$(workvm_host_card_meta_repo)"
    git_root="$(workvm_host_card_git_root)"
    # shellcheck source=/dev/null
    source "${meta_repo}/lib/private_test_repos.sh"
    # shellcheck source=/dev/null
    workvm_host_card_source_proxy_lib televisao "$id"
    # shellcheck source=/dev/null
    source "${meta_repo}/televisao/sandbox/host-card-shared-data.sh"

    compose_dir="${dir}/compose"
    # Per-card clones (Olie-style). Live ~/git/televisao stays the login base.
    wt="${dir}/worktree"
    api="${wt}/televisao-api"
    front="${wt}/televisao-front"
    meet_front="${wt}/televisao-meet-front"
    port_base="$(python3 -c "import json;print(json.load(open('${dir}/meta.json'))['port_base'])")"
    code="$(python3 -c "import json;print(json.load(open('${dir}/meta.json'))['code'])")"
    dns_slug="$(workvm_host_card_dns_slug "$code")"
    public_dns_slug="$(workvm_host_card_public_dns_slug "$id" "$dns_slug")"
    host_uid="$(id -u)"
    host_gid="$(id -g)"
    app_url="http://api.${public_dns_slug}.olie.localhost"
    front_url="http://devframe.${public_dns_slug}.olie.localhost"
    meet_url="http://127.0.0.1:$((port_base + 2))"

    if [ ! -d "$api" ]; then
        workvm_host_card_log "clone do card ausente: ${api} (prepare_product_isolation)"
        return 1
    fi
    if [ ! -d "$front" ]; then
        workvm_host_card_log "clone do card ausente: ${front}"
        return 1
    fi

    # Tree oco (rm em massa) + pull pulado por branch ≠ preview → Docker COPY
    # composer.json/entrypoint not found. Heal já roda no ensure_clones; aqui
    # falha cedo com mensagem clara se o clone ainda estiver incompleto.
    # shellcheck source=/dev/null
    source "${meta_repo}/lib/common.sh"
    if ! workvm_ensure_repo_tracked_files "$api" \
        composer.json composer.lock docker/entrypoint.sh artisan; then
        workvm_host_card_log "televisao-api incompleto após restore — abortando build"
        return 1
    fi
    if ! workvm_ensure_repo_tracked_files "$front" package.json; then
        workvm_host_card_log "televisao-front incompleto após restore — abortando"
        return 1
    fi

    # .env da API (gitignored) — senão migrate/DB_HOST falham
    if [ ! -f "${api}/.env" ] && [ -f "${api}/.env.example" ]; then
        workvm_host_card_log "televisao-api/.env ausente — copiando de .env.example"
        cp -n "${api}/.env.example" "${api}/.env" || true
    fi
    workvm_host_card_televisao_ensure_shared_data || return 1
    db_suffix="$(workvm_host_card_televisao_db_suffix "$dns_slug")"
    api_db="db_${db_suffix}"
    testing_db="db_${db_suffix}_test"
    redis_prefix="hc_${db_suffix}_"
    workvm_host_card_televisao_provision_card_databases "$dns_slug" || return 1

    if [ -f "${api}/.env" ]; then
        _hc_tv_set_env "${api}/.env" HOST_UID "$host_uid"
        _hc_tv_set_env "${api}/.env" HOST_GID "$host_gid"
        _hc_tv_set_env "${api}/.env" DB_CONNECTION pgsql
        _hc_tv_set_env "${api}/.env" DB_HOST televisao-hc-pgsql
        _hc_tv_set_env "${api}/.env" DB_PORT 5432
        _hc_tv_set_env "${api}/.env" DB_DATABASE "$api_db"
        _hc_tv_set_env "${api}/.env" DB_USERNAME root
        _hc_tv_set_env "${api}/.env" DB_PASSWORD password
        _hc_tv_set_env "${api}/.env" REDIS_HOST televisao-hc-redis
        _hc_tv_set_env "${api}/.env" REDIS_PREFIX "$redis_prefix"
        _hc_tv_set_env "${api}/.env" APP_URL "$app_url"
        _hc_tv_set_env "${api}/.env" FRONTEND_URL "${front_url}/"
        _hc_tv_set_env "${api}/.env" BROADCAST_CONNECTION log
    fi

    # Next: URLs DNS do card (não localhost:8000 da WorkVM)
    front_env="${dir}/front.env.local"
    cat >"$front_env" <<EOF
NEXT_PUBLIC_API_URL="${app_url}/api/"
NEXT_PUBLIC_API_IMAGE_URL="${app_url}/storage/"
NEXT_PUBLIC_REVERB_APP_KEY=my-app-key
NEXT_PUBLIC_REVERB_HOST=localhost
NEXT_PUBLIC_REVERB_PORT=8080
NEXT_PUBLIC_REVERB_SCHEME=http
NEXT_PUBLIC_MEET_URL=http://localhost:3001/meet/enterscience
EOF

    mkdir -p "$compose_dir/artifacts"
    cp -f "${meta_repo}/televisao/sandbox/compose.host.yml" "$compose_dir/compose.yaml"
    cp -f "${meta_repo}/televisao/sandbox/compose.host-shared-data.yml" \
        "$compose_dir/compose.host-shared-data.yml"
    local compose_e2e
    compose_e2e="$(workvm_host_card_prefer_meta_file televisao "$id" \
        televisao/sandbox/compose.e2e-host.yml \
        "${meta_repo}/televisao/sandbox/compose.e2e-host.yml")"
    cp -f "$compose_e2e" "$compose_dir/compose.e2e-host.yml"
    # Dockerfile precisa estar no context do build (BuildKit recusa path fora)
    cp -f "${meta_repo}/televisao/sandbox/Dockerfile.host-api" "${api}/Dockerfile.host-card"
    if [ -d "${api}/.git" ] || [ -f "${api}/.git" ]; then
        mkdir -p "${api}/.git/info"
        touch "${api}/.git/info/exclude"
        if ! grep -qxF '/Dockerfile.host-card' "${api}/.git/info/exclude" 2>/dev/null; then
            printf '/Dockerfile.host-card\n' >>"${api}/.git/info/exclude"
        fi
    fi

    pname="hc-${id}"
    # E2E por card (hc-<id>-televisao-*-e2e-1), não o container fixo do login.
    # Suíte privada: clone no meta worktree do card (branch = branch do produto).
    local e2e_front e2e_meet suite_branch=""
    suite_branch="$(workvm_private_test_card_branch televisao "$code" || true)"
    workvm_ensure_project_private_test_clones televisao "${dir}/worktree/git/televisao" "$suite_branch" || return 1
    workvm_ensure_project_private_test_clones televisao "${git_root}/televisao" "" || true
    e2e_front="${dir}/worktree/git/televisao/televisao-front-e2e"
    e2e_meet="${dir}/worktree/git/televisao/televisao-meet-front-e2e"
    [ -d "$e2e_front" ] || e2e_front="${git_root}/televisao/televisao-front-e2e"
    [ -d "$e2e_meet" ] || e2e_meet="${git_root}/televisao/televisao-meet-front-e2e"
    {
        printf 'COMPOSE_PROJECT_NAME=%s\n' "$pname"
        printf 'SB_API=%s\n' "$api"
        printf 'SB_FRONT=%s\n' "$front"
        printf 'SB_MEET_FRONT=%s\n' "$meet_front"
        printf 'SB_FRONT_ENV=%s\n' "$front_env"
        printf 'SB_DOCKERFILE=Dockerfile.host-card\n'
        printf 'SB_DNS_SLUG=%s\n' "$dns_slug"
        printf 'SB_PORT_API=%s\n' "$port_base"
        printf 'SB_PORT_FRONT=%s\n' "$((port_base + 1))"
        printf 'SB_PORT_MEET=%s\n' "$((port_base + 2))"
        printf 'HOST_UID=%s\n' "$host_uid"
        printf 'HOST_GID=%s\n' "$host_gid"
        printf 'DB_DATABASE=%s\n' "$api_db"
        printf 'DB_USERNAME=root\n'
        printf 'DB_PASSWORD=password\n'
        printf 'SB_DB_DATABASE=%s\n' "$api_db"
        printf 'SB_TESTING_DATABASE=%s\n' "$testing_db"
        printf 'SB_REDIS_PREFIX=%s\n' "$redis_prefix"
        printf 'APP_URL=%s\n' "$app_url"
        printf 'FRONTEND_URL=%s/\n' "$front_url"
        printf 'HC_BACKEND_IMAGE=televisao-backend:host-card\n'
        printf 'SB_E2E_FRONT=%s\n' "$e2e_front"
        printf 'SB_E2E_MEET=%s\n' "$e2e_meet"
        printf 'E2E_BASE_URL=%s\n' "$front_url"
        printf 'E2E_API_URL=%s\n' "$app_url"
        printf 'E2E_MEET_BASE_URL=%s\n' "$meet_url"
        printf 'E2E_WORKERS=%s\n' "${E2E_WORKERS:-${WORKVM_TV_E2E_WORKERS:-12}}"
        workvm_host_card_write_resource_env
        printf 'COMPOSE_FILE=compose.yaml:compose.host-shared-data.yml:compose.e2e-host.yml\n'
    } >"$compose_dir/.env"

    mkdir -p \
        "${e2e_front}/test-results" "${e2e_front}/playwright-report" \
        "${e2e_meet}/test-results" "${e2e_meet}/playwright-report"
    chmod -R a+rwX \
        "${e2e_front}/test-results" "${e2e_front}/playwright-report" \
        "${e2e_meet}/test-results" "${e2e_meet}/playwright-report" 2>/dev/null || true

    workvm_host_card_apply_compose_limits "$compose_dir"

    python3 - "$dir/meta.json" "$pname" "$compose_dir" "$dns_slug" "$public_dns_slug" "$port_base" \
        "$api_db" "$testing_db" "$redis_prefix" <<'PY'
import json, os, sys
path, pname, compose_dir, slug, public_slug, port_base, api_db, testing_db, redis_prefix = sys.argv[1:10]
port_base = int(port_base)
with open(path, encoding="utf-8") as f:
    meta = json.load(f)
meta["compose_project"] = pname
meta["compose_dir"] = compose_dir
meta["stack"] = "televisao-host"
meta["shared_data"] = "hc-televisao-data"
meta["dns_slug"] = slug
meta["public_dns_slug"] = public_slug
meta["db_database"] = api_db
meta["testing_database"] = testing_db
meta["redis_prefix"] = redis_prefix
meta["api_dns"] = f"http://api.{public_slug}.olie.localhost"
meta["front_dns"] = f"http://devframe.{public_slug}.olie.localhost"
meta["api_url"] = f"http://127.0.0.1:{port_base}"
meta["front_url"] = f"http://127.0.0.1:{port_base + 1}"
meta["meet_front_url"] = f"http://127.0.0.1:{port_base + 2}"
meta["api_worktree"] = os.path.join(os.path.dirname(path), "worktree")
with open(path, "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2)
    f.write("\n")
PY

    # Troca slim → host: derruba o stub antigo se ainda existir
    (
        cd "$compose_dir"
        set -a
        # shellcheck disable=SC1091
        source .env
        set +a
        export COMPOSE_PROJECT_NAME="$pname"
        docker compose --profile slim down --remove-orphans 2>/dev/null || true
        docker compose down --remove-orphans 2>/dev/null || true
    ) || true

    workvm_host_card_heal_card_stack_networks "$pname" hc-televisao-data || true

    # setup.sh runs migrate before config:clear. Stale bootstrap/cache/config.php
    # from the shared live clone can point migrate at another DB while the card
    # DB stays empty — then ensure_db_seed hits missing tables.
    rm -f "${api}/bootstrap/cache/config.php"

    workvm_host_card_log "compose up ($pname) — build backend se preciso"
    # prune + retry se address pools esgotados (mut/cov / close só-stop).
    workvm_host_card_compose_up "$compose_dir" "$pname" \
        up -d --build --remove-orphans || return 1

    workvm_host_card_televisao_wait_api "$compose_dir" "$pname" || return 1
    # setup.sh only db:seeds when storage/app/.docker_initialized is missing —
    # that flag lives on the shared live clone, while the card has a new DB →
    # empty users and e2e seeds fail (Doctor/ModelNotFound).
    workvm_host_card_televisao_ensure_db_seed "$id" || return 1
    # Proxy DNS é obrigatório para e2e (E2E_* → *.{slug}.olie.localhost → :80).
    if ! workvm_host_card_proxy_ensure; then
        workvm_host_card_log "proxy DNS falhou no 1º ensure — retry após fix Caddyfile"
        workvm_host_card_proxy_fix_caddyfile_path 2>/dev/null || true
        workvm_host_card_proxy_ensure \
            || workvm_host_card_log "ERROR proxy DNS down — e2e em *.olie.localhost vai recusar conexão; portas :${port_base}/:$((port_base + 1)) ainda OK"
    elif ! workvm_host_card_proxy_probe "$public_dns_slug"; then
        workvm_host_card_log "WARNING proxy Up mas probe falhou em devframe.${public_dns_slug}.olie.localhost — confira Caddyfile / portas"
    fi

    # Derruba os containers fixos do login (nome por projeto) se ainda existirem —
    # o card agora tem hc-<id>-televisao-*-e2e-1 no próprio compose.
    workvm_host_card_televisao_retire_project_e2e_containers || true

    workvm_host_card_log "API  ${app_url}  (→ :${port_base})"
    workvm_host_card_log "Front ${front_url}  (→ :$((port_base + 1)))"
    workvm_host_card_log "Meet  ${meet_url}"
    workvm_host_card_log "e2e  hc-${id}-televisao-front-e2e-1 / hc-${id}-televisao-meet-front-e2e-1"
}

# Seed the card DB when empty (login e2e users: doctor1@, clinic-admin@, …).
# Also migrate if schema is missing (stale config cache / skipped seed flag).
workvm_host_card_televisao_ensure_db_seed() {
    local id="$1"
    local container="hc-${id}-backend-1"
    local users has_migrations

    if ! docker exec "$container" php -v >/dev/null 2>&1; then
        workvm_host_card_log "ensure_db_seed: container ausente (${container})"
        return 1
    fi
    has_migrations="$(
        docker exec "$container" php artisan tinker --execute 'echo Schema::hasTable("migrations") ? "1" : "0";' 2>/dev/null \
            | tr -d '[:space:]' | grep -oE '^[01]$' | tail -n1 || true
    )"
    if [ "${has_migrations:-0}" != "1" ]; then
        workvm_host_card_log "DB sem schema (card namespaced) — php artisan migrate --force"
        docker exec "$container" php artisan migrate --force --no-interaction || return 1
    fi
    users="$(
        docker exec "$container" php artisan tinker --execute 'echo \App\Models\User::count();' 2>/dev/null \
            | tr -d '[:space:]' | grep -oE '^[0-9]+$' | tail -n1 || true
    )"
    if [ -n "${users:-}" ] && [ "$users" -gt 0 ] 2>/dev/null; then
        workvm_host_card_log "DB já tem ${users} users — skip db:seed"
        return 0
    fi
    workvm_host_card_log "DB sem users (card namespaced) — php artisan db:seed"
    docker exec "$container" php artisan db:seed --force --no-interaction
}

# Remove containers de nome fixo (login / E2E_COMPOSE_DIRS) para não colidir
# com hc-<id>-televisao-*-e2e-1 nem ficar órfãos após close do card.
workvm_host_card_televisao_retire_project_e2e_containers() {
    local c
    for c in televisao-front-e2e televisao-meet-front-e2e; do
        if docker inspect "$c" >/dev/null 2>&1; then
            workvm_host_card_log "e2e legado ($c) → rm (agora é por card)"
            docker rm -f "$c" >/dev/null 2>&1 || true
        fi
    done
}

# KEY=value no .env sem apagar o resto (sed in-place).
_hc_tv_set_env() {
    local file="$1" key="$2" value="$3"
    if grep -q "^${key}=" "$file" 2>/dev/null; then
        sed -i "s|^${key}=.*|${key}=${value}|" "$file"
    else
        printf '%s=%s\n' "$key" "$value" >>"$file"
    fi
}

# Espera /up (composer+migrate no setup.sh podem levar minutos no 1º boot).
workvm_host_card_televisao_wait_api() {
    local compose_dir="$1"
    local pname="$2"
    local i port

    port="$(python3 -c "import re;print(re.search(r'^SB_PORT_API=(\d+)', open('${compose_dir}/.env').read(), re.M).group(1))")"
    workvm_host_card_log "aguardando API /up em :${port}…"
    for i in $(seq 1 120); do
        if curl -fsS --connect-timeout 2 "http://127.0.0.1:${port}/up" >/dev/null 2>&1; then
            workvm_host_card_log "API pronta"
            return 0
        fi
        sleep 3
    done
    workvm_host_card_log "API não respondeu /up a tempo — veja: docker compose -p ${pname} logs backend"
    return 1
}
