# Plugin Locav para o Sandbox Manager.
# Problema: mutation/Pest no mesmo Sail corrompiam o DB; sem sandbox namespaced.
# Isola worktree por sandbox; PostgreSQL/Redis via hc-locav-data com DB/prefixo.
# Opt-out: WORKVM_SANDBOX_SHARED_DATA=0.

# PHP 8.3 + pdo_pgsql + PCOV + Composer. A imagem stock php:8.3-cli não sobe o Artisan.
workvm_sandbox_locav_ensure_sandbox_image() {
    local meta_repo dockerfile want have
    meta_repo="$(workvm_sandbox_meta_repo)"
    dockerfile="${meta_repo}/locav/sandbox/Dockerfile.app"
    if [ ! -f "$dockerfile" ]; then
        workvm_sandbox_log "Dockerfile.app ausente: $dockerfile"
        return 1
    fi
    want="$(sha256sum "$dockerfile" | awk '{print $1}')"
    have="$(docker image inspect locav/api-sandbox:latest \
        --format '{{index .Config.Labels "workvm.dockerfile_sha"}}' 2>/dev/null || true)"
    if [ -n "$have" ] && [ "$have" = "$want" ]; then
        return 0
    fi
    workvm_sandbox_log "build locav/api-sandbox:latest (PHP 8.3 + PCOV; sha=${want:0:12})"
    docker build \
        -t locav/api-sandbox:latest \
        --label "workvm.dockerfile_sha=${want}" \
        -f "$dockerfile" \
        "${meta_repo}/locav/sandbox"
}

# Jobs de Coverage/Mutation passam TMPDIR=/tmp/pest-hc. Sem o diretório o
# ParaTest aborta no touch() do worker_* e o Coverage sai error (sem Clover).
workvm_sandbox_locav_ensure_pest_tmpdir() {
    local id="$1"
    workvm_sandbox_container_compose "$id" exec -T app mkdir -p /tmp/pest-hc
}

# O sync exclui bootstrap/cache, storage/framework e storage/app/{public,private}.
# Sem esses diretórios o package:discover falha ("directory must be present and writable").
# chmod no container: uploads de Pest nascem como nobody e o host não consegue apagá-los.
# find limpa leftovers (materials/*.png) para o disco do sandbox não crescer entre jobs.
workvm_sandbox_locav_ensure_writable_dirs() {
    local id="$1"
    workvm_sandbox_container_compose "$id" exec -T \
        -w /work/LocavApi \
        app sh -c 'mkdir -p bootstrap/cache storage/app/private storage/app/public storage/framework/cache/data storage/framework/sessions storage/framework/testing storage/framework/views storage/logs && find storage/app/public storage/app/private -mindepth 1 -delete 2>/dev/null || true && chmod -R ugo+rwx bootstrap/cache storage'
    workvm_sandbox_locav_ensure_pest_tmpdir "$id" || return 1
}

# O worktree git não traz vendor/. Sem isto o artisan do cache de teste não sobe.
# Auth: LocavApi usa Sanctum (não Passport) — sem passport:keys / oauth-*.key.
workvm_sandbox_locav_ensure_vendor() {
    local id="$1"
    local wt api lock_sha stamp
    wt="$(workvm_sandbox_meta_get "$id" worktrees 2>/dev/null || true)"
    [ -n "$wt" ] || return 0
    api="${wt}/LocavApi"
    [ -f "${api}/composer.lock" ] || return 0
    workvm_sandbox_locav_ensure_writable_dirs "$id" || return 1
    lock_sha="$(sha256sum "${api}/composer.lock" | awk '{print $1}')"
    stamp="${api}/vendor/.workvm-lock-sha"
    if [ -x "${api}/vendor/bin/pest" ] && [ -f "$stamp" ] && [ "$(cat "$stamp")" = "$lock_sha" ]; then
        return 0
    fi
    workvm_sandbox_log "composer install no sandbox $id"
    workvm_sandbox_container_compose "$id" exec -T \
        -w /work/LocavApi \
        -e COMPOSER_ALLOW_SUPERUSER=1 \
        app composer install --no-interaction --prefer-dist --no-progress || return 1
    [ -x "${api}/vendor/bin/pest" ] || {
        workvm_sandbox_log "vendor/bin/pest ausente após composer install em $api"
        return 1
    }
    # vendor/ nasce do Composer no container, como root. O manager roda como o usuário do host.
    printf '%s\n' "$lock_sha" | workvm_sandbox_container_compose "$id" exec -T \
        -w /work/LocavApi \
        app tee vendor/.workvm-lock-sha >/dev/null || return 1
}

