#!/usr/bin/env bash
# Olie selective repos: bind workspace only mounts repos.json allowlist.
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=host-card.sh
. "$ROOT/lib/host-card.sh"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

export WORKVM_HOST_CARD_ROOT="$TMP/host-cards"
export GIT_ROOT="$TMP/git"

CARD_DIR="$(workvm_host_card_dir olie olie-dop-9999)"
WT="$CARD_DIR/worktree"
mkdir -p "$WT/git/.git" \
    "$WT/api-main/.git" \
    "$WT/olie-fronts/.git" \
    "$WT/backoffice/.git" \
    "$WT/docs/.git" \
    "$WT/git/olie/cards/DOP-9999" \
    "$WT/git/olie/olie-front-tests"

printf '%s\n' '{"code":"DOP-9999","workspace":""}' >"$CARD_DIR/meta.json"

# Leftover clones exist on disk; allowlist is only api-main.
cat >"$WT/git/olie/cards/DOP-9999/repos.json" <<'EOF'
{
  "version": 1,
  "code": "DOP-9999",
  "repos": ["api-main"],
  "sources": {"api-main": ["always"]}
}
EOF

LIVE="$GIT_ROOT/olie"
mkdir -p "$LIVE"
WS="$LIVE/olie-dop-9999.code-workspace"
printf '%s\n' '{"folders":[],"settings":{}}' >"$WS"

# Patch meta workspace path for bind's code lookup (already have meta.json).
python3 - "$CARD_DIR/meta.json" "$WS" <<'PY'
import json, sys
path, ws = sys.argv[1], sys.argv[2]
meta = json.load(open(path, encoding="utf-8"))
meta["workspace"] = ws
json.dump(meta, open(path, "w", encoding="utf-8"), indent=2)
open(path, "a", encoding="utf-8").write("\n")
PY

workvm_host_card_bind_workspace_worktree olie "$WS" "$CARD_DIR"

python3 - "$WS" "$WT" <<'PY'
import json, sys
from pathlib import Path
ws, wt = Path(sys.argv[1]), Path(sys.argv[2])
raw = json.load(ws.open())
by = {f["name"]: f["path"] for f in raw["folders"]}
assert set(by) == {"api-main", "git"}, by
assert by["api-main"] == str((wt / "api-main").resolve())
assert by["git"] == str((wt / "git").resolve())
assert "backoffice" not in by
assert "docs" not in by
assert "olie-fronts" not in by
assert "olie-front-tests" not in by
assert "olie-e2e" not in by
PY

# Front in allowlist → front-tests folder appears.
cat >"$WT/git/olie/cards/DOP-9999/repos.json" <<'EOF'
{
  "version": 1,
  "code": "DOP-9999",
  "repos": ["api-main", "olie-fronts"],
  "sources": {"api-main": ["always"], "olie-fronts": ["manual"]}
}
EOF
workvm_host_card_bind_workspace_worktree olie "$WS" "$CARD_DIR"
python3 - "$WS" <<'PY'
import json, sys
by = {f["name"] for f in json.load(open(sys.argv[1]))["folders"]}
assert by == {"api-main", "olie-fronts", "olie-front-tests", "git"}, by
PY

# Revisão produção: sticky repos.json still has product repos, workspace is git only.
cat >"$WT/git/olie/cards/DOP-9999/project.slim.json" <<'EOF'
{
  "project": {
    "funnel_steps": [
      {
        "id": 1454,
        "name": "Revisão produção",
        "catalog_name": "Revisão produção"
      }
    ]
  }
}
EOF
workvm_host_card_bind_workspace_worktree olie "$WS" "$CARD_DIR"
python3 - "$WS" <<'PY'
import json, sys
by = {f["name"] for f in json.load(open(sys.argv[1]))["folders"]}
assert by == {"git"}, by
PY
# Sticky file must not shrink when production bind runs.
python3 - "$WT/git/olie/cards/DOP-9999/repos.json" <<'PY'
import json, sys
repos = json.load(open(sys.argv[1]))["repos"]
assert repos == ["api-main", "olie-fronts"], repos
PY

printf 'host_card_repos_bind_test: ok\n'
