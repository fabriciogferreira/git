#!/usr/bin/env bash
# Public DNS slug: same CODE in two projects must not emit duplicate Caddy sites.
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/../.." && pwd)"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fail() {
    echo "FAIL: $*" >&2
    exit 1
}

export WORKVM_HOST_CARD_ROOT="$TMP/host-cards"
mkdir -p \
    "$WORKVM_HOST_CARD_ROOT/olie/olie-tv-274" \
    "$WORKVM_HOST_CARD_ROOT/televisao/televisao-tv-274" \
    "$WORKVM_HOST_CARD_ROOT/proxy"

cat >"$WORKVM_HOST_CARD_ROOT/olie/olie-tv-274/meta.json" <<'EOF'
{
  "project": "olie",
  "code": "TV-274",
  "id": "olie-tv-274",
  "port_base": 26000,
  "created_at": "2026-12-21T22:10:39Z",
  "dns_slug": "tv-274"
}
EOF

cat >"$WORKVM_HOST_CARD_ROOT/televisao/televisao-tv-274/meta.json" <<'EOF'
{
  "project": "televisao",
  "code": "TV-274",
  "id": "televisao-tv-274",
  "port_base": 26400,
  "created_at": "2026-12-22T12:37:37Z",
  "dns_slug": "tv-274"
}
EOF

# shellcheck source=/dev/null
source "$ROOT/lib/host-card.sh"
# shellcheck source=/dev/null
source "$ROOT/lib/host-card-proxy.sh"

oldest="$(workvm_host_card_public_dns_slug olie-tv-274 tv-274)"
newer="$(workvm_host_card_public_dns_slug televisao-tv-274 tv-274)"
[ "$oldest" = "tv-274" ] || fail "oldest should keep short slug, got $oldest"
[ "$newer" = "televisao-tv-274" ] || fail "newer collider should use card id, got $newer"

caddy="$(workvm_host_card_proxy_write_caddyfile)"
[ -f "$caddy" ] || fail "Caddyfile missing"

grep -q 'http://api.tv-274.olie.localhost' "$caddy" \
    || fail "oldest card lost api.tv-274"
grep -q 'http://api.televisao-tv-274.olie.localhost' "$caddy" \
    || fail "newer card missing api.televisao-tv-274"
grep -q 'reverse_proxy 127.0.0.1:26000' "$caddy" \
    || fail "olie ports missing"
grep -q 'reverse_proxy 127.0.0.1:26400' "$caddy" \
    || fail "televisao ports missing"

api_tv274="$(grep -c '^http://api.tv-274.olie.localhost' "$caddy" || true)"
[ "$api_tv274" = "1" ] || fail "duplicate api.tv-274 sites: $api_tv274"

workvm_host_card_proxy_assert_caddyfile_unique_sites "$caddy" \
    || fail "unique-site assert rejected generated Caddyfile"

# Unique slug cards keep the short label.
mkdir -p "$WORKVM_HOST_CARD_ROOT/olie/olie-tv-281"
cat >"$WORKVM_HOST_CARD_ROOT/olie/olie-tv-281/meta.json" <<'EOF'
{
  "project": "olie",
  "code": "TV-281",
  "id": "olie-tv-281",
  "port_base": 22800,
  "created_at": "2026-12-20T00:00:00Z",
  "dns_slug": "tv-281"
}
EOF
only="$(workvm_host_card_public_dns_slug olie-tv-281 tv-281)"
[ "$only" = "tv-281" ] || fail "unique card should keep short slug, got $only"

echo "OK host_card_public_dns_test"