workvm_sandbox_project_max() {
    # 0 = sem teto. A contagem é global: max=2 com sandboxes cov/mut de outros
    # cards bloqueava create cov-lcv-* (48/2) e o Coverage saía needs_work sem Pest.
    # Cap explícito: WORKVM_SANDBOX_MAX=N.
    printf '%s\n' "${WORKVM_SANDBOX_MAX:-0}"
}

# Uncapped by default (manager); keep hooks for WORKVM_SANDBOX_USE_PROJECT_LIMITS=1.
workvm_sandbox_project_mem_limit() {
    : "$1"
    printf '0\n'
}

workvm_sandbox_project_cpus() {
    : "$1"
    printf '0\n'
}

workvm_sandbox_project_repos() {
    printf '%s\n' LocavApi locav-front
}

workvm_sandbox_locav_db_slug() {
    local id="$1"
    local s
    s="$(printf '%s' "$id" | tr '[:upper:]' '[:lower:]' | tr '-' '_' | tr -c 'a-z0-9_' '_' | sed 's/__*/_/g; s/^_//; s/_$//')"
    printf 'sb_%s\n' "$s"
}

workvm_sandbox_locav_shared_data_enabled() {
    case "${WORKVM_SANDBOX_SHARED_DATA:-1}" in
        0|false|no|off) return 1 ;;
        *) return 0 ;;
    esac
}

workvm_sandbox_locav_load_shared_data() {
    local meta_repo
    meta_repo="$(workvm_sandbox_meta_repo)"
    if declare -F workvm_host_card_locav_ensure_shared_data >/dev/null; then
        return 0
    fi
    if ! declare -F workvm_host_card_root >/dev/null; then
        workvm_host_card_root() {
            printf '%s\n' "${WORKVM_HOST_CARD_ROOT:-${XDG_DATA_HOME:-$HOME/.local/share}/workvm/host-cards}"
        }
        workvm_host_card_meta_repo() { workvm_sandbox_meta_repo; }
        workvm_host_card_log() { printf 'workvm-host-card: %s\n' "$*" >&2; }
    fi
    # shellcheck source=/dev/null
    source "${meta_repo}/locav/sandbox/host-card-shared-data.sh"
}

workvm_locav_load_testing_db_cache() {
    local meta_repo
    meta_repo="$(workvm_sandbox_meta_repo)"
    if declare -F workvm_locav_testing_db_cache_ensure_for_sandbox >/dev/null; then
        return 0
    fi
    # shellcheck source=/dev/null
    source "${meta_repo}/locav/sandbox/testing-db-cache.sh"
}

# create / após sync / antes do job: dump hit|rebuild + import + patch TestCase.
workvm_sandbox_locav_ensure_testing_db_cache() {
    local id="$1"
    local wt="${2:-}"
    local testing_db api_db

    workvm_sandbox_locav_ensure_vendor "$id" || return 1
    workvm_sandbox_locav_shared_data_enabled || return 0
    workvm_locav_load_testing_db_cache || return 1
    if [ -z "$wt" ]; then
        wt="$(workvm_sandbox_meta_get "$id" worktrees 2>/dev/null || true)"
    fi
    [ -n "$wt" ] || return 0
    testing_db="$(workvm_sandbox_meta_get "$id" testing_database 2>/dev/null || true)"
    api_db="$(workvm_sandbox_meta_get "$id" db_database 2>/dev/null || true)"
    if [ -z "$testing_db" ]; then
        testing_db="db_$(workvm_sandbox_locav_db_slug "$id")_test"
    fi
    if [ -z "$api_db" ]; then
        api_db="db_$(workvm_sandbox_locav_db_slug "$id")"
    fi
    workvm_locav_testing_db_cache_ensure_for_sandbox "$id" "$wt" "$testing_db" "$api_db"
}

