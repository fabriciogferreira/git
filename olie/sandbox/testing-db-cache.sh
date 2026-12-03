# Cache do schema+seed de teste Olie (testing_sb_*), estilo vendor.
# Problema: o 1º Pest num sandbox frio gasta ~70s+ em migrate:fresh +
# TestingDatabaseSeeder no MySQL shared. FastRefresh só pula migrate quando
# o DB já tem schema e o checksum em storage/app bate. Este cache grava um
# mysqldump no host e, no ensure (create / após sync / antes do job), importa
# + carimba o checksum. Chave igual → reusa dump; chave nova → rebuild.
# Opt-out: WORKVM_OLIE_TESTING_DB_CACHE=0
# Sourced por olie/sandbox/project.sh.

workvm_olie_testing_db_cache_enabled() {
    case "${WORKVM_OLIE_TESTING_DB_CACHE:-1}" in
        0|false|no|off) return 1 ;;
        *) return 0 ;;
    esac
}

workvm_olie_testing_db_cache_dir() {
    printf '%s/workvm/cache/olie-testing-db\n' "${XDG_DATA_HOME:-$HOME/.local/share}"
}

workvm_olie_testing_db_cache_applied_dir() {
    printf '%s/applied\n' "$(workvm_olie_testing_db_cache_dir)"
}

# Chave estável: sha256 do conteúdo em disco das migrations e dos seeders do
# TestingDatabaseSeeder (closure). Mesmo conteúdo em N cards = hit; nova migration
# ou mudança nesses seeders = miss → rebuild. Não usar mtime (worktree muda).
# Não usar `git rev-parse HEAD:...`: o worktree do sandbox é cópia sem .git dentro
# de ~/git, então o git subia para o meta-repo, não achava database/migrations e a
# chave falhava (before_job → "cache key falhou").
workvm_olie_testing_db_cache_key() {
    local api_main="$1"
    local mig key
    [ -d "$api_main/database/migrations" ] || return 1
    mig="$(
        cd "$api_main/database/migrations" \
            && find . -maxdepth 1 -type f -name '*.php' -print0 \
            | LC_ALL=C sort -z \
            | xargs -0 -r sha256sum \
            | sha256sum \
            | awk '{print $1}'
    )" || return 1
    key="$(
        {
            printf 'migrations:%s\n' "$mig"
            # Closure de TestingDatabaseSeeder::run() (manter alinhado ao PHP).
            for _tdc_seeder in \
                TestingDatabaseSeeder \
                UserSeeder \
                FrameSeeder \
                FrameDataSeeder \
                PermissionsSeeder \
                SystemSeeder \
                ProductSeeder
            do
                _tdc_file="$api_main/database/seeders/${_tdc_seeder}.php"
                if [ -f "$_tdc_file" ]; then
                    printf 'seeder:%s:%s\n' "$_tdc_seeder" "$(sha256sum "$_tdc_file" | awk '{print $1}')"
                else
                    printf 'seeder:%s:missing\n' "$_tdc_seeder"
                fi
            done
        } | sha256sum | awk '{print $1}'
    )" || return 1
    case "$key" in
        [a-f0-9][a-f0-9][a-f0-9][a-f0-9]*) printf '%s\n' "$key" ;;
        *) return 1 ;;
    esac
}

# Checksum que o FastRefresh vai calcular neste worktree (mtime + path no container).
# Só para carimbar storage/app após o import — não é a chave do dump.
workvm_olie_testing_db_cache_fastrefresh_checksum() {
    local sandbox_id="$1"
    local api_main="$2"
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
    out="$(workvm_sandbox_container_compose "$sandbox_id" exec -T app \
        php storage/app/_workvm_migration_checksum.php 2>/dev/null | tr -d '\r' | tail -n1)" || return 1
    rm -f "$script"
    case "$out" in
        [a-f0-9][a-f0-9][a-f0-9][a-f0-9]*) printf '%s\n' "$out" ;;
        *) return 1 ;;
    esac
}

# Laravel Str::slug do nome do DB → nome do arquivo migration-checksum_*.txt
workvm_olie_testing_db_cache_db_slug() {
    local db="$1"
    printf '%s' "$db" | tr '[:upper:]' '[:lower:]' | sed -E 's/[^a-z0-9]+/-/g; s/^-+//; s/-+$//'
}

