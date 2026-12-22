#!/usr/bin/env bash
# Locav/Televisão workspace: dest under GIT_ROOT, product folders = card worktree clones.
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=host-card.sh
. "$ROOT/lib/host-card.sh"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

# Fake "other card" meta (só e2e) — se write/bind usassem isto, api/front sumiriam.
OTHER_META="$TMP/other-card-meta"
mkdir -p "$OTHER_META/televisao/televisao-front-e2e"
printf '%s\n' '{"folders":[{"name":"git","path":".."},{"name":"televisao-api","path":"televisao-api"},{"name":"televisao-front","path":"televisao-front"},{"name":"televisao-front-e2e","path":"televisao-front-e2e"}]}' \
    >"$OTHER_META/televisao/workspace.code-workspace"

# Live GIT_ROOT com clones base + template.
LIVE="$TMP/git"
mkdir -p "$LIVE/televisao/televisao-api/.git" \
    "$LIVE/televisao/televisao-front/.git" \
    "$LIVE/televisao/televisao-front-e2e"
cp "$OTHER_META/televisao/workspace.code-workspace" "$LIVE/televisao/workspace.code-workspace"

# Card TV sob host-cards root, com clones de produto isolados.
export WORKVM_HOST_CARD_ROOT="$TMP/host-cards"
export GIT_ROOT="$LIVE"
CARD_DIR="$(workvm_host_card_dir televisao televisao-tv-99)"
mkdir -p "$CARD_DIR/worktree/git/televisao/televisao-front-e2e" \
    "$CARD_DIR/worktree/televisao-api/.git" \
    "$CARD_DIR/worktree/televisao-front/.git"
# Meta do card precisa parecer repo git (bind exige .git).
mkdir -p "$CARD_DIR/worktree/git/.git"

# Simula prefer_meta: lib "vive" no other-card meta.
workvm_host_card_meta_repo() { printf '%s\n' "$OTHER_META"; }

src="$(workvm_host_card_workspace_src televisao)"
[[ "$src" == "$LIVE/televisao/workspace.code-workspace" ]]

ws="$(workvm_host_card_write_workspace televisao televisao-tv-99 TV-99)"
[[ "$ws" == "$LIVE/televisao/televisao-tv-99.code-workspace" ]]
[ -f "$ws" ]

python3 - "$ws" <<'PY'
import json, sys
raw = json.load(open(sys.argv[1]))
names = {f["name"] for f in raw["folders"]}
assert "televisao-api" in names, names
assert "televisao-front" in names, names
assert "televisao-front-e2e" in names, names
PY

workvm_host_card_bind_workspace_worktree televisao "$ws" "$CARD_DIR"

python3 - "$ws" "$LIVE" "$CARD_DIR" <<'PY'
import json, sys
from pathlib import Path
ws, live, card = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
raw = json.load(ws.open())
by = {f["name"]: f["path"] for f in raw["folders"]}
assert by["televisao-api"] == str((card / "worktree/televisao-api").resolve()), by["televisao-api"]
assert by["televisao-front"] == str((card / "worktree/televisao-front").resolve()), by["televisao-front"]
# e2e privado → worktree do card, não o meta de outro card
assert by["televisao-front-e2e"] == str(
    (card / "worktree/git/televisao/televisao-front-e2e").resolve()
), by["televisao-front-e2e"]
assert by["git"] == str((card / "worktree/git").resolve())
assert by["televisao-api"] != str((live / "televisao/televisao-api").resolve())
PY

printf 'host_card_workspace_shared_test: ok\n'
