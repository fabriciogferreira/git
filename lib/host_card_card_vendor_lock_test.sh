#!/usr/bin/env bash
# Card vendor stamp follows the card worktree composer.lock, not develop.
# Copying ~/git/olie/api-main/vendor after develop bumped intervention/image
# made artisan fail on cards whose lock still pins 2.7 (DOP-1140).
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=host-card.sh
. "$ROOT/lib/host-card.sh"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
export WORKVM_HOST_CARD_ROOT="$TMP/host-cards"
mkdir -p "$WORKVM_HOST_CARD_ROOT"

src_api="$TMP/base-api"
card_api="$TMP/card-api"
src_vendor="$TMP/base-vendor"
dst_vendor="$WORKVM_HOST_CARD_ROOT/olie/card-vendor"

mkdir -p "$src_api" "$card_api" "$src_vendor" "$dst_vendor"
printf '{"lock":"base"}\n' >"$src_api/composer.lock"
printf '{"lock":"card"}\n' >"$card_api/composer.lock"
printf 'base-autoload\n' >"$src_vendor/autoload.php"
base_sha="$(workvm_host_card_composer_lock_sha "$src_api")"
card_sha="$(workvm_host_card_composer_lock_sha "$card_api")"
printf '%s\n' "$base_sha" >"$src_vendor/.workvm-lock-sha"

# Stale card vendor stamped with the develop lock (the DOP-1140 failure).
printf 'develop-autoload\n' >"$dst_vendor/autoload.php"
printf '%s\n' "$base_sha" >"$dst_vendor/.workvm-lock-sha"

if workvm_host_card_assert_card_vendor_matches_lock "$card_api" "$dst_vendor"; then
    printf 'assert accepted vendor stamped with develop lock\n' >&2
    exit 1
fi

# Divergent locks must install from the card lock, not copy develop vendor.
workvm_host_card_composer_install_card_vendor() {
    local api="$1"
    local vendor="$2"
    printf 'installed-from:%s\n' "$api" >"$vendor/autoload.php"
    workvm_host_card_composer_lock_sha "$api" >"$vendor/.workvm-lock-sha"
}

workvm_host_card_sync_card_vendor "$src_api" "$src_vendor" "$dst_vendor" "$card_api"
grep -q "installed-from:$card_api" "$dst_vendor/autoload.php"
[ "$(cat "$dst_vendor/.workvm-lock-sha")" = "$card_sha" ]
workvm_host_card_assert_card_vendor_matches_lock "$card_api" "$dst_vendor"

# Matching locks still copy the base vendor.
printf '{"lock":"same"}\n' >"$src_api/composer.lock"
printf '{"lock":"same"}\n' >"$card_api/composer.lock"
same_sha="$(workvm_host_card_composer_lock_sha "$src_api")"
printf 'base-autoload\n' >"$src_vendor/autoload.php"
printf '%s\n' "$same_sha" >"$src_vendor/.workvm-lock-sha"
rm -rf "$dst_vendor"
mkdir -p "$dst_vendor"
printf 'stale\n' >"$dst_vendor/autoload.php"
printf 'old\n' >"$dst_vendor/.workvm-lock-sha"

workvm_host_card_sync_card_vendor "$src_api" "$src_vendor" "$dst_vendor" "$card_api"
grep -q 'base-autoload' "$dst_vendor/autoload.php"
[ "$(cat "$dst_vendor/.workvm-lock-sha")" = "$same_sha" ]

# Matching stamp on the card lock is a no-op (does not recopy).
printf 'keep-me\n' >"$dst_vendor/marker"
workvm_host_card_sync_card_vendor "$src_api" "$src_vendor" "$dst_vendor" "$card_api"
grep -q 'keep-me' "$dst_vendor/marker"

grep -q 'workvm_host_card_composer_lock_sha "$wt_api"' "$ROOT/lib/host-card.sh" \
    || grep -q 'sync_card_vendor "$src_api"' "$ROOT/lib/host-card.sh"
grep -q 'workvm_host_card_assert_card_vendor_matches_lock' "$ROOT/bin/workvm-host-card-pest"

printf 'OK\n'
