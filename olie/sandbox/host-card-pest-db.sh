# Warm-up dos DBs de Pest no host-card Olie (shared olie-hc-mysql).
# Problema: workvm-host-card-pest com --recreate-databases + rm dos
# migration-checksum_*.txt forçava migrate:fresh × N workers a cada gate
# (~20 min no jarvis). FastRefresh só fica rápido quando o schema já existe
# e o checksum em storage/app bate. Este helper carimba checksums (e importa
# dump do testing-db-cache se o DB estiver vazio / checksum drift) sem dropar
# a cada run. Drift (rebase com migrations novas + seed ainda ok) → rebuild;
# carimbar FastRefresh novo em schema velho fazia Pest pular migrate:fresh
# (ex.: push_subscriptions / notification_preferences.push ausentes).
# Também: stamp==FastRefresh com seed ok NÃO basta — dump bom no cache
# podia nunca ser reimportado enquanto workers/base ficavam com N-3
# migrations (ex.: medias.sender_ref → QueryException em massa no Pest).
# Sourced por bin/workvm-host-card-pest.

workvm_olie_host_card_pest_db_slug() {
    local db="$1"
    printf '%s' "$db" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//'
}

workvm_olie_host_card_pest_db_table_count() {
    local db="$1"
    docker exec olie-hc-mysql mysql -uroot -psandbox -N -e \
        "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='${db}'" 2>/dev/null || echo 0
}

