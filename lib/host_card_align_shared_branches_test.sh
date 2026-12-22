#!/usr/bin/env bash
# Card product clones: no card branch → preview; card branch stays. Live bases stay put.
# Locav also reads the PR branch from Card Spec when the name omits the card code.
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

TV_DIR="$(workvm_host_card_dir televisao "$(workvm_host_card_id televisao TV-41)")"
[[ "$(git -C "$TV_DIR/worktree/televisao-api" branch --show-current)" == "feature/tv-41-support-chat" ]]
[[ "$(git -C "$TV_DIR/worktree/televisao-meet-front" branch --show-current)" == "preview" ]]
[[ "$(git -C "$TV_DIR/worktree/televisao-meet-core" branch --show-current)" == "preview" ]]
[[ -z "$(git -C "$TV_DIR/worktree/televisao-meet-front" status --porcelain)" ]]
# Live login clones are not the card checkout.
[[ "$(git -C "$GIT_ROOT/televisao/televisao-api" branch --show-current)" == "feature/tv-41-support-chat" ]]
[[ "$(git -C "$GIT_ROOT/televisao/televisao-meet-front" branch --show-current)" == "refactor/TV-289-replace-image" ]]
[[ -n "$(git -C "$GIT_ROOT/televisao/televisao-meet-front" status --porcelain)" ]]

# Locav: branch do PR pode não conter o código do card.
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

LCV_DIR="$(workvm_host_card_dir locav "$(workvm_host_card_id locav LCV-38)")"
[[ "$(git -C "$LCV_DIR/worktree/LocavApi" branch --show-current)" == "feature/LCV-39-relatorio-vencimentos" ]]
[[ "$(git -C "$LCV_DIR/worktree/locav-front" branch --show-current)" == "feature/LCV-39-relatorio-vencimentos" ]]
[[ "$(git -C "$GIT_ROOT/locav/LocavApi" branch --show-current)" == "feature/DL-102-locav-cards" ]]
[[ "$(git -C "$GIT_ROOT/locav/locav-front" branch --show-current)" == "preview" ]]

# Sem código no branch e sem Card Spec → preview no clone do card.
rm -rf "$spec"
workvm_host_card_align_shared_branches locav LCV-38
[[ "$(git -C "$LCV_DIR/worktree/LocavApi" branch --show-current)" == "preview" ]]
[[ "$(git -C "$LCV_DIR/worktree/locav-front" branch --show-current)" == "preview" ]]
[[ "$(git -C "$GIT_ROOT/locav/LocavApi" branch --show-current)" == "feature/DL-102-locav-cards" ]]

# DL-102: duas branches com o código; o PR atual no Card Spec vence locav-cards.
git -C "$GIT_ROOT/locav/LocavApi" checkout -q -b feature/DL-102-relatorio-contabil-mensal
git -C "$GIT_ROOT/locav/LocavApi" checkout -q feature/DL-102-locav-cards
git -C "$GIT_ROOT/locav/locav-front" checkout -q -b feature/DL-102-relatorio-contabil-mensal
git -C "$GIT_ROOT/locav/locav-front" checkout -q preview

spec="$GIT_ROOT/locav/cards/DL-102"
mkdir -p "$spec"
cat >"$spec/media.md" <<'EOF'
Campo <b>Pull Request (back)</b> alterada de <s>https://github.com/enterscience/LocavFront/pull/326</s> para <b>https://github.com/enterscience/LocavApi/pull/223</b>.
Campo <b>Pull Request (front)</b> alterada de <s>https://github.com/enterscience/LocavApi/pull/222</s> para <b>https://github.com/enterscience/LocavFront/pull/327</b>.
EOF
cat >"$spec/prs.md" <<'EOF'
## enterscience/LocavApi#223

- branch: `feature/DL-102-relatorio-contabil-mensal`

## enterscience/LocavFront#327

- branch: `feature/DL-102-relatorio-contabil-mensal`
EOF

workvm_host_card_align_shared_branches locav DL-102

DL_DIR="$(workvm_host_card_dir locav "$(workvm_host_card_id locav DL-102)")"
[[ "$(git -C "$DL_DIR/worktree/LocavApi" branch --show-current)" == "feature/DL-102-relatorio-contabil-mensal" ]]
[[ "$(git -C "$DL_DIR/worktree/locav-front" branch --show-current)" == "feature/DL-102-relatorio-contabil-mensal" ]]
[[ "$(git -C "$GIT_ROOT/locav/LocavApi" branch --show-current)" == "feature/DL-102-locav-cards" ]]

# Dump do PR sem `branch:` → gh pr view headRefName.
cat >"$spec/prs.md" <<'EOF'
## enterscience/LocavApi#223

_erro ao buscar o PR: gh: HTTP 503_

## enterscience/LocavFront#327

_erro ao buscar o PR: gh: HTTP 503_
EOF
mkdir -p "$TMP/bin"
cat >"$TMP/bin/gh" <<'EOF'
#!/bin/sh
# stub: gh pr view <url> --json headRefName
printf '%s\n' '{"headRefName":"feature/DL-102-relatorio-contabil-mensal"}'
EOF
chmod +x "$TMP/bin/gh"
git -C "$DL_DIR/worktree/LocavApi" checkout -q -B feature/DL-102-locav-cards
git -C "$DL_DIR/worktree/locav-front" checkout -q -B feature/DL-102-locav-cards
PATH="$TMP/bin:$PATH" workvm_host_card_align_shared_branches locav DL-102
[[ "$(git -C "$DL_DIR/worktree/LocavApi" branch --show-current)" == "feature/DL-102-relatorio-contabil-mensal" ]]
[[ "$(git -C "$DL_DIR/worktree/locav-front" branch --show-current)" == "feature/DL-102-relatorio-contabil-mensal" ]]

echo OK
