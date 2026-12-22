#!/usr/bin/env bash
# Card vendor must follow the card composer.lock, not the live base lock.
# develop image 4.4.4 copied onto a 2.7.2 branch broke Laravel boot (DOP-1140).
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=host-card.sh
. "$ROOT/lib/host-card.sh"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
export WORKVM_HOST_CARD_ROOT="$TMP/host-cards"

SRC="$TMP/api-main"
CARD_API="$TMP/card-api"
DST="$TMP/host-cards/olie/olie-dop-0/vendor"
OTHER="$TMP/host-cards/olie/olie-dop-1/vendor"

mkdir -p "$SRC/vendor" "$CARD_API" "$DST" "$OTHER" "$CARD_API/bootstrap/cache"

printf 'base-lock\n' >"$SRC/composer.lock"
printf 'card-lock\n' >"$CARD_API/composer.lock"
base_sha="$(workvm_host_card_composer_lock_sha "$SRC")"
card_sha="$(workvm_host_card_composer_lock_sha "$CARD_API")"
[ "$base_sha" != "$card_sha" ]

printf '<?php\n' >"$SRC/vendor/autoload.php"
printf 'from-base\n' >"$SRC/vendor/marker"
printf '%s\n' "$base_sha" >"$SRC/vendor/.workvm-lock-sha"

# Stale card vendor copied from develop.
printf '<?php\n' >"$DST/autoload.php"
printf 'from-base\n' >"$DST/marker"
printf '%s\n' "$base_sha" >"$DST/.workvm-lock-sha"
printf 'stale-packages\n' >"$CARD_API/bootstrap/cache/packages.php"
printf 'stale-services\n' >"$CARD_API/bootstrap/cache/services.php"

# Sibling card already has the old lock vendor.
printf '<?php\n' >"$OTHER/autoload.php"
printf 'from-card-lock\n' >"$OTHER/marker"
printf '%s\n' "$card_sha" >"$OTHER/.workvm-lock-sha"

dst_inode="$(stat -c '%i' "$DST")"
workvm_host_card_ensure_olie_card_vendor "$SRC" "$CARD_API" "$DST"

[ "$(cat "$DST/marker")" = "from-card-lock" ]
[ "$(cat "$DST/.workvm-lock-sha")" = "$card_sha" ]
# Bind mount do compose aponta para este diretório; o inode tem de sobreviver.
[ "$(stat -c '%i' "$DST")" = "$dst_inode" ]
[ ! -f "$CARD_API/bootstrap/cache/packages.php" ]
[ ! -f "$CARD_API/bootstrap/cache/services.php" ]
[ -f "$(workvm_host_card_vendor_cache_dir "$card_sha")/autoload.php" ]

# Same lock as base: copy base vendor, keep matching stamp.
printf 'base-lock\n' >"$CARD_API/composer.lock"
workvm_host_card_ensure_olie_card_vendor "$SRC" "$CARD_API" "$DST"
[ "$(cat "$DST/marker")" = "from-base" ]
[ "$(cat "$DST/.workvm-lock-sha")" = "$base_sha" ]

printf 'host_card_olie_card_vendor_test: ok\n'
