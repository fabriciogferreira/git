#!/usr/bin/env bash
# Laravel Boost MCP no host-card.
# Problema: o overlay aponta para o container WorkVM `olie-api-main`; no
# jarvis cada card é `hc-olie-*-app-1` ou, na Televisão, `hc-*-backend-1`,
# e o mcp.json user-level é um só. Este wrapper lê o container do card
# ativo (ensure / open Cursor).
# A janela do card sobe antes do compose. O Cursor abandona o initialize
# em ~30s e deixa o Boost em erro. O proxy responde o handshake na hora
# e só então encaminha o stdio quando o artisan do container responde.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
POINTER="${XDG_CONFIG_HOME:-$HOME/.config}/workvm/host-card-boost-container"
PROXY="${ROOT}/bin/workvm-host-card-boost-mcp-proxy.py"

container=""
if [ -f "$POINTER" ]; then
    container="$(tr -d '[:space:]' <"$POINTER" || true)"
fi
if [ -z "$container" ]; then
    container="$(
        docker ps --format '{{.Names}}' 2>/dev/null \
            | grep -E '^hc-(olie-.+-app-1|.+-backend-1)$' \
            | head -1 || true
    )"
fi
if [ -z "$container" ]; then
    echo "workvm-host-card-boost-mcp: nenhum container hc-olie-*-app-1 / hc-*-backend-1 (rode ensure)" >&2
    exit 1
fi

export WORKVM_BOOST_ROOT="$ROOT"
export WORKVM_BOOST_CONTAINER="$container"
exec python3 "$PROXY"
