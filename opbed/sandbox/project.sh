# Plugin Opbed para o Sandbox Manager.
# Problema: mutation/Pest no host-card gravariam em opbed_local.
# Isola worktree e um PostgreSQL por sandbox. Opbed não tem cards e não
# usa Redis; não há stack compartilhada hc-opbed-data / opbed-hc-*.

workvm_sandbox_project_max() {
    # 0 = sem teto. A contagem é global: max=2 com sandboxes cov/mut de outros
    # cards bloqueava create cov-opbed-* e o Coverage saía error sem Pest.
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
    printf '%s\n' opbed-backend opbed-frontend
}

workvm_sandbox_opbed_db_slug() {
    local id="$1"
    local s
    s="$(printf '%s' "$id" | tr '[:upper:]' '[:lower:]' | tr '-' '_' | tr -c 'a-z0-9_' '_' | sed 's/__*/_/g; s/^_//; s/_$//')"
    printf 'sb_%s\n' "$s"
}

workvm_opbed_load_testing_db_cache() {
    local meta_repo
    meta_repo="$(workvm_sandbox_meta_repo)"
    if declare -F workvm_opbed_testing_db_cache_ensure_for_sandbox >/dev/null; then
        return 0
    fi
    # shellcheck source=/dev/null
    source "${meta_repo}/opbed/sandbox/testing-db-cache.sh"
}

# Jobs de Coverage e Mutation passam TMPDIR=/tmp/pest-hc. Sem o diretório,
# UploadedFile::fake falha ao gravar o temporário e o Coverage sai error.
workvm_sandbox_opbed_ensure_pest_tmpdir() {
    local id="$1"
    workvm_sandbox_container_compose "$id" exec -T backend mkdir -p /tmp/pest-hc
}

workvm_sandbox_opbed_psql() {
    local id="$1"
    shift
    workvm_sandbox_container_compose "$id" exec -T postgresql psql -U root "$@"
}

workvm_sandbox_opbed_ensure_database() {
    local id="$1"
    local name="$2"
    local sql
    sql="SELECT 1 FROM pg_database WHERE datname='${name}'"
    if workvm_sandbox_opbed_psql "$id" -d postgres -tAc "$sql" 2>/dev/null | grep -q 1; then
        return 0
    fi
    workvm_sandbox_opbed_psql "$id" -d postgres -c "CREATE DATABASE \"${name}\";"
}

# O compose sobe POSTGRES_DB=opbed_sandbox. O .env do worktree aponta para
# db_sb_<id> / db_sb_<id>_test. Laravel ParallelTesting cria *_test_<token>.
workvm_sandbox_opbed_provision_databases() {
    local id="$1"
    local db_slug api_db testing_db i
    db_slug="$(workvm_sandbox_opbed_db_slug "$id")"
    api_db="db_${db_slug}"
    testing_db="db_${db_slug}_test"

    workvm_sandbox_opbed_ensure_database "$id" "$api_db" || return 1
    workvm_sandbox_opbed_ensure_database "$id" "$testing_db" || return 1
    for i in $(seq 1 32); do
        workvm_sandbox_opbed_ensure_database "$id" "${testing_db}_${i}" || return 1
    done
}

workvm_sandbox_project_before_job() {
    local id="$1"
    workvm_sandbox_opbed_ensure_pest_tmpdir "$id"
}

workvm_sandbox_project_after_up() {
    local id="$1"
    local wt="$2"
    local testing_db api_db db_slug

    if declare -F workvm_sandbox_meta_set >/dev/null; then
        workvm_sandbox_meta_set "$id" default_service backend
    fi
    workvm_sandbox_opbed_ensure_pest_tmpdir "$id" || true
    workvm_sandbox_opbed_provision_databases "$id" || return 1

    workvm_opbed_load_testing_db_cache || return 0
    db_slug="$(workvm_sandbox_opbed_db_slug "$id")"
    testing_db="db_${db_slug}_test"
    api_db="db_${db_slug}"
    workvm_opbed_testing_db_cache_ensure_for_sandbox "$id" "$wt" "$testing_db" "$api_db" || true
}

