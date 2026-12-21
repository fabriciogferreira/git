#!/usr/bin/env bash
# Node instalado sem `mise use -g` deixa o shim npx morto. O ensure antigo
# só dava `install --force` e o plugin shadcn continuava disconnected.
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/.." && pwd)"
ENSURE="$ROOT/bin/workvm-ensure-mise-node.sh"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

REAL_CONFIG="${XDG_CONFIG_HOME:-$HOME/.config}/mise/config.toml"
REAL_SUM=""
if [ -f "$REAL_CONFIG" ]; then
    REAL_SUM="$(cksum "$REAL_CONFIG")"
fi

export MISE_CONFIG_DIR="$TMP/mise-config"
mkdir -p "$MISE_CONFIG_DIR"

npx_shim() {
    PATH="${HOME}/.local/share/mise/shims:/usr/bin:/bin" npx -v >/dev/null 2>&1
}

if npx_shim; then
    echo "FAIL: isolated mise config should leave npx inactive" >&2
    exit 1
fi

"$ENSURE"

if ! npx_shim; then
    echo "FAIL: ensure did not activate npx" >&2
    exit 1
fi

if [ ! -f "$MISE_CONFIG_DIR/config.toml" ] || ! grep -q 'node' "$MISE_CONFIG_DIR/config.toml"; then
    echo "FAIL: ensure did not write isolated global node config" >&2
    cat "$MISE_CONFIG_DIR/config.toml" 2>/dev/null || true
    exit 1
fi

# Second run is a no-op success.
"$ENSURE"

if [ -f "$REAL_CONFIG" ]; then
    if [ "$(cksum "$REAL_CONFIG")" != "$REAL_SUM" ]; then
        echo "FAIL: ensure mutated the real mise config" >&2
        exit 1
    fi
fi

echo "OK workvm-ensure-mise-node_test"
