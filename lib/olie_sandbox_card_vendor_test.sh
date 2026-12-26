#!/usr/bin/env bash
# Host-card mut/cov sandboxes must bind the card vendor, not develop.
# Develop Spatie 7 vs card lock 6 made packed Mutation/Coverage 500 (DOP-1291).
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/.." && pwd)"

fail() {
    echo "FAIL: $*" >&2
    exit 1
}

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

export WORKVM_HOST_CARD_ROOT="$TMP/host-cards"
export GIT_ROOT="$TMP/git"

# Stubs expected by olie/sandbox/project.sh when sourced outside workvm-sandbox.
workvm_sandbox_git_root() { printf '%s\n' "$GIT_ROOT"; }
workvm_sandbox_meta_repo() { printf '%s\n' "$ROOT"; }
workvm_sandbox_log() { printf 'workvm-sandbox: %s\n' "$*" >&2; }

# shellcheck source=../olie/sandbox/project.sh
. "$ROOT/olie/sandbox/project.sh"

mkdir -p \
    "$GIT_ROOT/olie/api-main/vendor" \
    "$WORKVM_HOST_CARD_ROOT/olie/olie-dop-0/vendor" \
    "$WORKVM_HOST_CARD_ROOT/olie/olie-dop-1"

printf '<?php\n' >"$GIT_ROOT/olie/api-main/vendor/autoload.php"
printf 'from-base\n' >"$GIT_ROOT/olie/api-main/vendor/marker"
printf '<?php\n' >"$WORKVM_HOST_CARD_ROOT/olie/olie-dop-0/vendor/autoload.php"
printf 'from-card\n' >"$WORKVM_HOST_CARD_ROOT/olie/olie-dop-0/vendor/marker"
printf '{"api_vendor":"%s"}\n' "$WORKVM_HOST_CARD_ROOT/olie/olie-dop-0/vendor" \
    >"$WORKVM_HOST_CARD_ROOT/olie/olie-dop-0/meta.json"
printf '{"api_vendor":"%s"}\n' "$WORKVM_HOST_CARD_ROOT/olie/olie-dop-1/vendor" \
    >"$WORKVM_HOST_CARD_ROOT/olie/olie-dop-1/meta.json"

got="$(workvm_sandbox_olie_api_vendor mut-dop-0-0)"
[ "$got" = "$WORKVM_HOST_CARD_ROOT/olie/olie-dop-0/vendor" ] \
    || fail "mut pool should use card vendor, got $got"

got="$(workvm_sandbox_olie_api_vendor cov-dop-0-0)"
[ "$got" = "$WORKVM_HOST_CARD_ROOT/olie/olie-dop-0/vendor" ] \
    || fail "cov pool should use card vendor, got $got"

got="$(workvm_sandbox_olie_api_vendor review-abc)"
[ "$got" = "$GIT_ROOT/olie/api-main/vendor" ] \
    || fail "non host-card sandbox should use base vendor, got $got"

if workvm_sandbox_olie_api_vendor mut-dop-1-0 >/dev/null 2>"$TMP/err"; then
    fail "card without vendor must abort create"
fi
grep -q 'vendor do card ausente' "$TMP/err" \
    || fail "missing card vendor should log ensure hint: $(cat "$TMP/err")"

printf 'olie_sandbox_card_vendor_test: ok\n'