workvm_sandbox_opbed_write_env() {
    local src_env="$1"
    local dest_env="$2"
    local api_db="${3:-opbed}"
    local testing_db="${4:-opbed_test}"

    if [ -f "$src_env" ]; then
        cp -f "$src_env" "$dest_env"
    elif [ -f "$(dirname "$src_env")/.env.example" ]; then
        cp -f "$(dirname "$src_env")/.env.example" "$dest_env"
    else
        printf 'APP_KEY=base64:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=\n' >"$dest_env"
    fi
    if [ -f "$dest_env" ]; then
        sed -i -E '/^[A-Z][A-Z0-9_]*=[[:space:]]*$/d' "$dest_env"
    fi
    local key val
    for key in \
        APP_ENV=testing \
        APP_DEBUG=false \
        DB_CONNECTION=pgsql \
        DB_HOST=postgresql \
        DB_PORT=5432 \
        "DB_DATABASE=${api_db}" \
        DB_USERNAME=root \
        DB_PASSWORD=password \
        REDIS_HOST=127.0.0.1 \
        REDIS_PORT=6379 \
        REDIS_PASSWORD=null \
        CACHE_STORE=array \
        QUEUE_CONNECTION=sync \
        SESSION_DRIVER=array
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
            DB_HOST=postgresql \
            "DB_DATABASE=${testing_db}" \
            REDIS_HOST=127.0.0.1 \
            CACHE_STORE=array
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
    local db_slug api_db testing_db
    git_root="$(workvm_sandbox_git_root)"
    project_root="${git_root}/opbed"
    db_slug="$(workvm_sandbox_opbed_db_slug "$id")"
    api_db="db_${db_slug}"
    testing_db="db_${db_slug}_test"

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
        if ! grep -qxF '/opbed/.sandboxes/' "$exclude" 2>/dev/null; then
            printf '/opbed/.sandboxes/\n' >>"$exclude"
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
            if [ "$repo" = "opbed-backend" ]; then
                workvm_sandbox_opbed_write_env "${src}/.env" "${dest}/.env" \
                    "$api_db" "$testing_db"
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
    local git_root project_root repo src dest
    git_root="$(workvm_sandbox_git_root)"
    project_root="${git_root}/opbed"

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
    local db_slug api_db testing_db
    local git_root vendor_src backend_image host_uid host_gid api_git

    meta_repo="$(workvm_sandbox_meta_repo)"
    tmpl="${meta_repo}/opbed/sandbox/compose.slim.yml"
    db_slug="$(workvm_sandbox_opbed_db_slug "$id")"
    api_db="db_${db_slug}"
    testing_db="db_${db_slug}_test"
    git_root="$(workvm_sandbox_git_root)"
    vendor_src="${git_root}/opbed/opbed-backend/vendor"
    api_git="${git_root}/opbed/opbed-backend/.git"
    backend_image="${HC_BACKEND_IMAGE:-opbed-backend:host-card}"
    host_uid="$(id -u)"
    host_gid="$(id -g)"

    mkdir -p "$compose_dir/artifacts" "$wt/e2e"
    if [ ! -d "$vendor_src" ]; then
        workvm_sandbox_log "vendor ausente em ${vendor_src}; rode composer no clone antes"
        return 1
    fi
    cp -f "$tmpl" "$compose_dir/compose.yaml"
    cp -f "${meta_repo}/opbed/sandbox/compose.gui.yml" "$compose_dir/compose.gui.yml"

    local api_port=$((port_base + 0))
    local pname
    pname="$(workvm_sandbox_container_project_name "$id")"
    {
        printf 'COMPOSE_PROJECT_NAME=%s\n' "$pname"
        printf 'SB_WORKTREE=%s\n' "$wt"
        printf 'SB_API_VENDOR=%s\n' "$vendor_src"
        printf 'SB_API_GIT=%s\n' "$api_git"
        printf 'SB_BACKEND_IMAGE=%s\n' "$backend_image"
        printf 'HOST_UID=%s\n' "$host_uid"
        printf 'HOST_GID=%s\n' "$host_gid"
        printf 'SB_MEM=%s\n' "$mem"
        printf 'SB_CPUS=%s\n' "$cpus"
        printf 'SB_PORT_API=%s\n' "$api_port"
        printf 'SB_DB_DATABASE=%s\n' "$api_db"
        printf 'SB_TESTING_DATABASE=%s\n' "$testing_db"
        if [ "$gui" = "1" ] || [ "$gui" = "true" ]; then
            printf 'COMPOSE_FILE=compose.yaml:compose.gui.yml\n'
        else
            printf 'COMPOSE_FILE=compose.yaml\n'
        fi
    } >"$compose_dir/.env"

    if declare -F workvm_sandbox_meta_set >/dev/null; then
        workvm_sandbox_meta_set "$id" default_service backend
        workvm_sandbox_meta_set "$id" db_slug "$db_slug"
        workvm_sandbox_meta_set "$id" db_database "$api_db"
        workvm_sandbox_meta_set "$id" testing_database "$testing_db"
    fi
}
