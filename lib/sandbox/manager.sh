# Ciclo de vida do Sandbox (create/list/status/destroy).
# Problema: create e destroy precisavam ser idempotentes e respeitar teto
# de RAM no host (poucos sandboxes slim em paralelo).

# shellcheck source=common.sh
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/common.sh"
# shellcheck source=backend-container.sh
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/backend-container.sh"

workvm_sandbox_default_max() {
    local project="$1"
    case "$project" in
        # 0 = sem teto (contagem global; max>0 + sandboxes Olie órfãs bloqueava TV/Locav/Opbed).
        olie|televisao|locav|opbed) printf '0\n' ;;
        boilerplate-laravel|use-url-query|fabriciogferreira) printf '2\n' ;;
        *) printf '%s\n' "${WORKVM_SANDBOX_MAX:-3}" ;;
    esac
}

workvm_sandbox_create() {
    local id="" project="televisao" profile="tests" from_commit="" backend="container"
    local mem_limit="" cpus=""

    while [ $# -gt 0 ]; do
        case "$1" in
            --name) id="$2"; shift 2 ;;
            --project) project="$2"; shift 2 ;;
            --profile) profile="$2"; shift 2 ;;
            --from-commit) from_commit="$2"; shift 2 ;;
            --backend) backend="$2"; shift 2 ;;
            --mem) mem_limit="$2"; shift 2 ;;
            --cpus) cpus="$2"; shift 2 ;;
            *)
                workvm_sandbox_log "flag desconhecida: $1"
                return 2
                ;;
        esac
    done

    if [ -z "$id" ]; then
                workvm_sandbox_log "uso: create --name <id> [--project olie|televisao|locav|opbed|boilerplate-laravel|use-url-query|fabriciogferreira] [--profile tests|mutation|e2e] [--from-commit SHA] [--backend container]"
        return 2
    fi
    if ! workvm_sandbox_id_ok "$id"; then
        workvm_sandbox_log "id inválido: $id"
        return 2
    fi
    if workvm_sandbox_meta_exists "$id"; then
        workvm_sandbox_log "sandbox já existe: $id"
        return 1
    fi

    case "$profile" in
        tests|mutation|e2e|slim) ;;
        *)
            workvm_sandbox_log "profile inválido: $profile (tests|mutation|e2e)"
            return 2
            ;;
    esac
    case "$backend" in
        container) ;;
        *)
            workvm_sandbox_log "backend inválido: $backend (só container)"
            return 2
            ;;
    esac

    workvm_sandbox_ensure_root
    workvm_sandbox_load_project "$project" || return 1

    local max
    max="${WORKVM_SANDBOX_MAX:-$(workvm_sandbox_default_max "$project")}"
    if declare -F workvm_sandbox_project_max >/dev/null; then
        max="$(workvm_sandbox_project_max)"
    fi
    local count
    count="$(workvm_sandbox_count)"
    # max=0 → sem teto (Olie default). Só bloqueia com max > 0.
    if [ "$max" -gt 0 ] && [ "$count" -ge "$max" ]; then
        workvm_sandbox_log "teto de sandboxes atingido ($count/$max). destroy um antes ou WORKVM_SANDBOX_MAX=…"
        return 1
    fi

    # Default uncapped, exceto mut-* (15g RAM). Coverage reusa profile
    # mutation e continua uncapped. Caps via --mem/--cpus, WORKVM_SANDBOX_MEM,
    # WORKVM_MUTATION_MEM, ou WORKVM_SANDBOX_USE_PROJECT_LIMITS=1.
    if [ -z "$mem_limit" ]; then
        if [ -n "${WORKVM_SANDBOX_MEM:-}" ]; then
            mem_limit="$WORKVM_SANDBOX_MEM"
        elif [[ "$id" == mut-* ]]; then
            mem_limit="${WORKVM_MUTATION_MEM:-15g}"
        elif [ "${WORKVM_SANDBOX_USE_PROJECT_LIMITS:-0}" = "1" ] \
            && declare -F workvm_sandbox_project_mem_limit >/dev/null; then
            mem_limit="$(workvm_sandbox_project_mem_limit "$profile")"
        else
            mem_limit=0
        fi
    fi
    if [ -z "$cpus" ]; then
        if [ -n "${WORKVM_SANDBOX_CPUS:-}" ]; then
            cpus="$WORKVM_SANDBOX_CPUS"
        elif [ "${WORKVM_SANDBOX_USE_PROJECT_LIMITS:-0}" = "1" ] \
            && declare -F workvm_sandbox_project_cpus >/dev/null; then
            cpus="$(workvm_sandbox_project_cpus "$profile")"
        else
            cpus=0
        fi
    fi
    case "$mem_limit" in
        ''|0|0g|0m|0M) mem_limit=0 ;;
    esac
    case "$cpus" in
        ''|0|0.0) cpus=0 ;;
    esac

    local created
    created="$(workvm_sandbox_now_iso)"
    workvm_sandbox_meta_write "$id" "$(WORKVM_SB_ID="$id" WORKVM_SB_PROJECT="$project" \
        WORKVM_SB_PROFILE="$profile" WORKVM_SB_BACKEND="$backend" \
        WORKVM_SB_COMMIT="$from_commit" WORKVM_SB_CREATED="$created" \
        WORKVM_SB_MEM="$mem_limit" WORKVM_SB_CPUS="$cpus" python3 - <<'PY'
