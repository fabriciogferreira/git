#!/usr/bin/env bash
# Garante coalesce lowercase→UPPER do Card Spec (skills vs dump).
# Problema: tv-16/ só com media e TV-16/ com dump → agente para em Spec incompleto.
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=host-card.sh
. "$ROOT/lib/host-card.sh"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

cards="$TMP/televisao/cards"
mkdir -p "$cards/tv-16" "$cards/TV-16"
printf 'dump\n' >"$cards/TV-16/project.md"
printf 'old media\n' >"$cards/tv-16/01a13562-media.md"
printf 'also\n' >"$cards/tv-16/extra.md"

workvm_host_card_coalesce_card_spec_case "$cards" "tv-16"

[ -f "$cards/TV-16/project.md" ]
[ -f "$cards/TV-16/01a13562-media.md" ]
[ -f "$cards/TV-16/extra.md" ]
[ ! -d "$cards/tv-16" ]

# Idempotent when only UPPER exists
workvm_host_card_coalesce_card_spec_case "$cards" "TV-16"
[ -f "$cards/TV-16/project.md" ]

# resolve prefers UPPER dump over lowercase empty-of-spec
mkdir -p "$cards/tv-201"
printf 'media only\n' >"$cards/tv-201/x.md"
mkdir -p "$cards/TV-201"
printf 'ok\n' >"$cards/TV-201/project.md"
resolved="$(workvm_host_card_resolve_spec_dir "tv-201" "$cards")"
[ "$resolved" = "$cards/TV-201" ]

printf 'host_card_spec_case_test: ok\n'