# Após compose up: pg_dump cache → testing/api DBs + patch TestCase no worktree.
workvm_sandbox_project_after_up() {
    local id="$1"
    local wt="$2"

    workvm_sandbox_locav_ensure_testing_db_cache "$id" "$wt"
}

workvm_sandbox_locav_patch_mutate_plugin() {
    local id="$1"
    local wt api vendor patcher
    wt="$(workvm_sandbox_meta_get "$id" worktrees 2>/dev/null || true)"
    [ -n "$wt" ] || return 0
    api="${wt}/LocavApi"
    vendor="${api}/vendor"
    [ -f "${vendor}/pestphp/pest-plugin-mutate/src/Tester/MutationTestRunner.php" ] || return 0
    patcher="$(workvm_sandbox_meta_repo)/lib/mutation/patch_mutate_plugin.py"
    [ -f "$patcher" ] || {
        workvm_sandbox_log "patch_mutate_plugin ausente: $patcher"
        return 1
    }
    python3 "$patcher" --vendor "$vendor"
}

workvm_sandbox_project_before_job() {
    local id="$1"
    # TMPDIR dos jobs; ParaTest (pest --parallel) cria worker_* aqui e aborta se faltar.
    workvm_sandbox_locav_ensure_pest_tmpdir "$id" || return 1
    workvm_sandbox_locav_ensure_testing_db_cache "$id"
    # composer install do before_job restaura o plugin stock; Mutation reaplica o filtro.
    workvm_sandbox_locav_patch_mutate_plugin "$id"
}

workvm_sandbox_project_after_sync() {
    local id="$1"
    # $2=repo — só LocavApi precisa do cache de DB
    [ "${2:-LocavApi}" = "LocavApi" ] || return 0
    workvm_sandbox_locav_ensure_testing_db_cache "$id"
}

workvm_sandbox_locav_write_env() {
    local src_env="$1"
    local dest_env="$2"
    local api_db="${3:-locav}"
    local redis_prefix="${4:-}"
    local testing_db="${5:-locav_test}"
    local db_host=postgresql
    local redis_host=redis

    if workvm_sandbox_locav_shared_data_enabled; then
        db_host=locav-hc-pgsql
        redis_host=locav-hc-redis
        [ -n "$redis_prefix" ] || redis_prefix="${api_db}_"
    fi

    if [ -f "$src_env" ]; then
        cp -f "$src_env" "$dest_env"
    elif [ -f "$(dirname "$src_env")/example.env" ]; then
        cp -f "$(dirname "$src_env")/example.env" "$dest_env"
    else
        printf 'APP_KEY=base64:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=\n' >"$dest_env"
    fi
    if [ -f "$dest_env" ]; then
        sed -i -E '/^[A-Z][A-Z0-9_]*=[[:space:]]*$/d' "$dest_env"
    fi
    local key val
    for key in \
        DB_CONNECTION=pgsql \
        "DB_HOST=${db_host}" \
        DB_PORT=5432 \
        "DB_DATABASE=${api_db}" \
        DB_USERNAME=root \
        DB_PASSWORD=password \
        "REDIS_HOST=${redis_host}" \
        REDIS_PORT=6379 \
        REDIS_PASSWORD=null \
        "REDIS_PREFIX=${redis_prefix}"
    do
        val="${key#*=}"
        key="${key%%=*}"
        if grep -q "^${key}=" "$dest_env" 2>/dev/null; then
            sed -i "s|^${key}=.*|${key}=${val}|" "$dest_env"
        else
            printf '%s=%s\n' "$key" "$val" >>"$dest_env"
        fi
    done
    local dest_testing="${dest_env}.testing"
    if [ -f "${src_env}.testing" ]; then
        cp -f "${src_env}.testing" "$dest_testing"
    elif [ -f "$dest_env" ]; then
        cp -f "$dest_env" "$dest_testing"
    fi
    if [ -f "$dest_testing" ]; then
        for key in \
            DB_CONNECTION=pgsql \
            "DB_HOST=${db_host}" \
            "DB_DATABASE=${testing_db}" \
            "REDIS_HOST=${redis_host}" \
            "REDIS_PREFIX=${redis_prefix}"
        do
            val="${key#*=}"
            key="${key%%=*}"
            if grep -q "^${key}=" "$dest_testing" 2>/dev/null; then
                sed -i "s|^${key}=.*|${key}=${val}|" "$dest_testing"
            else
                printf '%s=%s\n' "$key" "$val" >>"$dest_testing"
            fi
        done
    fi
}