import json, os
print(json.dumps({
    "id": os.environ["WORKVM_SB_ID"],
    "project": os.environ["WORKVM_SB_PROJECT"],
    "profile": os.environ["WORKVM_SB_PROFILE"],
    "backend": os.environ["WORKVM_SB_BACKEND"],
    "from_commit": os.environ.get("WORKVM_SB_COMMIT") or None,
    "state": "creating",
    "created_at": os.environ["WORKVM_SB_CREATED"],
    "updated_at": os.environ["WORKVM_SB_CREATED"],
    "mem_limit": os.environ["WORKVM_SB_MEM"],
    "cpus": os.environ["WORKVM_SB_CPUS"],
    "gui_attached": False,
}, indent=2))
PY
)"

    local rc=0
    workvm_sandbox_container_create "$id" "$project" "$profile" "$from_commit" "$mem_limit" "$cpus" || rc=$?

    if [ "$rc" -ne 0 ]; then
        workvm_sandbox_meta_set "$id" state "failed"
        workvm_sandbox_meta_set "$id" updated_at "$(workvm_sandbox_now_iso)"
        workvm_sandbox_log "create falhou; rode: workvm-sandbox destroy $id"
        return "$rc"
    fi

    workvm_sandbox_meta_set "$id" state "ready"
    workvm_sandbox_meta_set "$id" updated_at "$(workvm_sandbox_now_iso)"
    workvm_sandbox_log "sandbox ready: $id (backend=$backend profile=$profile)"
    printf '%s\n' "$id"
}

workvm_sandbox_destroy() {
    local id="${1:-}"
    if [ -z "$id" ]; then
        workvm_sandbox_log "uso: destroy <id>"
        return 2
    fi

    if ! workvm_sandbox_meta_exists "$id"; then
        workvm_sandbox_log "sandbox já ausente: $id"
        return 0
    fi

    workvm_sandbox_meta_set "$id" state "destroying"
    workvm_sandbox_meta_set "$id" updated_at "$(workvm_sandbox_now_iso)"

    local backend
    backend="$(workvm_sandbox_meta_get "$id" backend 2>/dev/null || printf 'container')"

    workvm_sandbox_container_destroy "$id" || true

    local sb_dir
    sb_dir="$(workvm_sandbox_dir "$id")"
    if workvm_assert_safe_destructive_path "$sb_dir"; then
        rm -rf "$sb_dir"
    else
        workvm_sandbox_log "skip rm meta dir: path inseguro ($sb_dir)"
        return 1
    fi
    workvm_sandbox_log "sandbox destruído: $id"
}

workvm_sandbox_status() {
    local id="${1:-}"
    if [ -z "$id" ]; then
        workvm_sandbox_log "uso: status <id>"
        return 2
    fi
    if ! workvm_sandbox_meta_exists "$id"; then
        workvm_sandbox_log "sandbox ausente: $id"
        return 1
    fi
    cat "$(workvm_sandbox_meta_path "$id")"
}

workvm_sandbox_list() {
    local id state project profile backend
    printf '%-20s %-12s %-12s %-10s %-10s\n' ID STATE PROJECT PROFILE BACKEND
    while IFS= read -r id; do
        [ -n "$id" ] || continue
        state="$(workvm_sandbox_meta_get "$id" state 2>/dev/null || echo '?')"
        project="$(workvm_sandbox_meta_get "$id" project 2>/dev/null || echo '?')"
        profile="$(workvm_sandbox_meta_get "$id" profile 2>/dev/null || echo '?')"
        backend="$(workvm_sandbox_meta_get "$id" backend 2>/dev/null || echo '?')"
        printf '%-20s %-12s %-12s %-10s %-10s\n' "$id" "$state" "$project" "$profile" "$backend"
    done < <(workvm_sandbox_list_ids)
}

# Resolve sandbox worktree path for a repo (default api-main). Prints absolute path.
# Problema: agentes inventavam `workvm-sandbox path` / fallbacks e rsync iam para dest vazio → `/`.
workvm_sandbox_path() {
    local id="${1:-}"
    local repo="api-main"
    shift || true
    while [ $# -gt 0 ]; do
        case "$1" in
            --repo) repo="$2"; shift 2 ;;
            *)
                workvm_sandbox_log "uso: path <id> [--repo api-main|olie-fronts|…]"
                return 2
                ;;
        esac
    done
    if [ -z "$id" ]; then
        workvm_sandbox_log "uso: path <id> [--repo api-main]"
        return 2
    fi
    if ! workvm_sandbox_meta_exists "$id"; then
        workvm_sandbox_log "sandbox ausente: $id"
        return 1
    fi
    local wt dest
    wt="$(workvm_sandbox_meta_get "$id" worktrees 2>/dev/null || true)"
    if [ -z "$wt" ]; then
        workvm_sandbox_log "meta worktrees vazio para $id"
        return 1
    fi
    dest="${wt}/${repo}"
    if [ ! -d "$dest" ]; then
        workvm_sandbox_log "repo ausente no sandbox: $dest"
        return 1
    fi
    printf '%s\n' "$dest"
}

