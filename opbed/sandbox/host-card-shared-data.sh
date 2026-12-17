# Shared PostgreSQL/Redis para sandboxes Opbed.
# Problema: N× pgsql/redis estourava RAM no jarvis; mutation no Card
# corrompia opbed_local. Uma stack hc-opbed-data; sandbox só muda DB/prefixo.
# Sourced por host-card-ensure/destroy e opbed/sandbox/project.sh.

if ! declare -F workvm_host_card_heal_stale_network_endpoints >/dev/null 2>&1; then
    # shellcheck source=../../lib/docker-stale-network.sh
    source "$(cd "$(dirname "${BASH_SOURCE[0]}")/../../lib" && pwd)/docker-stale-network.sh"
fi

workvm_host_card_opbed_db_suffix() {
    printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | tr '-' '_' | tr -c 'a-z0-9_' '_' | sed 's/__*/_/g; s/^_//; s/_$//'
}

workvm_host_card_opbed_shared_data_dir() {
    printf '%s/opbed/_shared-data\n' "$(workvm_host_card_root)"
}

workvm_host_card_opbed_ensure_shared_data() {
    local meta_repo data_dir
    meta_repo="$(workvm_host_card_meta_repo)"
    data_dir="$(workvm_host_card_opbed_shared_data_dir)"
    mkdir -p "$data_dir"

    cp -f "${meta_repo}/opbed/sandbox/compose.host-data.yml" "$data_dir/compose.yaml"
    {
        printf 'COMPOSE_PROJECT_NAME=hc-opbed-data\n'
        printf 'COMPOSE_FILE=compose.yaml\n'
    } >"$data_dir/.env"

    workvm_host_card_heal_stale_network_endpoints \
        hc-opbed-data opbed-hc-pgsql opbed-hc-redis

    workvm_host_card_log "shared data up (hc-opbed-data → opbed-hc-pgsql/redis)"
    (
        cd "$data_dir"
        set -a
        # shellcheck disable=SC1091
        source .env
        set +a
        export COMPOSE_PROJECT_NAME=hc-opbed-data
        docker compose up -d --remove-orphans
    ) || return 1

    # First boot: official postgres image briefly accepts connections during
    # initdb, then restarts — require consecutive ready checks (see televisao).
    local i ready=0
    for i in $(seq 1 90); do
        if docker exec opbed-hc-pgsql pg_isready -q -d opbed -U root 2>/dev/null \
            && docker exec opbed-hc-redis redis-cli ping 2>/dev/null | grep -q PONG; then
            ready=$((ready + 1))
            if [ "$ready" -ge 3 ]; then
                return 0
            fi
        else
            ready=0
        fi
        sleep 2
    done
    workvm_host_card_log "shared data não ficou healthy a tempo"
    return 1
}

workvm_host_card_opbed_provision_card_databases() {
    local dns_slug="$1"
    local suffix api_db testing_db i sql

    suffix="$(workvm_host_card_opbed_db_suffix "$dns_slug")"
    api_db="db_${suffix}"
    testing_db="db_${suffix}_test"

    workvm_host_card_log "provision PostgreSQL DBs ${api_db} / ${testing_db}(+_*)"
    sql="SELECT 1 FROM pg_database WHERE datname='${api_db}'"
    if ! docker exec opbed-hc-pgsql psql -U root -d postgres -tAc "$sql" 2>/dev/null | grep -q 1; then
        docker exec opbed-hc-pgsql psql -U root -d postgres -c "CREATE DATABASE \"${api_db}\";" || return 1
    fi
    sql="SELECT 1 FROM pg_database WHERE datname='${testing_db}'"
    if ! docker exec opbed-hc-pgsql psql -U root -d postgres -tAc "$sql" 2>/dev/null | grep -q 1; then
        docker exec opbed-hc-pgsql psql -U root -d postgres -c "CREATE DATABASE \"${testing_db}\";" || return 1
    fi
    for i in $(seq 1 16); do
        sql="SELECT 1 FROM pg_database WHERE datname='${testing_db}_${i}'"
        if ! docker exec opbed-hc-pgsql psql -U root -d postgres -tAc "$sql" 2>/dev/null | grep -q 1; then
            docker exec opbed-hc-pgsql psql -U root -d postgres -c "CREATE DATABASE \"${testing_db}_${i}\";" || return 1
        fi
    done
}

workvm_host_card_opbed_drop_card_databases() {
    local dns_slug="$1"
    local suffix api_db testing_db i
    suffix="$(workvm_host_card_opbed_db_suffix "$dns_slug")"
    api_db="db_${suffix}"
    testing_db="db_${suffix}_test"
    [ -n "$suffix" ] || return 0
    docker inspect opbed-hc-pgsql --format '{{.State.Running}}' 2>/dev/null | grep -q true || return 0

    workvm_host_card_log "drop PostgreSQL DBs ${api_db} / ${testing_db}*"
    _opbed_drop_db() {
        local name="$1"
        docker exec opbed-hc-pgsql psql -U root -d postgres -v ON_ERROR_STOP=1 -c \
            "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='${name}' AND pid <> pg_backend_pid();" \
            >/dev/null 2>&1 || true
        docker exec opbed-hc-pgsql psql -U root -d postgres -c "DROP DATABASE IF EXISTS \"${name}\";" 2>/dev/null || true
    }
    _opbed_drop_db "$api_db"
    _opbed_drop_db "$testing_db"
    for i in $(seq 1 16); do
        _opbed_drop_db "${testing_db}_${i}"
    done
}