workvm_sandbox_project_prepare_worktrees() {
    local id="$1"
    local wt="$2"
    local from_commit="${3:-}"
    local git_root project_root repo src dest
    local db_slug api_db testing_db redis_prefix
    git_root="$(workvm_sandbox_git_root)"
    project_root="${git_root}/locav"
    db_slug="$(workvm_sandbox_locav_db_slug "$id")"
    api_db="db_${db_slug}"
    testing_db="db_${db_slug}_test"
    redis_prefix="${db_slug}_"

    mkdir -p "$wt/e2e"
    if [ ! -f "$wt/index.php" ]; then
        printf '<?php echo "sandbox %s\\n";\n' "$id" >"$wt/index.php"
    fi
    printf 'sandbox=%s\n' "$id" >"$wt/.sandbox-id"

    local exclude="${project_root}/.git/info/exclude"
    if [ -d "${project_root}/.git" ] || [ -f "${project_root}/.git" ]; then
        mkdir -p "$(dirname "$exclude")"
        touch "$exclude"
        if ! grep -qxF '/.sandboxes/' "$exclude" 2>/dev/null; then
            printf '/.sandboxes/\n' >>"$exclude"
        fi
    fi
    exclude="$(workvm_sandbox_meta_repo)/.git/info/exclude"
    if [ -d "$(dirname "$exclude")" ]; then
        mkdir -p "$(dirname "$exclude")"
        touch "$exclude"
        if ! grep -qxF '/locav/.sandboxes/' "$exclude" 2>/dev/null; then
            printf '/locav/.sandboxes/\n' >>"$exclude"
        fi
    fi

    while IFS= read -r repo; do
        [ -n "$repo" ] || continue
        src="${project_root}/${repo}"
        dest="${wt}/${repo}"
        if [ -d "${src}/.git" ] || [ -f "${src}/.git" ]; then
            if [ -d "$dest" ]; then
                continue
            fi
            workvm_sandbox_log "worktree $repo → $dest"
            if [ -n "$from_commit" ] && git -C "$src" cat-file -e "${from_commit}^{commit}" 2>/dev/null; then
                git -C "$src" worktree add --detach "$dest" "$from_commit"
            elif [ -n "$from_commit" ]; then
                workvm_sandbox_log "from_commit $from_commit absent in $repo; using HEAD"
                git -C "$src" worktree add --detach "$dest" HEAD
            else
                git -C "$src" worktree add --detach "$dest" HEAD
            fi
            if [ "$repo" = "LocavApi" ]; then
                workvm_sandbox_locav_write_env "${src}/.env" "${dest}/.env" \
                    "$api_db" "$redis_prefix" "$testing_db"
            fi
        else
            mkdir -p "$dest"
            printf '# clone %s ausente neste host; dir vazio no sandbox\n' "$repo" >"$dest/README.sandbox.md"
        fi
    done < <(workvm_sandbox_project_repos)
}

workvm_sandbox_project_remove_worktrees() {
    local id="$1"
    local wt="$2"
    local git_root project_root repo src dest db_slug
    git_root="$(workvm_sandbox_git_root)"
    project_root="${git_root}/locav"

    if workvm_sandbox_locav_shared_data_enabled; then
        db_slug="$(workvm_sandbox_locav_db_slug "$id")"
        workvm_sandbox_locav_load_shared_data || true
        if declare -F workvm_host_card_locav_drop_card_databases >/dev/null; then
            workvm_sandbox_log "drop shared DBs for $db_slug"
            workvm_host_card_locav_drop_card_databases "$db_slug" || true
        fi
    fi

    while IFS= read -r repo; do
        [ -n "$repo" ] || continue
        src="${project_root}/${repo}"
        dest="${wt}/${repo}"
        if [ -d "${src}/.git" ] || [ -f "${src}/.git" ]; then
            if [ -d "$dest" ]; then
                git -C "$src" worktree remove --force "$dest" 2>/dev/null \
                    || rm -rf "$dest"
            fi
        fi
    done < <(workvm_sandbox_project_repos)

    rm -rf "$wt"
}

