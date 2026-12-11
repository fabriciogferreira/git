#!/bin/sh
# Close depois do destroy ainda acha actions/ no checkout vivo.
set -eu

ROOT=$(CDPATH= cd "$(dirname "$0")/.." && pwd)
# shellcheck source=manager-context.sh
. "$ROOT/lib/manager-context.sh"

TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

mkdir -p "$TMP/card/actions" "$TMP/live/actions"
printf '#!/bin/sh\n' >"$TMP/card/actions/close.sh"
printf '#!/bin/sh\n' >"$TMP/live/actions/close.sh"

got=$(manager_action_root "$TMP/card")
[ "$got" = "$TMP/card" ]

rm -rf "$TMP/card"
GIT_ROOT="$TMP/live" got=$(manager_action_root "$TMP/card")
[ "$got" = "$TMP/live" ]

mkdir -p "$TMP/card/actions"
printf '#!/bin/sh\n' >"$TMP/card/actions/close.sh"
GIT_ROOT="$TMP/live" got=$(manager_action_root "$TMP/card")
[ "$got" = "$TMP/card" ]

printf 'OK\n'
