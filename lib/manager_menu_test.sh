#!/bin/sh
# Opbed (sem cards) não mostra Prepare / Card Spec / Expand Repos.
set -eu

ROOT=$(CDPATH= cd "$(dirname "$0")/.." && pwd)
# shellcheck source=manager-projects.sh
. "$ROOT/lib/manager-projects.sh"

TMP=$(mktemp)
trap 'rm -f "$TMP"' EXIT

manager_write_main_menu "$TMP" "opbed"
grep -qx 'Gap' "$TMP"
grep -qx 'Finalize' "$TMP"
if grep -qx 'Prepare' "$TMP"; then
    printf 'Prepare não deve aparecer no menu Opbed\n' >&2
    exit 1
fi
if grep -qx 'Card Spec' "$TMP"; then
    printf 'Card Spec não deve aparecer no menu Opbed\n' >&2
    exit 1
fi

manager_write_main_menu "$TMP" "olie"
grep -qx 'Prepare' "$TMP"
grep -qx 'Card Spec' "$TMP"

manager_write_main_menu "$TMP" ""
grep -qx 'Prepare' "$TMP"

printf 'OK\n'
