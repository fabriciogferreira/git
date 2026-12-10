#!/usr/bin/env bash
# Clone Televisão sem branch do card volta para preview; com branch do card, fica nela.
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=host-card.sh
. "$ROOT/lib/host-card.sh"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
export GIT_ROOT="$TMP/git"

init_repo() {
    local path="$1"
    mkdir -p "$path"
    git -C "$path" init -q -b preview
    git -C "$path" config user.email "tv@example.test"
    git -C "$path" config user.name "TV"
    printf 'base\n' >"$path/README"
    git -C "$path" add README
    git -C "$path" commit -q -m "base"
}

for repo in televisao-api televisao-front televisao-meet-front televisao-meet-core; do
    init_repo "$GIT_ROOT/televisao/$repo"
done

git -C "$GIT_ROOT/televisao/televisao-api" checkout -q -b feature/tv-41-support-chat
git -C "$GIT_ROOT/televisao/televisao-meet-front" checkout -q -b refactor/TV-289-replace-image
printf 'dirty\n' >"$GIT_ROOT/televisao/televisao-meet-front/README"

workvm_host_card_align_shared_branches televisao TV-41

[[ "$(git -C "$GIT_ROOT/televisao/televisao-api" branch --show-current)" == "feature/tv-41-support-chat" ]]
[[ "$(git -C "$GIT_ROOT/televisao/televisao-meet-front" branch --show-current)" == "preview" ]]
[[ "$(git -C "$GIT_ROOT/televisao/televisao-meet-core" branch --show-current)" == "preview" ]]
[[ -z "$(git -C "$GIT_ROOT/televisao/televisao-meet-front" status --porcelain)" ]]
git -C "$GIT_ROOT/televisao/televisao-meet-front" stash list | grep -q "before preview"

echo OK