workvm_olie_testing_db_cache_stamp() {
    local api_main="$1"
    local testing_db="$2"
    local checksum="$3"
    local slug file
    slug="$(workvm_olie_testing_db_cache_db_slug "$testing_db")"
    mkdir -p "${api_main}/storage/app"
    file="${api_main}/storage/app/migration-checksum_${slug}.txt"
    printf '%s' "$checksum" >"$file"
}

workvm_olie_testing_db_cache_recreate_db() {
    local testing_db="$1"
    docker exec olie-hc-mysql mysql -uroot -psandbox -e \
        "DROP DATABASE IF EXISTS \`${testing_db}\`; CREATE DATABASE \`${testing_db}\` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci; GRANT ALL PRIVILEGES ON \`${testing_db}\`.* TO 'sandbox'@'%'; FLUSH PRIVILEGES;"
}

# Schema+tabelas não bastam: FastRefresh re-seed sem DEVELOPMENT_FRAME cria
# OlieDev com subdomain "" → getTestFrame() null e baseline Mutation vermelha.
# Mesmo critério do host-card pest warm (tester + frame DEVELOPMENT_FRAME).
workvm_olie_testing_db_cache_seed_ok() {
    local db="$1"
    local frame="${2:-devframe}"
    local n
    n="$(docker exec olie-hc-mysql mysql -uroot -psandbox -N -e \
        "SELECT COUNT(*) FROM \`${db}\`.users u
         JOIN \`${db}\`.frames f ON f.subdomain='${frame}'
         WHERE u.email='tester@olie.ai'" 2>/dev/null || echo 0)"
    [ "${n:-0}" -ge 1 ] 2>/dev/null
}

# Importa dump se DB vazio OU se a chave aplicada ≠ chave atual (schema stale)
# OU se o seed útil sumiu (KEEP_POOL + FastRefresh reseed sujo / failed slot).
workvm_olie_testing_db_cache_apply() {
    local testing_db="$1"
    local dump_gz="$2"
    local cache_key="$3"
    local tables applied_dir keyfile need_import=0 applied=""

    applied_dir="$(workvm_olie_testing_db_cache_applied_dir)"
    mkdir -p "$applied_dir"
    keyfile="${applied_dir}/${testing_db}.key"

    tables="$(docker exec olie-hc-mysql mysql -uroot -psandbox -N -e \
        "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='${testing_db}'" 2>/dev/null || echo 0)"
    if [ -f "$keyfile" ]; then
        applied="$(tr -d '\r\n' <"$keyfile" 2>/dev/null || true)"
    fi

    if [ "${tables:-0}" -eq 0 ] 2>/dev/null; then
        need_import=1
    elif [ "$applied" != "$cache_key" ]; then
        workvm_sandbox_log "testing-db-cache: ${testing_db} chave stale (applied≠current); reimport"
        need_import=1
    elif ! workvm_olie_testing_db_cache_seed_ok "$testing_db"; then
        workvm_sandbox_log "testing-db-cache: ${testing_db} seed unhealthy (tester@olie.ai + frames.subdomain=devframe); reimport"
        need_import=1
    fi

    if [ "$need_import" -eq 0 ]; then
        workvm_sandbox_log "testing-db-cache: ${testing_db} ok (${tables} tables, key hit, seed ok); skip import"
        return 0
    fi

    workvm_sandbox_log "testing-db-cache: import → ${testing_db}"
    workvm_olie_testing_db_cache_recreate_db "$testing_db" || return 1
    gunzip -c "$dump_gz" | docker exec -i olie-hc-mysql mysql -uroot -psandbox "$testing_db" || return 1
    if ! workvm_olie_testing_db_cache_seed_ok "$testing_db"; then
        workvm_sandbox_log "testing-db-cache: ERROR import sem seed útil (${testing_db}; dump incompleto?)"
        rm -f "$keyfile"
        return 1
    fi
    printf '%s' "$cache_key" >"$keyfile"
}

# migrate:fresh + TestingDatabaseSeeder num DB scratch → mysqldump gzip no cache.
workvm_olie_testing_db_cache_build() {
    local sandbox_id="$1"
    local cache_key="$2"
    local dump_gz="$3"
    local scratch sum_path
    scratch="olie_tdcache_$(printf '%s' "$cache_key" | cut -c1-16)"
    sum_path="${dump_gz%.sql.gz}.key"

    workvm_sandbox_log "testing-db-cache: build miss → scratch ${scratch}"
    docker exec olie-hc-mysql mysql -uroot -psandbox -e \
        "DROP DATABASE IF EXISTS \`${scratch}\`; CREATE DATABASE \`${scratch}\`; GRANT ALL PRIVILEGES ON \`${scratch}\`.* TO 'sandbox'@'%'; FLUSH PRIVILEGES;" \
        || return 1

    # FrameSeeder: env('DEVELOPMENT_FRAME') — sem isto o dump nasce com subdomain "".
    if ! workvm_sandbox_container_compose "$sandbox_id" exec -T \
        -e "DB_DATABASE=${scratch}" \
        -e "DEVELOPMENT_FRAME=devframe" \
        app php artisan migrate:fresh --force --no-interaction \
        --seeder=Database\\Seeders\\TestingDatabaseSeeder --seed
    then
        docker exec olie-hc-mysql mysql -uroot -psandbox -e "DROP DATABASE IF EXISTS \`${scratch}\`;" 2>/dev/null || true
        workvm_sandbox_log "testing-db-cache: ERROR build migrate:fresh+seed falhou (scratch ${scratch})"
        return 1
    fi

    if ! workvm_olie_testing_db_cache_seed_ok "$scratch"; then
        docker exec olie-hc-mysql mysql -uroot -psandbox -e "DROP DATABASE IF EXISTS \`${scratch}\`;" 2>/dev/null || true
        workvm_sandbox_log "testing-db-cache: ERROR build seed sem frames.subdomain=devframe (scratch ${scratch})"
        return 1
    fi

    mkdir -p "$(dirname "$dump_gz")"
    docker exec olie-hc-mysql mysqldump -uroot -psandbox \
        --single-transaction --routines --triggers --no-tablespaces \
        "$scratch" | gzip -c >"${dump_gz}.tmp" || {
        rm -f "${dump_gz}.tmp"
        docker exec olie-hc-mysql mysql -uroot -psandbox -e "DROP DATABASE IF EXISTS \`${scratch}\`;" 2>/dev/null || true
        workvm_sandbox_log "testing-db-cache: ERROR mysqldump falhou"
        return 1
    }
    mv -f "${dump_gz}.tmp" "$dump_gz"
    printf '%s' "$cache_key" >"$sum_path"
    docker exec olie-hc-mysql mysql -uroot -psandbox -e "DROP DATABASE IF EXISTS \`${scratch}\`;" 2>/dev/null || true
    workvm_sandbox_log "testing-db-cache: wrote $(basename "$dump_gz")"
}

# Garante dump da chave atual (flock: N sandboxes não rebuildam em paralelo).
workvm_olie_testing_db_cache_ensure_dump() {
    local sandbox_id="$1"
    local cache_key="$2"
    local dump_gz="$3"
    local lock="${dump_gz}.lock"

    mkdir -p "$(dirname "$dump_gz")"
    # shellcheck disable=SC2094
    (
        flock 9
        if [ -f "$dump_gz" ]; then
            workvm_sandbox_log "testing-db-cache: hit $(basename "$dump_gz")"
            exit 0
        fi
        workvm_olie_testing_db_cache_build "$sandbox_id" "$cache_key" "$dump_gz"
    ) 9>"$lock"
}

# Hit: import+stamp. Miss: build+import+stamp. Falha → return 1 (não engolir frio).
# Importa em testing_sb_* e api_sb_*: o compose injeta DB_DATABASE=api_sb_*
# e o Pest/FastRefresh ainda migra api_sb no 1º run (~90s) mesmo com
# phpunit force=true em alguns boots — carimbar os dois evita o frio.
# Sempre restampa FastRefresh (rsync muda mtime das migrations).
# workers=N (>0): também <testing_db>_test_1..N, os DBs do `pest --parallel`.
# Sem isso o 1º filho de cada token do --mutate migra (~70s) além do timeout
# por mutante (~baseline+5s), é morto no meio do schema load e deixa o DB sem
# a tabela `migrations`; aí migrate:fresh pula o wipe e falha para sempre
# ("Table 'admins' already exists") → mutantes contados como mortos.
workvm_olie_testing_db_cache_ensure_for_sandbox() {
    local sandbox_id="$1"
    local wt="$2"
    local testing_db="$3"
    local api_db="${4:-}"
    local workers="${5:-0}"
    local api_main cache_key fr_sum cache_dir dump_gz worker_db t

    workvm_olie_testing_db_cache_enabled || return 0
    workvm_sandbox_olie_shared_data_enabled || return 0

    api_main="${wt}/api-main"
    [ -d "${api_main}/database/migrations" ] || return 0
    docker inspect olie-hc-mysql --format '{{.State.Running}}' 2>/dev/null | grep -q true || {
        workvm_sandbox_log "testing-db-cache: ERROR olie-hc-mysql não está running"
        return 1
    }

    cache_key="$(workvm_olie_testing_db_cache_key "$api_main")" || {
        workvm_sandbox_log "testing-db-cache: ERROR cache key falhou (git tree migrations/seeders?)"
        return 1
    }

    cache_dir="$(workvm_olie_testing_db_cache_dir)"
    mkdir -p "$cache_dir"
    dump_gz="${cache_dir}/${cache_key}.sql.gz"

    workvm_olie_testing_db_cache_ensure_dump "$sandbox_id" "$cache_key" "$dump_gz" || {
        workvm_sandbox_log "testing-db-cache: ERROR ensure dump falhou (key=${cache_key})"
        return 1
    }
    [ -f "$dump_gz" ] || {
        workvm_sandbox_log "testing-db-cache: ERROR dump ausente após ensure: $dump_gz"
        return 1
    }

    # Dump antigo (build sem DEVELOPMENT_FRAME) importa tabelas mas seed_ok falha.
    # Sem invalidar o .sql.gz o ensure_dump fica em hit eterno → create sempre red.
    if ! workvm_olie_testing_db_cache_apply "$testing_db" "$dump_gz" "$cache_key"; then
        workvm_sandbox_log "testing-db-cache: apply testing falhou — invalida dump e rebuild 1×"
        rm -f "$dump_gz" "${dump_gz%.sql.gz}.key" "${dump_gz}.lock"
        workvm_olie_testing_db_cache_ensure_dump "$sandbox_id" "$cache_key" "$dump_gz" || {
            workvm_sandbox_log "testing-db-cache: ERROR rebuild dump falhou (key=${cache_key})"
            return 1
        }
        workvm_olie_testing_db_cache_apply "$testing_db" "$dump_gz" "$cache_key" || {
            workvm_sandbox_log "testing-db-cache: ERROR apply testing falhou após rebuild (${testing_db})"
            return 1
        }
    fi
    if [ -n "$api_db" ]; then
        workvm_olie_testing_db_cache_apply "$api_db" "$dump_gz" "$cache_key" || {
            workvm_sandbox_log "testing-db-cache: ERROR apply api falhou (${api_db})"
            return 1
        }
    fi
    case "$workers" in
        ''|*[!0-9]*) workers=0 ;;
    esac
    for ((t = 1; t <= workers; t++)); do
        worker_db="${testing_db}_test_${t}"
        workvm_olie_testing_db_cache_apply "$worker_db" "$dump_gz" "$cache_key" || {
            workvm_sandbox_log "testing-db-cache: ERROR apply worker falhou (${worker_db})"
            return 1
        }
    done

    # Carimbo = o que o FastRefresh calcula AGORA neste worktree (mtimes locais).
    fr_sum="$(workvm_olie_testing_db_cache_fastrefresh_checksum "$sandbox_id" "$api_main")" || {
        workvm_sandbox_log "testing-db-cache: ERROR FastRefresh checksum falhou após import"
        return 1
    }
    workvm_olie_testing_db_cache_stamp "$api_main" "$testing_db" "$fr_sum"
    if [ -n "$api_db" ]; then
        workvm_olie_testing_db_cache_stamp "$api_main" "$api_db" "$fr_sum"
    fi
    for ((t = 1; t <= workers; t++)); do
        workvm_olie_testing_db_cache_stamp "$api_main" "${testing_db}_test_${t}" "$fr_sum"
    done
    workvm_sandbox_log "testing-db-cache: ensure ok ${testing_db}${api_db:+ + $api_db}$([ "$workers" -gt 0 ] && printf ' + %s_test_1..%s' "$testing_db" "$workers") (key=${cache_key:0:12}…)"
}
