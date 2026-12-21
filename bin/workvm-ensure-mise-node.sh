#!/usr/bin/env bash
# Omarchy declara node lazy no mise. Sem versão ativa, o shim `npx` morre
# (`No version is set for shim: npx`) e o Cursor marca MCP stdio como
# disconnected — o plugin shadcn chama `npx` cru; o PrimeVue já usa wrapper.
# `mise install` sozinho não ativa o shim. Este script ativa node no global
# (`mise use -g`) e só então reinstala se o binário ainda estiver quebrado.
# Idempotente; silencioso no sucesso.
# Uso: workvm-ensure-mise-node.sh   (exit 0 se npx ok após ativar/reparar)
set -euo pipefail

MISE_BIN="${MISE_BIN:-}"
if [ -z "$MISE_BIN" ]; then
    if [ -x /usr/bin/mise ]; then
        MISE_BIN=/usr/bin/mise
    elif command -v mise >/dev/null 2>&1; then
        MISE_BIN="$(command -v mise)"
    else
        echo "workvm-ensure-mise-node: mise não encontrado" >&2
        exit 1
    fi
fi

export PATH="${HOME}/.local/share/mise/shims:/usr/bin:/bin:${PATH:-}"

npx_ok() {
    # Sem stderr de avisos do mise — só importa o código.
    npx -v >/dev/null 2>&1
}

if npx_ok; then
    exit 0
fi

# Versão já instalada, current, ou latest. Não force-reinstall antes de ativar.
pick_node_ver() {
    local ver=""
    ver="$("$MISE_BIN" current node 2>/dev/null | awk '{print $1}' || true)"
    if [ -n "$ver" ] && [ "$ver" != "system" ]; then
        printf '%s\n' "$ver"
        return 0
    fi
    ver="$(ls -1d "${HOME}/.local/share/mise/installs/node"/[0-9]* 2>/dev/null \
        | sed 's|.*/||' \
        | sort -V \
        | tail -1 || true)"
    if [ -n "$ver" ]; then
        printf '%s\n' "$ver"
        return 0
    fi
    printf '%s\n' "latest"
}

activate_node() {
    local ver="$1"
    echo "workvm-ensure-mise-node: npx sem versão ativa — mise use -g node@${ver}" >&2
    "$MISE_BIN" use -g "node@${ver}" >&2
}

ver="$(pick_node_ver)"
activate_node "$ver"

if npx_ok; then
    exit 0
fi

echo "workvm-ensure-mise-node: npx quebrado — mise install --force node@${ver}" >&2
"$MISE_BIN" install --force "node@${ver}" >&2
activate_node "$ver"

if ! npx_ok; then
    echo "workvm-ensure-mise-node: npx ainda falha após ativar node@${ver}" >&2
    exit 1
fi
