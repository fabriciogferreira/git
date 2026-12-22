#!/usr/bin/env bash
# Ensure must put a card suite on the product branch even when that branch
# does not exist yet, including a dirty working tree left on main.
set -euo pipefail

ROOT="$(CDPATH= cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=private_test_repos.sh
. "$ROOT/lib/private_test_repos.sh"

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

origin="$TMP/fabriciogferreira/olie-fronts-tests.git"
clone="$TMP/olie-front-tests"
mkdir -p "$(dirname "$origin")"
git init -q --bare "$origin"
work="$TMP/seed"
git init -q -b main "$work"
git -C "$work" config user.email "hc@example.test"
git -C "$work" config user.name "HC"
printf 'base\n' >"$work/README"
git -C "$work" add README
git -C "$work" commit -q -m "base"
git -C "$work" remote add origin "$origin"
git -C "$work" push -q origin main

git clone -q --branch main "$origin" "$clone"

# Clean clone, no remote card branch → create local card branch from main.
workvm_ensure_private_test_clone "$clone" "fabriciogferreira/olie-fronts-tests" "bugfix/OS-575-prevent-form-text-loss"
[ "$(git -C "$clone" branch --show-current)" = "bugfix/OS-575-prevent-form-text-loss" ]

git -C "$clone" checkout -q main
printf 'reviewer\n' >>"$clone/README"
# Dirty on main → still move onto the card branch and keep the edit.
workvm_ensure_private_test_clone "$clone" "fabriciogferreira/olie-fronts-tests" "bugfix/OS-575-prevent-form-text-loss"
[ "$(git -C "$clone" branch --show-current)" = "bugfix/OS-575-prevent-form-text-loss" ]
grep -q reviewer "$clone/README"
[ -n "$(git -C "$clone" status --porcelain)" ]