# Schema sozinho não basta: migrate abortado / dump incompleto deixa tables
# sem TestingDatabaseSeeder útil. Exige tester + frame DEVELOPMENT_FRAME
# (senão getTestFrame() → null e milhares de ErrorException).
workvm_olie_host_card_pest_db_seed_ok() {
    local db="$1"
    local frame="${2:-devframe}"
    local n
    n="$(docker exec olie-hc-mysql mysql -uroot -psandbox -N -e \
        "SELECT COUNT(*) FROM \`${db}\`.users u
         JOIN \`${db}\`.frames f ON f.subdomain='${frame}'
         WHERE u.email='tester@olie.ai'" 2>/dev/null || echo 0)"
    [ "${n:-0}" -ge 1 ] 2>/dev/null
}

# Schema alinhado ao worktree: cada *.php do disco aparece em `migrations`.
# Problema: stamp FastRefresh + seed ok mas base/workers sem migrations
# novas (dump bom no cache nunca reimportado) → Unknown column no Pest
# (ex. medias.sender_ref). DB pode ter rows a mais (migration removida do
# repo ainda no dump) — isso NÃO é stale; falta no disco → sim.
workvm_olie_host_card_pest_db_migrations_ok() {
    local db="$1"
    local api_main="$2"
    local disk_list db_list missing
    disk_list="$(mktemp "${TMPDIR:-/tmp}/olie-pest-disk-migs.XXXXXX")"
    db_list="$(mktemp "${TMPDIR:-/tmp}/olie-pest-db-migs.XXXXXX")"
    find "${api_main}/database/migrations" -maxdepth 1 -type f -name '*.php' -printf '%f\n' 2>/dev/null \
        | sed 's/\.php$//' | sort -u >"$disk_list"
    if [ ! -s "$disk_list" ]; then
        rm -f "$disk_list" "$db_list"
        return 1
    fi
    docker exec olie-hc-mysql mysql -uroot -psandbox -N -e \
        "SELECT migration FROM \`${db}\`.migrations" 2>/dev/null | tr -d '\r' | sort -u >"$db_list" || true
    missing="$(comm -23 "$disk_list" "$db_list" | head -n 3 | tr '\n' ' ')"
    rm -f "$disk_list" "$db_list"
    if [ -n "${missing:-}" ]; then
        workvm_host_card_log "pest-db: ${db} missing migrations (ex.: ${missing})"
        return 1
    fi
    return 0
}

workvm_olie_host_card_pest_db_reset_empty() {
    local db="$1"
    docker exec olie-hc-mysql mysql -uroot -psandbox -e \
        "DROP DATABASE IF EXISTS \`${db}\`; CREATE DATABASE \`${db}\`; GRANT ALL PRIVILEGES ON \`${db}\`.* TO 'sandbox'@'%';" \
        2>/dev/null || return 1
}

# Clona schema+seed de um DB já saudável (mais confiável que o dump gzip do
# testing-db-cache, que pode estar incompleto / desatualizado no jarvis).
workvm_olie_host_card_pest_db_clone_from() {
    local src="$1"
    local dst="$2"
    workvm_olie_host_card_pest_db_reset_empty "$dst" || return 1
    docker exec olie-hc-mysql mysqldump -uroot -psandbox \
        --single-transaction --routines --triggers --no-tablespaces \
        "$src" | docker exec -i olie-hc-mysql mysql -uroot -psandbox "$dst" || return 1
}

# Checksum que o FastRefresh calcula AGORA neste worktree (mtimes no container).
workvm_olie_host_card_pest_fastrefresh_checksum() {
    local compose_dir="$1"
    local pname="$2"
    local api_main="$3"
    local script out
    script="${api_main}/storage/app/_workvm_migration_checksum.php"
    mkdir -p "${api_main}/storage/app"
    cat >"$script" <<'PHP'
<?php
require __DIR__ . '/../../vendor/autoload.php';
$app = require __DIR__ . '/../../bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
$finder = Symfony\Component\Finder\Finder::create()
    ->in(database_path('migrations'))
    ->name('*.php')
    ->ignoreDotFiles(true)
    ->ignoreVCS(true)
    ->files();
$migrations = array_map(static function ($fileInfo) {
    return [$fileInfo->getMTime(), $fileInfo->getPath()];
}, iterator_to_array($finder));
$migrations = array_values($migrations);
$checkBranch = new Symfony\Component\Process\Process(['git', 'branch', '--show-current']);
$checkBranch->run();
$migrations['gitBranch'] = trim($checkBranch->getOutput());
echo hash('sha256', json_encode($migrations, JSON_THROW_ON_ERROR));
PHP
    out="$(
        cd "$compose_dir" || exit 1
        set -a
        # shellcheck disable=SC1091
        [ -f .env ] && source .env
        set +a
        export COMPOSE_PROJECT_NAME="$pname"
        docker compose --profile slim exec -T app \
            php storage/app/_workvm_migration_checksum.php 2>/dev/null | tr -d '\r' | tail -n1
    )" || out=""
    rm -f "$script"
    case "$out" in
        [a-f0-9][a-f0-9][a-f0-9][a-f0-9]*) printf '%s\n' "$out" ;;
        *) return 1 ;;
    esac
}

workvm_olie_host_card_pest_stamp() {
    local api_main="$1"
    local db="$2"
    local checksum="$3"
    local slug file
    slug="$(workvm_olie_host_card_pest_db_slug "$db")"
    mkdir -p "${api_main}/storage/app"
    file="${api_main}/storage/app/migration-checksum_${slug}.txt"
    printf '%s' "$checksum" >"$file"
}

# Drop worker DBs além de --processes (restos de nproc maior / runs abortados).
workvm_olie_host_card_pest_prune_orphan_workers() {
    local testing_db="$1"
    local procs="$2"
    local dbs i name
    dbs="$(docker exec olie-hc-mysql mysql -uroot -psandbox -N -e \
        "SELECT SCHEMA_NAME FROM information_schema.SCHEMATA WHERE SCHEMA_NAME LIKE '${testing_db}_test_%'" 2>/dev/null || true)"
    [ -n "$dbs" ] || return 0
    while IFS= read -r name; do
        [ -n "$name" ] || continue
        i="${name##*_test_}"
        case "$i" in
            ''|*[!0-9]*) continue ;;
        esac
        if [ "$i" -gt "$procs" ]; then
            workvm_host_card_log "pest-db: drop orphan ${name}"
            docker exec olie-hc-mysql mysql -uroot -psandbox -e \
                "DROP DATABASE IF EXISTS \`${name}\`;" 2>/dev/null || true
        fi
    done <<<"$dbs"
}

# Stamp atual em storage/app (vazio se ainda não warmou).
workvm_olie_host_card_pest_read_stamp() {
    local api_main="$1"
    local db="$2"
    local slug file
    slug="$(workvm_olie_host_card_pest_db_slug "$db")"
    file="${api_main}/storage/app/migration-checksum_${slug}.txt"
    if [ -f "$file" ]; then
        tr -d '\r\n' <"$file"
    fi
}

# Garante testing_<slug> + testing_<slug>_test_1..procs com schema+seed e checksum.
# Preferência: reusar testing_<slug> só se seed ok **e** stamp == FastRefresh atual
# (senão rebase/migrate nova carimba checksum novo em schema velho → Pest pula
# migrate:fresh e quebra com table/column missing, ex. push_subscriptions).
# Fallback: testing-db-cache dump (build se miss). Sem fonte → não carimba.
workvm_olie_host_card_pest_warm() {
    local compose_dir="$1"
    local pname="$2"
    local testing_db="$3"
    local procs="$4"
    local api_main="$5"
    local fr_sum dump_gz cache_key db old_stamp
    local cache_sh base_ok=0 need_rebuild=0

    docker inspect olie-hc-mysql --format '{{.State.Running}}' 2>/dev/null | grep -q true || return 0
    [ -d "${api_main}/database/migrations" ] || return 0

    workvm_olie_host_card_pest_prune_orphan_workers "$testing_db" "$procs"

    cache_sh="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/testing-db-cache.sh"
    # shellcheck source=olie/sandbox/testing-db-cache.sh
    source "$cache_sh"

    # testing-db-cache_build/ensure_dump esperam helpers de sandbox. No host-card
    # não há sandbox_id — stub com o compose do card (mesmo app PHP).
    if ! declare -F workvm_sandbox_log >/dev/null 2>&1; then
        workvm_sandbox_log() { workvm_host_card_log "$@"; }
    fi
    if ! declare -F workvm_sandbox_container_compose >/dev/null 2>&1; then
        # shellcheck disable=SC2317
        workvm_sandbox_container_compose() {
            local _sid="$1"
            shift
            (
                cd "$compose_dir" || exit 1
                docker compose -p "$pname" "$@"
            )
        }
    fi

    fr_sum="$(workvm_olie_host_card_pest_fastrefresh_checksum "$compose_dir" "$pname" "$api_main")" || {
        workvm_host_card_log "pest-db: FastRefresh checksum falhou; Pest pode migrar a frio"
        return 0
    }

    old_stamp="$(workvm_olie_host_card_pest_read_stamp "$api_main" "$testing_db" || true)"
    if ! workvm_olie_host_card_pest_db_seed_ok "$testing_db"; then
        need_rebuild=1
    elif [ -z "${old_stamp:-}" ] || [ "$old_stamp" != "$fr_sum" ]; then
        # Seed ok mas migrations mudaram (rebase) — schema stale sob checksum novo.
        workvm_host_card_log "pest-db: checksum drift em ${testing_db} (stamp≠FastRefresh); rebuild"
        need_rebuild=1
    elif ! workvm_olie_host_card_pest_db_migrations_ok "$testing_db" "$api_main"; then
        # Stamp bateu mas faltam migrations do disco (schema stale).
        workvm_host_card_log "pest-db: schema drift em ${testing_db} (disk migrations missing in DB); rebuild"
        need_rebuild=1
    fi

    dump_gz=""
    cache_key=""
    if workvm_olie_testing_db_cache_enabled; then
        cache_key="$(workvm_olie_testing_db_cache_key "$api_main" 2>/dev/null || true)"
        if [ -n "${cache_key:-}" ]; then
            dump_gz="$(workvm_olie_testing_db_cache_dir)/${cache_key}.sql.gz"
            if [ ! -f "$dump_gz" ] && [ "$need_rebuild" -eq 1 ]; then
                # sandbox_id só para logs; compose vem do stub acima
                workvm_olie_testing_db_cache_ensure_dump "hc-${pname}" "$cache_key" "$dump_gz" || true
            fi
            [ -f "$dump_gz" ] || dump_gz=""
        fi
    fi

    if [ "$need_rebuild" -eq 1 ]; then
        if [ -n "$dump_gz" ]; then
            workvm_host_card_log "pest-db: reset+import cache → ${testing_db}"
            workvm_olie_host_card_pest_db_reset_empty "$testing_db" || true
            gunzip -c "$dump_gz" | docker exec -i olie-hc-mysql mysql -uroot -psandbox "$testing_db" || true
            if workvm_olie_host_card_pest_db_seed_ok "$testing_db" \
                && workvm_olie_host_card_pest_db_migrations_ok "$testing_db" "$api_main"; then
                base_ok=1
            elif workvm_olie_host_card_pest_db_seed_ok "$testing_db"; then
                # Dump da chave atual está incompleto — força rebuild do cache.
                workvm_host_card_log "pest-db: dump ${cache_key:0:12}… incompleto após import; rebuild cache"
                rm -f "$dump_gz" "${dump_gz}.key"
                if workvm_olie_testing_db_cache_ensure_dump "hc-${pname}" "$cache_key" "$dump_gz"; then
                    workvm_olie_host_card_pest_db_reset_empty "$testing_db" || true
                    gunzip -c "$dump_gz" | docker exec -i olie-hc-mysql mysql -uroot -psandbox "$testing_db" || true
                    if workvm_olie_host_card_pest_db_seed_ok "$testing_db" \
                        && workvm_olie_host_card_pest_db_migrations_ok "$testing_db" "$api_main"; then
                        base_ok=1
                    fi
                fi
            fi
        fi
    else
        base_ok=1
    fi

    if [ "$base_ok" -ne 1 ]; then
        workvm_host_card_log "pest-db: base ${testing_db} sem seed/schema atual; skip stamp (Pest migra a frio)"
        # Apaga stamp velho para não mascarar frio com checksum mentiroso.
        rm -f "${api_main}/storage/app/migration-checksum_$(workvm_olie_host_card_pest_db_slug "$testing_db").txt"
        return 0
    fi

    workvm_olie_host_card_pest_stamp "$api_main" "$testing_db" "$fr_sum"

    local need_clone=()
    for db in $(seq -f "${testing_db}_test_%g" 1 "$procs"); do
        old_stamp="$(workvm_olie_host_card_pest_read_stamp "$api_main" "$db" || true)"
        # Base acabou de rebuildar → reclona todos os workers (stamp worker
        # podia já ser == FR com schema velho e pular o clone para sempre).
        if [ "$need_rebuild" -eq 1 ]; then
            need_clone+=("$db")
        elif workvm_olie_host_card_pest_db_seed_ok "$db" \
            && workvm_olie_host_card_pest_db_migrations_ok "$db" "$api_main" \
            && [ -n "${old_stamp:-}" ] && [ "$old_stamp" = "$fr_sum" ]; then
            workvm_olie_host_card_pest_stamp "$api_main" "$db" "$fr_sum"
        else
            need_clone+=("$db")
        fi
    done

    if [ ${#need_clone[@]} -gt 0 ]; then
        local dump_sql
        dump_sql="$(mktemp "${TMPDIR:-/tmp}/olie-pest-db.XXXXXX.sql")"
        workvm_host_card_log "pest-db: dump ${testing_db} → ${#need_clone[@]} workers"
        if ! docker exec olie-hc-mysql mysqldump -uroot -psandbox \
            --single-transaction --routines --triggers --no-tablespaces \
            "$testing_db" >"$dump_sql"; then
            rm -f "$dump_sql"
            workvm_host_card_log "pest-db: dump falhou; skip clone"
            return 0
        fi
        local db pids=()
        for db in "${need_clone[@]}"; do
            (
                workvm_olie_host_card_pest_db_reset_empty "$db" || exit 1
                docker exec -i olie-hc-mysql mysql -uroot -psandbox "$db" <"$dump_sql" || exit 1
                workvm_olie_host_card_pest_stamp "$api_main" "$db" "$fr_sum"
            ) &
            pids+=("$!")
            # Evita saturar o MySQL shared (22 dumps simultâneos).
            if [ ${#pids[@]} -ge 4 ]; then
                wait "${pids[0]}" || true
                pids=("${pids[@]:1}")
            fi
        done
        for pid in "${pids[@]+"${pids[@]}"}"; do
            wait "$pid" || workvm_host_card_log "pest-db: clone worker falhou (pid $pid)"
        done
        rm -f "$dump_sql"
    fi
    workvm_host_card_log "pest-db: warmed ${testing_db} + ${procs} workers (no recreate)"
}
