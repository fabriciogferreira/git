#!/usr/bin/env bash
# Locav/Televisão clone product repos per card; switching one card does not move another.
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=host-card.sh
. "$ROOT/lib/host-card.sh"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
export GIT_ROOT="$TMP/git"
export WORKVM_HOST_CARD_ROOT="$TMP/host-cards"

init_repo() {
    local path="$1"
    mkdir -p "$path"
    git -C "$path" init -q -b preview
    git -C "$path" config user.email "card@example.test"
    git -C "$path" config user.name "Card"
    printf 'base\n' >"$path/README"
    git -C "$path" add README
    git -C "$path" commit -q -m "base"
}

for repo in LocavApi locav-front; do
    init_repo "$GIT_ROOT/locav/$repo"
    git -C "$GIT_ROOT/locav/$repo" checkout -q -b feature/DL-235-a
    git -C "$GIT_ROOT/locav/$repo" checkout -q -b feature/DL-102-b
    git -C "$GIT_ROOT/locav/$repo" checkout -q preview
done

dir_a="$(workvm_host_card_dir locav "$(workvm_host_card_id locav DL-235)")"
dir_b="$(workvm_host_card_dir locav "$(workvm_host_card_id locav DL-102)")"
workvm_host_card_prepare_product_isolation locav "$dir_a" DL-235
workvm_host_card_prepare_product_isolation locav "$dir_b" DL-102

[[ "$(git -C "$dir_a/worktree/LocavApi" branch --show-current)" == "feature/DL-235-a" ]]
[[ "$(git -C "$dir_b/worktree/LocavApi" branch --show-current)" == "feature/DL-102-b" ]]
[[ "$(git -C "$dir_a/worktree/locav-front" branch --show-current)" == "feature/DL-235-a" ]]
[[ "$(git -C "$dir_b/worktree/locav-front" branch --show-current)" == "feature/DL-102-b" ]]

git -C "$dir_a/worktree/LocavApi" checkout -q preview
[[ "$(git -C "$dir_b/worktree/LocavApi" branch --show-current)" == "feature/DL-102-b" ]]
[[ "$(git -C "$GIT_ROOT/locav/LocavApi" branch --show-current)" == "preview" ]]

echo OK
