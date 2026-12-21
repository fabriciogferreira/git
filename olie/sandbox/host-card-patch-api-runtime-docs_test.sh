#!/usr/bin/env bash
# Open do host-card reescreve CLAUDE.md/overlay: olie-api-main não existe no card.
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/../.." && pwd)"
PATCH="$ROOT/olie/sandbox/host-card-patch-api-runtime-docs.py"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fail() {
    echo "FAIL: $*" >&2
    exit 1
}

CARD="$TMP/host-cards/olie/olie-dop-1291"
API="$CARD/worktree/api-main"
mkdir -p "$API/.cursor/rules" "$CARD/worktree/git/bin"
printf '%s\n' '{"project":"olie","code":"DOP-1291","id":"olie-dop-1291"}' >"$CARD/meta.json"
printf '#!/bin/sh\n' >"$CARD/worktree/git/bin/workvm-host-card-pest"
chmod +x "$CARD/worktree/git/bin/workvm-host-card-pest"

cat >"$API/CLAUDE.md" <<'EOF'
# CLAUDE.md

## Runtime & Commands

The app runs inside Docker. The PHP container is named `olie-api-main`.

Always prefix PHP/artisan/composer commands with `docker exec olie-api-main`:

```bash
docker exec olie-api-main php artisan <cmd>
```

Other services: `olie-horizon`. Traefik routes `*.olie.localhost` → `olie-api-main`.

## Architecture: Multi-Tenancy via FrameContext
EOF

cat >"$API/.cursor/rules/olie-project.mdc" <<'EOF'
---
description: Olie api-main map
---

# Olie api-main (Cursor)

## Runtime

All PHP/Artisan/Composer/tests:

`docker exec olie-api-main <command>`

Do not run bare `php artisan` on the host.

## Non-negotiables
EOF

cat >"$API/.cursor/rules/testing.mdc" <<'EOF'
# Testing

Run via:

`docker exec olie-api-main php artisan test --compact --filter=X`

If tests cannot run, stop and report.
EOF

git -C "$API" init -q -b develop
git -C "$API" config user.email "host@example.test"
git -C "$API" config user.name "Host"
git -C "$API" add CLAUDE.md
git -C "$API" commit -q -m "docs"

python3 "$PATCH" "$API"

grep -q 'hc-olie-dop-1291-app-1' "$API/CLAUDE.md" || fail "CLAUDE.md missing card container"
grep -q 'hc-olie-dop-1291-http-1' "$API/CLAUDE.md" || fail "CLAUDE.md missing http access-log container"
grep -q 'hc-olie-dop-1291-front-management-1' "$API/CLAUDE.md" || fail "CLAUDE.md missing front container"
grep -q 'hc-olie-dop-1291-olie-e2e-1' "$API/CLAUDE.md" || fail "CLAUDE.md missing e2e container"
grep -q 'HOSTCARD_RUNTIME' "$API/CLAUDE.md" || fail "CLAUDE.md missing marker"
grep -q 'workvm-host-card-pest --project olie --code DOP-1291' "$API/CLAUDE.md" \
    || fail "CLAUDE.md missing pest wrapper"
! grep -q 'docker exec olie-api-main' "$API/CLAUDE.md" || fail "CLAUDE.md still execs olie-api-main"
grep -q 'hc-olie-dop-1291-app-1' "$API/.cursor/rules/olie-project.mdc" \
    || fail "olie-project.mdc missing card container"
grep -q 'hc-olie-dop-1291-http-1' "$API/.cursor/rules/olie-project.mdc" \
    || fail "olie-project.mdc missing http container"
! grep -q 'docker exec olie-api-main' "$API/.cursor/rules/olie-project.mdc" \
    || fail "olie-project.mdc still execs olie-api-main"
grep -q 'workvm-host-card-pest --project olie --code DOP-1291' "$API/.cursor/rules/testing.mdc" \
    || fail "testing.mdc missing pest wrapper"
! grep -q 'docker exec olie-api-main' "$API/.cursor/rules/testing.mdc" \
    || fail "testing.mdc still execs olie-api-main"

flag="$(git -C "$API" ls-files -v CLAUDE.md)"
[[ "$flag" == S* ]] || fail "CLAUDE.md not skip-worktree ($flag)"

status="$(git -C "$API" status --porcelain CLAUDE.md)"
[ -z "$status" ] || fail "skip-worktree CLAUDE.md still dirty: $status"

python3 "$PATCH" "$API" >/dev/null
grep -q 'hc-olie-dop-1291-app-1' "$API/CLAUDE.md" || fail "idempotent patch lost container"

python3 "$PATCH" "$API" --restore >/dev/null
grep -q 'docker exec olie-api-main' "$API/CLAUDE.md" || fail "restore did not bring back olie-api-main"
flag="$(git -C "$API" ls-files -v CLAUDE.md)"
[[ "$flag" == H* ]] || fail "restore left skip-worktree ($flag)"

# Fora do host-card: no-op.
mkdir -p "$TMP/plain"
cp "$API/CLAUDE.md" "$TMP/plain/CLAUDE.md"
python3 "$PATCH" "$TMP/plain" >/dev/null
grep -q 'docker exec olie-api-main' "$TMP/plain/CLAUDE.md" || fail "plain path was patched"

echo "OK host-card-patch-api-runtime-docs_test"
