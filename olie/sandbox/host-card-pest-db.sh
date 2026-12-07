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
# Clone dos workers (TIMINGS DOP-1301 ~5 min): com base saudável, mysqldump
# *dentro* do container a partir da base; .sql.gz do cache só quando este warm
# acabou de rebuildar a base a partir desse dump. Imports paralelos (default 8,
# WORKVM_HOST_CARD_PEST_CLONE_JOBS). Prewarm no ensure amortiza o 1º Tests
# (pest-db-prewarm.lock). Sourced por bin/workvm-host-card-pest.
#
# Problema (DOP-1302): prewarm gravava só em api-main/storage/app/migration-checksum_*.txt;
# algo entre open e o 1º Tests apagava esses arquivos (storage/app é gitignore `*` /
# efêmero no worktree) → Tests reclonava ~21 workers (~3 min) sem drift na base.
# Decisão de reuse usa stamps duráveis em <card_dir>/pest-db-stamps/; storage/app
# continua dual-write só para o FastRefresh do Pest.
#
# Problema (DOP-1138): parallel_import carimbava stamp sem seed_ok; clone dos
# workers preferia cache gzip mesmo com base saudável → workers com schema+frame
# e 0 project_funnels, stamp==FR. PopulateProjectFunnelsTest e o reject de
# [edge,funnel] no AnswerPool sort falhavam (ids 1/1 colidem sem funnels seed).
# Agora: só carimba após seed_ok+migrations_ok; clone da base quando base_ok;
# retry da base se o lote falhar; sweep final apaga stamp mentiroso.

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
# (senão getTestFrame() → null e milhares de ErrorException) e ao menos 1
# project_funnel no frame (DOP-1302: dump com user/frame sem FrameDataSeeder
# funnels → PopulateProjectFunnelsTest e afins falham sob FastRefresh).
workvm_olie_host_card_pest_db_seed_ok() {
    local db="$1"
    local frame="${2:-devframe}"
    local n funnels
    n="$(docker exec olie-hc-mysql mysql -uroot -psandbox -N -e \
        "SELECT COUNT(*) FROM \`${db}\`.users u
         JOIN \`${db}\`.frames f ON f.subdomain='${frame}'
         WHERE u.email='tester@olie.ai'" 2>/dev/null || echo 0)"
    [ "${n:-0}" -ge 1 ] 2>/dev/null || return 1
    funnels="$(docker exec olie-hc-mysql mysql -uroot -psandbox -N -e \
        "SELECT COUNT(*) FROM \`${db}\`.project_funnels pf
         JOIN \`${db}\`.frames f ON f.id = pf.frame_id AND f.subdomain='${frame}'
         WHERE pf.deleted_at IS NULL" 2>/dev/null || echo 0)"
    [ "${funnels:-0}" -ge 1 ] 2>/dev/null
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

# Concorrência de import nos workers (MySQL shared; teto 16).
workvm_olie_host_card_pest_clone_jobs() {
    local n="${WORKVM_HOST_CARD_PEST_CLONE_JOBS:-8}"
    case "$n" in
        ''|*[!0-9]*) n=8 ;;
    esac
    if [ "$n" -lt 1 ]; then
        n=8
    fi
    if [ "$n" -gt 16 ]; then
        n=16
    fi
    printf '%s\n' "$n"
}

# Mesmo default de bin/workvm-host-card-pest (teto 22 no jarvis).
workvm_olie_host_card_pest_default_procs() {
    local n
    n="$(nproc 2>/dev/null || echo 8)"
    case "$n" in
        ''|*[!0-9]*) n=8 ;;
    esac
    if [ "$n" -gt 22 ]; then
        n=22
    fi
    n="${WORKVM_HOST_CARD_PEST_PROCESSES:-$n}"
    case "$n" in
        ''|*[!0-9]*) n=8 ;;
    esac
    printf '%s\n' "$n"
}

# Importa o mesmo SQL (host file ou path no container) em vários DBs.
# Só carimba stamp se seed_ok + migrations_ok (senão limpa stamp e exit 1).
# src_kind=host-sql|container-sql; source=path; depois: api_main fr_sum stamp_dir db…
# Retorna 0 se todos ok; 1 se algum worker falhou.
workvm_olie_host_card_pest_db_parallel_import() {
    local src_kind="$1"
    local source="$2"
    local api_main="$3"
    local fr_sum="$4"
    local stamp_dir="$5"
    shift 5
    local clone_jobs db pids=() failed=0
    clone_jobs="$(workvm_olie_host_card_pest_clone_jobs)"
    for db in "$@"; do
        (
            workvm_olie_host_card_pest_db_reset_empty "$db" || exit 1
            if [ "$src_kind" = "host-sql" ]; then
                docker exec -i olie-hc-mysql mysql -uroot -psandbox "$db" <"$source" || exit 1
            else
                docker exec olie-hc-mysql \
                    sh -c "mysql -uroot -psandbox \"$db\" < \"$source\"" || exit 1
            fi
            if ! workvm_olie_host_card_pest_db_seed_ok "$db"; then
                workvm_host_card_log "pest-db: ${db} import sem seed (tester/funnels); não carimba"
                workvm_olie_host_card_pest_clear_stamp "$api_main" "$db" "$stamp_dir"
                exit 1
            fi
            if ! workvm_olie_host_card_pest_db_migrations_ok "$db" "$api_main"; then
                workvm_host_card_log "pest-db: ${db} import sem migrations do disco; não carimba"
                workvm_olie_host_card_pest_clear_stamp "$api_main" "$db" "$stamp_dir"
                exit 1
            fi
            workvm_olie_host_card_pest_stamp "$api_main" "$db" "$fr_sum" "$stamp_dir"
        ) &
        pids+=("$!")
        if [ ${#pids[@]} -ge "$clone_jobs" ]; then
            if ! wait "${pids[0]}"; then
                failed=1
            fi
            pids=("${pids[@]:1}")
        fi
    done
    local pid
    for pid in "${pids[@]+"${pids[@]}"}"; do
        if ! wait "$pid"; then
            failed=1
            workvm_host_card_log "pest-db: clone worker falhou (pid $pid)"
        fi
    done
    return "$failed"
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

# Stamps duráveis do warm (fora do worktree api-main — storage/app é efêmero).
workvm_olie_host_card_pest_stamp_dir() {
    local card_dir="$1"
    printf '%s\n' "${card_dir}/pest-db-stamps"
}

workvm_olie_host_card_pest_stamp_file() {
    local stamp_dir="$1"
    local db="$2"
    local slug
    slug="$(workvm_olie_host_card_pest_db_slug "$db")"
    printf '%s\n' "${stamp_dir}/migration-checksum_${slug}.txt"
}

# Dual-write: storage/app (FastRefresh) + stamp_dir durável (decisão de reuse).
# stamp_dir vazio → só storage/app (compat).
workvm_olie_host_card_pest_stamp() {
    local api_main="$1"
    local db="$2"
    local checksum="$3"
    local stamp_dir="${4:-}"
    local slug file
    slug="$(workvm_olie_host_card_pest_db_slug "$db")"
    mkdir -p "${api_main}/storage/app"
    file="${api_main}/storage/app/migration-checksum_${slug}.txt"
    printf '%s' "$checksum" >"$file"
    if [ -n "$stamp_dir" ]; then
        mkdir -p "$stamp_dir"
        printf '%s' "$checksum" >"$(workvm_olie_host_card_pest_stamp_file "$stamp_dir" "$db")"
    fi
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

# Prefere stamp durável; fallback storage/app (legado / FastRefresh).
workvm_olie_host_card_pest_read_stamp() {
    local api_main="$1"
    local db="$2"
    local stamp_dir="${3:-}"
    local slug file
    slug="$(workvm_olie_host_card_pest_db_slug "$db")"
    if [ -n "$stamp_dir" ]; then
        file="$(workvm_olie_host_card_pest_stamp_file "$stamp_dir" "$db")"
        if [ -f "$file" ]; then
            tr -d '\r\n' <"$file"
            return 0
        fi
    fi
    file="${api_main}/storage/app/migration-checksum_${slug}.txt"
    if [ -f "$file" ]; then
        tr -d '\r\n' <"$file"
    fi
}

workvm_olie_host_card_pest_clear_stamp() {
    local api_main="$1"
    local db="$2"
    local stamp_dir="${3:-}"
    local slug
    slug="$(workvm_olie_host_card_pest_db_slug "$db")"
    rm -f "${api_main}/storage/app/migration-checksum_${slug}.txt"
    if [ -n "$stamp_dir" ]; then
        rm -f "$(workvm_olie_host_card_pest_stamp_file "$stamp_dir" "$db")"
    fi
}

# Garante testing_<slug> + testing_<slug>_test_1..procs com schema+seed e checksum.
# Preferência: reusar testing_<slug> só se seed ok **e** stamp == FastRefresh atual
# (senão rebase/migrate nova carimba checksum novo em schema velho → Pest pula
# migrate:fresh e quebra com table/column missing, ex. push_subscriptions).
# Fallback: testing-db-cache dump (build se miss). Sem fonte → não carimba.
# $6 opcional: stamp_dir durável (<card_dir>/pest-db-stamps).
workvm_olie_host_card_pest_warm() {
    local compose_dir="$1"
    local pname="$2"
    local testing_db="$3"
    local procs="$4"
    local api_main="$5"
    local stamp_dir="${6:-}"
    local fr_sum dump_gz cache_key db old_stamp reason
    local cache_sh base_ok=0 need_rebuild=0
    local reused=0 n_stamp_miss=0 n_stamp_mis=0 n_seed=0 n_mig=0 n_rebuild=0

    docker inspect olie-hc-mysql --format '{{.State.Running}}' 2>/dev/null | grep -q true || return 0
    [ -d "${api_main}/database/migrations" ] || return 0

    if [ -n "$stamp_dir" ]; then
        mkdir -p "$stamp_dir"
    fi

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

    old_stamp="$(workvm_olie_host_card_pest_read_stamp "$api_main" "$testing_db" "$stamp_dir" || true)"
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
        workvm_olie_host_card_pest_clear_stamp "$api_main" "$testing_db" "$stamp_dir"
        return 0
    fi

    workvm_olie_host_card_pest_stamp "$api_main" "$testing_db" "$fr_sum" "$stamp_dir"

    local need_clone=()
    for db in $(seq -f "${testing_db}_test_%g" 1 "$procs"); do
        old_stamp="$(workvm_olie_host_card_pest_read_stamp "$api_main" "$db" "$stamp_dir" || true)"
        # Base acabou de rebuildar → reclona todos os workers (stamp worker
        # podia já ser == FR com schema velho e pular o clone para sempre).
        if [ "$need_rebuild" -eq 1 ]; then
            need_clone+=("$db")
            n_rebuild=$((n_rebuild + 1))
        elif [ -z "${old_stamp:-}" ]; then
            need_clone+=("$db")
            n_stamp_miss=$((n_stamp_miss + 1))
        elif [ "$old_stamp" != "$fr_sum" ]; then
            need_clone+=("$db")
            n_stamp_mis=$((n_stamp_mis + 1))
        elif ! workvm_olie_host_card_pest_db_seed_ok "$db"; then
            need_clone+=("$db")
            n_seed=$((n_seed + 1))
        elif ! workvm_olie_host_card_pest_db_migrations_ok "$db" "$api_main"; then
            need_clone+=("$db")
            n_mig=$((n_mig + 1))
        else
            workvm_olie_host_card_pest_stamp "$api_main" "$db" "$fr_sum" "$stamp_dir"
            reused=$((reused + 1))
        fi
    done

    if [ ${#need_clone[@]} -gt 0 ]; then
        local src_kind="" host_sql="" container_sql=""
        local retry=() db
        reason="rebuild=${n_rebuild} stamp_missing=${n_stamp_miss} stamp_mismatch=${n_stamp_mis} seed=${n_seed} migrations=${n_mig}"
        # Cache gzip só quando este warm rebuildou a base a partir desse dump
        # (mesma geração). Com base já ok, clonar da base evita workers com
        # stamp mentiroso / seed incompleto (DOP-1138).
        if [ "$need_rebuild" -eq 1 ] && [ -n "${dump_gz:-}" ] && [ -f "$dump_gz" ]; then
            host_sql="$(mktemp "${TMPDIR:-/tmp}/olie-pest-db.XXXXXX.sql")"
            workvm_host_card_log "pest-db: gunzip cache → ${#need_clone[@]} workers (jobs=$(workvm_olie_host_card_pest_clone_jobs); reuse=${reused}; ${reason})"
            if gunzip -c "$dump_gz" >"$host_sql"; then
                src_kind=host-sql
            else
                rm -f "$host_sql"
                host_sql=""
                workvm_host_card_log "pest-db: gunzip cache falhou; fallback dump-in-container"
            fi
        fi
        if [ -z "$src_kind" ]; then
            # Dump no filesystem do MySQL — sem pipe host↔docker no mysqldump.
            container_sql="/tmp/olie-pest-db-clone-$$.sql"
            workvm_host_card_log "pest-db: dump-in-container ${testing_db} → ${#need_clone[@]} workers (jobs=$(workvm_olie_host_card_pest_clone_jobs); reuse=${reused}; ${reason})"
            if docker exec olie-hc-mysql sh -c \
                "mysqldump -uroot -psandbox --single-transaction --routines --triggers --no-tablespaces ${testing_db} > ${container_sql}"; then
                src_kind=container-sql
            else
                workvm_host_card_log "pest-db: dump falhou; skip clone"
                docker exec olie-hc-mysql rm -f "$container_sql" 2>/dev/null || true
                return 0
            fi
        fi
        if [ "$src_kind" = "host-sql" ]; then
            workvm_olie_host_card_pest_db_parallel_import \
                host-sql "$host_sql" "$api_main" "$fr_sum" "$stamp_dir" "${need_clone[@]}" || true
            rm -f "$host_sql"
            host_sql=""
        else
            workvm_olie_host_card_pest_db_parallel_import \
                container-sql "$container_sql" "$api_main" "$fr_sum" "$stamp_dir" "${need_clone[@]}" || true
            docker exec olie-hc-mysql rm -f "$container_sql" 2>/dev/null || true
            container_sql=""
        fi

        retry=()
        for db in "${need_clone[@]}"; do
            if ! workvm_olie_host_card_pest_db_seed_ok "$db" \
                || ! workvm_olie_host_card_pest_db_migrations_ok "$db" "$api_main"; then
                workvm_olie_host_card_pest_clear_stamp "$api_main" "$db" "$stamp_dir"
                retry+=("$db")
            fi
        done
        if [ ${#retry[@]} -gt 0 ] && [ "$src_kind" = "host-sql" ]; then
            # Cache deixou workers sem seed — uma tentativa a partir da base viva.
            container_sql="/tmp/olie-pest-db-retry-$$.sql"
            workvm_host_card_log "pest-db: ${#retry[@]} workers sem seed após cache; retry dump-in-container ${testing_db}"
            if docker exec olie-hc-mysql sh -c \
                "mysqldump -uroot -psandbox --single-transaction --routines --triggers --no-tablespaces ${testing_db} > ${container_sql}"; then
                workvm_olie_host_card_pest_db_parallel_import \
                    container-sql "$container_sql" "$api_main" "$fr_sum" "$stamp_dir" "${retry[@]}" || true
            else
                workvm_host_card_log "pest-db: retry dump falhou"
            fi
            docker exec olie-hc-mysql rm -f "$container_sql" 2>/dev/null || true
        fi
    elif [ "$reused" -gt 0 ]; then
        workvm_host_card_log "pest-db: reuse ${reused} workers (stamps ok; no clone)"
    fi

    # Sweep: nunca deixar stamp==FR em worker sem funnels/tester.
    local cleared=0
    for db in $(seq -f "${testing_db}_test_%g" 1 "$procs"); do
        if ! workvm_olie_host_card_pest_db_seed_ok "$db"; then
            workvm_olie_host_card_pest_clear_stamp "$api_main" "$db" "$stamp_dir"
            cleared=$((cleared + 1))
        fi
    done
    if [ "$cleared" -gt 0 ]; then
        workvm_host_card_log "pest-db: cleared ${cleared} lying worker stamp(s) (seed_ok fail)"
    fi

    workvm_host_card_log "pest-db: warmed ${testing_db} + ${procs} workers (no recreate)"
}

# Lock compartilhado ensure-prewarm ↔ Tests (evita double-import no MySQL shared).
workvm_olie_host_card_pest_db_prewarm_lock_path() {
    local card_dir="$1"
    printf '%s\n' "${card_dir}/pest-db-prewarm.lock"
}

workvm_olie_host_card_pest_db_prewarm_pid_path() {
    local card_dir="$1"
    printf '%s\n' "${card_dir}/pest-db-prewarm.pid"
}

# Warm sob flock bloqueante (Tests: espera prewarm em voo).
workvm_olie_host_card_pest_warm_with_lock() {
    local card_dir="$1"
    local compose_dir="$2"
    local pname="$3"
    local testing_db="$4"
    local procs="$5"
    local api_main="$6"
    local lock pid_file
    lock="$(workvm_olie_host_card_pest_db_prewarm_lock_path "$card_dir")"
    pid_file="$(workvm_olie_host_card_pest_db_prewarm_pid_path "$card_dir")"
    mkdir -p "$card_dir"
    if [ -f "$pid_file" ]; then
        local pid
        pid="$(tr -d '[:space:]' <"$pid_file" 2>/dev/null || true)"
        if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
            workvm_host_card_log "pest-db: waiting prewarm pid=$pid"
        fi
    fi
    (
        flock 9
        workvm_olie_host_card_pest_warm "$compose_dir" "$pname" "$testing_db" "$procs" "$api_main" \
            "$(workvm_olie_host_card_pest_stamp_dir "$card_dir")"
    ) 9>"$lock"
}

# Cancela prewarm em background (destroy do card).
workvm_olie_host_card_pest_db_prewarm_cancel() {
    local card_dir="$1"
    local pid_file pid
    pid_file="$(workvm_olie_host_card_pest_db_prewarm_pid_path "$card_dir")"
    [ -f "$pid_file" ] || return 0
    pid="$(tr -d '[:space:]' <"$pid_file" 2>/dev/null || true)"
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
        workvm_host_card_log "pest-db-prewarm: cancel pid=$pid"
        kill "$pid" 2>/dev/null || true
        pkill -P "$pid" 2>/dev/null || true
        sleep 0.2
        kill -9 "$pid" 2>/dev/null || true
    fi
    rm -f "$pid_file" 2>/dev/null || true
}