workvm_sandbox_project_render_compose() {
    local id="$1"
    local compose_dir="$2"
    local wt="$3"
    local profile="$4"
    local port_base="$5"
    local mem="${6:-1g}"
    local cpus="${7:-1.0}"
    local gui="${WORKVM_SANDBOX_GUI:-0}"
    local meta_repo tmpl
    local db_slug api_db testing_db redis_prefix shared=0

    meta_repo="$(workvm_sandbox_meta_repo)"
    tmpl="${meta_repo}/locav/sandbox/compose.slim.yml"
    workvm_sandbox_locav_ensure_sandbox_image || return 1
    db_slug="$(workvm_sandbox_locav_db_slug "$id")"
    api_db="db_${db_slug}"
    testing_db="db_${db_slug}_test"
    redis_prefix="${db_slug}_"

    mkdir -p "$compose_dir/artifacts" "$wt/e2e"
    cp -f "$tmpl" "$compose_dir/compose.yaml"
    cp -f "${meta_repo}/locav/sandbox/compose.gui.yml" "$compose_dir/compose.gui.yml"

    if workvm_sandbox_locav_shared_data_enabled; then
        shared=1
        workvm_sandbox_locav_load_shared_data || return 1
        workvm_sandbox_log "shared data (hc-locav-data) para sandbox $id → $api_db"
        workvm_host_card_locav_ensure_shared_data || return 1
        workvm_host_card_locav_provision_card_databases "$db_slug" || return 1
        cp -f "${meta_repo}/locav/sandbox/compose.sandbox-shared-data.yml" \
            "$compose_dir/compose.sandbox-shared-data.yml"
    fi

    local api_port=$((port_base + 0))
    local pname
    pname="$(workvm_sandbox_container_project_name "$id")"
    {
        printf 'COMPOSE_PROJECT_NAME=%s\n' "$pname"
        printf 'SB_WORKTREE=%s\n' "$wt"
        printf 'SB_MEM=%s\n' "$mem"
        printf 'SB_CPUS=%s\n' "$cpus"
        printf 'SB_PORT_API=%s\n' "$api_port"
        printf 'SB_PORT_FRONT=%s\n' "$((port_base + 1))"
        if [ "$shared" = "1" ]; then
            printf 'SB_DB_DATABASE=%s\n' "$api_db"
            printf 'SB_TESTING_DATABASE=%s\n' "$testing_db"
            printf 'SB_REDIS_PREFIX=%s\n' "$redis_prefix"
            if [ "$gui" = "1" ] || [ "$gui" = "true" ]; then
                printf 'COMPOSE_FILE=compose.yaml:compose.gui.yml:compose.sandbox-shared-data.yml\n'
            else
                printf 'COMPOSE_FILE=compose.yaml:compose.sandbox-shared-data.yml\n'
            fi
        elif [ "$gui" = "1" ] || [ "$gui" = "true" ]; then
            printf 'COMPOSE_FILE=compose.yaml:compose.gui.yml\n'
        else
            printf 'COMPOSE_FILE=compose.yaml\n'
        fi
    } >"$compose_dir/.env"

    if declare -F workvm_sandbox_meta_set >/dev/null; then
        if [ "$shared" = "1" ]; then
            workvm_sandbox_meta_set "$id" shared_data hc-locav-data
            workvm_sandbox_meta_set "$id" db_slug "$db_slug"
            workvm_sandbox_meta_set "$id" db_database "$api_db"
            workvm_sandbox_meta_set "$id" testing_database "$testing_db"
        else
            workvm_sandbox_meta_set "$id" shared_data ""
        fi
    fi
}
