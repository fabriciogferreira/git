#!/usr/bin/env bash
# Clone compartilhado sem branch do card volta para preview; com branch do card, fica nela.
# Locav também lê o PR do Card Spec quando o nome da branch não contém o código.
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

# Locav: clone ao vivo; branch do PR pode não conter o código do card.
export WORKVM_HOST_CARD_ROOT="$TMP/host-cards"
for repo in LocavApi locav-front; do
    init_repo "$GIT_ROOT/locav/$repo"
done
git -C "$GIT_ROOT/locav/LocavApi" checkout -q -b feature/DL-102-locav-cards
git -C "$GIT_ROOT/locav/LocavApi" checkout -q -b feature/LCV-39-relatorio-vencimentos
git -C "$GIT_ROOT/locav/LocavApi" checkout -q feature/DL-102-locav-cards
git -C "$GIT_ROOT/locav/locav-front" checkout -q -b feature/LCV-39-relatorio-vencimentos
git -C "$GIT_ROOT/locav/locav-front" checkout -q preview

spec="$GIT_ROOT/locav/cards/LCV-38"
mkdir -p "$spec"
cat >"$spec/media.md" <<'EOF'
Campo <b>Pull Request (back)</b> alterada de <s>https://github.com/enterscience/LocavFront/pull/326</s> para <b>https://github.com/enterscience/LocavApi/pull/226</b>.
Campo <b>Pull Request (front)</b> alterada de <s>https://github.com/enterscience/LocavApi/pull/222</s> para <b>https://github.com/enterscience/LocavFront/pull/330</b>.
EOF
cat >"$spec/prs.md" <<'EOF'
## enterscience/LocavApi#226

- branch: `feature/LCV-39-relatorio-vencimentos`

## enterscience/LocavFront#330

- branch: `feature/LCV-39-relatorio-vencimentos`
EOF

workvm_host_card_align_shared_branches locav LCV-38

[[ "$(git -C "$GIT_ROOT/locav/LocavApi" branch --show-current)" == "feature/LCV-39-relatorio-vencimentos" ]]
[[ "$(git -C "$GIT_ROOT/locav/locav-front" branch --show-current)" == "feature/LCV-39-relatorio-vencimentos" ]]

# Sem código no branch e sem Card Spec → preview.
rm -rf "$spec"
git -C "$GIT_ROOT/locav/LocavApi" checkout -q feature/DL-102-locav-cards
workvm_host_card_align_shared_branches locav LCV-38
[[ "$(git -C "$GIT_ROOT/locav/LocavApi" branch --show-current)" == "preview" ]]
[[ "$(git -C "$GIT_ROOT/locav/locav-front" branch --show-current)" == "preview" ]]

echo OK