# Refuse catastrophic rsync destinations (empty, /, $HOME, fora de .sandboxes/).
workvm_sandbox_assert_safe_sync_dest() {
    local dest="${1:-}"
    local wt="${2:-}"
    local dest_real wt_real
    workvm_assert_safe_destructive_path "$dest" || return 1
    if [ -z "$wt" ] || [ ! -d "$wt" ]; then
        workvm_sandbox_log "recusado: worktrees do sandbox inválido: ${wt:-∅}"
        return 1
    fi
    workvm_assert_safe_destructive_path "$wt" || return 1
    dest_real="$(realpath -m "$dest")"
    wt_real="$(realpath -m "$wt")"
    case "$dest_real" in
        "$wt_real"|"$wt_real"/*) ;;
        *)
            workvm_sandbox_log "recusado: dest fora do worktrees do sandbox ($dest_real ⊄ $wt_real)"
            return 1
            ;;
    esac
    case "$dest_real" in
        */.sandboxes/*) ;;
        *)
            workvm_sandbox_log "recusado: dest não está sob .sandboxes/: $dest_real"
            return 1
            ;;
    esac
}

# Sync dirty card tree → sandbox repo worktree (safe rsync --delete).
# Uso: sync <id> --from /path/to/card/api-main [--repo api-main]
workvm_sandbox_sync() {
    local id="" from="" repo="api-main"
    while [ $# -gt 0 ]; do
        case "$1" in
            --from) from="$2"; shift 2 ;;
            --repo) repo="$2"; shift 2 ;;
            -*)
                workvm_sandbox_log "flag desconhecida: $1"
                return 2
                ;;
            *)
                if [ -z "$id" ]; then
                    id="$1"
                    shift
                else
                    workvm_sandbox_log "uso: sync <id> --from <src-dir> [--repo api-main]"
                    return 2
                fi
                ;;
        esac
    done
    if [ -z "$id" ] || [ -z "$from" ]; then
        workvm_sandbox_log "uso: sync <id> --from <src-dir> [--repo api-main]"
        return 2
    fi
    if ! workvm_sandbox_meta_exists "$id"; then
        workvm_sandbox_log "sandbox ausente: $id"
        return 1
    fi
    if [ ! -d "$from" ]; then
        workvm_sandbox_log "origem ausente: $from"
        return 1
    fi
    # api-main / televisao-api markers
    if [ ! -f "$from/artisan" ] && [ ! -f "$from/composer.json" ] && [ ! -f "$from/package.json" ]; then
        workvm_sandbox_log "origem não parece um tree de app (sem artisan/composer.json/package.json): $from"
        return 1
    fi
    local wt dest
    wt="$(workvm_sandbox_meta_get "$id" worktrees 2>/dev/null || true)"
    dest="${wt}/${repo}"
    workvm_sandbox_assert_safe_sync_dest "$dest" "$wt" || return 1
    mkdir -p "$dest"
    workvm_sandbox_log "sync $from/ → $dest/"
    local -a rsync_excludes=(
        --exclude .git
        --exclude vendor
        --exclude node_modules
        --exclude storage/logs
        --exclude storage/framework
        --exclude bootstrap/cache
        # Uploads de Pest no container (nobody/root). Com --delete o host
        # falhava Permission denied e o gate Tests saía error.
        --exclude storage/app/public
        --exclude storage/app/private
    )
    # Chaves Passport root:600 no clone não são legíveis pelo sync do host.
    if [ -e "${from}/storage/oauth-private.key" ] && [ ! -r "${from}/storage/oauth-private.key" ]; then
        rsync_excludes+=(--exclude storage/oauth-private.key --exclude storage/oauth-public.key)
    fi
    rsync -a --delete \
        "${rsync_excludes[@]}" \
        "${from}/" "${dest}/"
    # Hook pós-sync usa o container (checksum/import). App parado → sync falhava; religa antes.
    local backend
    backend="$(workvm_sandbox_meta_get "$id" backend 2>/dev/null || true)"
    if [ "${backend:-container}" = "container" ]; then
        workvm_sandbox_container_ensure_running "$id" || return 1
    fi

    # Projeto pode re-patchar phpunit/env após rsync (Olie: testing_sb_* + force).
    local project
    project="$(workvm_sandbox_meta_get "$id" project 2>/dev/null || true)"
    if [ -n "$project" ]; then
        workvm_sandbox_load_project "$project" || true
        if declare -F workvm_sandbox_project_after_sync >/dev/null; then
            # Olie: ensure testing-db-cache pós-rsync (restamp / rebuild). Falha → sync falha.
            workvm_sandbox_project_after_sync "$id" "$repo" "$dest" || return 1
        fi
    fi
    workvm_sandbox_log "sync ok: $id ($repo)"
}
