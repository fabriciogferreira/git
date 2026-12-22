#!/usr/bin/env bash
# Coverage/Mutation must treat untracked *Test.php as dirty so sandbox sync runs.
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=host-card.sh
. "$ROOT/lib/host-card.sh"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

git -C "$TMP" init -q -b preview
git -C "$TMP" config user.email "hc@example.test"
git -C "$TMP" config user.name "HC"
printf 'base\n' >"$TMP/README"
git -C "$TMP" add README
git -C "$TMP" commit -q -m "base"

[ -z "$(workvm_host_card_worktree_dirty "$TMP")" ]

mkdir -p "$TMP/tests/Feature/Reports"
printf '<?php\n' >"$TMP/tests/Feature/Reports/ContractDueReportSupportTest.php"
dirty="$(workvm_host_card_worktree_dirty "$TMP")"
[ -n "$dirty" ]
printf '%s\n' "$dirty" | grep -q 'ContractDueReportSupportTest.php'

# The old skip check hid untracked files and skipped rsync.
[ -z "$(git -C "$TMP" status --porcelain --untracked-files=no)" ]

printf 'cache.bin\n' >"$TMP/.gitignore"
printf 'cache\n' >"$TMP/cache.bin"
git -C "$TMP" add .gitignore
git -C "$TMP" commit -q -m "ignore cache"
# After commit, only the untracked test remains dirty.
dirty="$(workvm_host_card_worktree_dirty "$TMP")"
[ -n "$dirty" ]
printf '%s\n' "$dirty" | grep -q 'ContractDueReportSupportTest.php'
if printf '%s\n' "$dirty" | grep -q 'cache.bin'; then
    printf 'ignored file leaked into dirty porcelain\n' >&2
    exit 1
fi

grep -q 'workvm_host_card_worktree_dirty' "$ROOT/bin/workvm-host-card-coverage"
grep -q 'workvm_host_card_worktree_dirty' "$ROOT/bin/workvm-host-card-mutation"
if grep -n -- '--untracked-files=no' "$ROOT/bin/workvm-host-card-coverage" "$ROOT/bin/workvm-host-card-mutation"; then
    printf 'Coverage/Mutation still ignore untracked files when deciding sync\n' >&2
    exit 1
fi

printf 'OK\n'
