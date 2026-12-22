#!/usr/bin/env bash
# Card meta sync must advance past skip-worktree MCP stubs even when main
# deletes those paths. Status stays clean; checkout -f still aborts without prepare.
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=host-card.sh
. "$ROOT/lib/host-card.sh"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

LIVE="$TMP/live"
CARD="$TMP/card"
MCP_REL="televisao/televisao-front-e2e/.cursor/mcp.json"

mkdir -p "$LIVE" "$CARD/worktree"
git -C "$LIVE" init -q -b main
git -C "$LIVE" config user.email "hc@example.test"
git -C "$LIVE" config user.name "HC"
mkdir -p "$LIVE/$(dirname "$MCP_REL")" "$LIVE/lib"
printf '%s\n' '{"mcpServers":{"tv":{}}}' >"$LIVE/$MCP_REL"
printf 'keep\n' >"$LIVE/README"
# Sync sources common.sh from the live meta when the CLI did not load it.
cp "$ROOT/lib/common.sh" "$ROOT/lib/git.sh" "$ROOT/lib/cursor.sh" "$ROOT/lib/session.sh" \
    "$LIVE/lib/"
git -C "$LIVE" add README "$MCP_REL" lib
git -C "$LIVE" commit -q -m "base with e2e mcp"

git clone -q --local -- "$LIVE" "$CARD/worktree/git"
printf '%s\n' '{"project":"olie","code":"DOP-0"}' >"$CARD/meta.json"

# Local MCP stub + skip-worktree: porcelain stays empty.
printf '%s\n' '{"mcpServers":{}}' >"$CARD/worktree/git/$MCP_REL"
git -C "$CARD/worktree/git" update-index --skip-worktree -- "$MCP_REL"
[ -z "$(git -C "$CARD/worktree/git" status --porcelain)" ]
git -C "$CARD/worktree/git" ls-files -v -- "$MCP_REL" | grep -q '^S '

# Live main drops the versioned e2e tree (private suite moved out of meta).
git -C "$LIVE" rm -q -r televisao
git -C "$LIVE" commit -q -m "drop versioned e2e"

# Without prepare, the same checkout the old sync used still fails.
git -C "$CARD/worktree/git" fetch --quiet "$LIVE" main
if git -C "$CARD/worktree/git" -c core.hooksPath=/dev/null \
    checkout --quiet -f -B main FETCH_HEAD 2>/dev/null; then
    printf 'checkout succeeded without prepare; skip-worktree no longer blocks\n' >&2
    exit 1
fi
[ "$(git -C "$CARD/worktree/git" rev-parse HEAD)" != "$(git -C "$LIVE" rev-parse main)" ]

workvm_host_card_meta_repo() { printf '%s\n' "$LIVE"; }

workvm_host_card_sync_meta_clone "$CARD"

[ "$(git -C "$CARD/worktree/git" rev-parse HEAD)" = "$(git -C "$LIVE" rev-parse main)" ]
[ "$(git -C "$CARD/worktree/git" symbolic-ref --short HEAD)" = "main" ]
[ ! -e "$CARD/worktree/git/$MCP_REL" ]
[ ! -e "$CARD/worktree/git/televisao" ]

# Idempotent: already on live main.
workvm_host_card_sync_meta_clone "$CARD"
[ "$(git -C "$CARD/worktree/git" rev-parse HEAD)" = "$(git -C "$LIVE" rev-parse main)" ]

printf 'host_card_sync_meta_clone_test: ok\n'
