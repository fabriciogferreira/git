#!/usr/bin/env bash
# Shared-clone cards must hide meta-clone .cursor/rules/*.mdc from Cursor discovery.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
# shellcheck source=host-card.sh
source "$ROOT/lib/host-card.sh"
# shellcheck source=common.sh
source "$ROOT/lib/common.sh"

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT

mkdir -p "${tmp}/worktree/git/.cursor/rules" "${tmp}/worktree/git/.git"
printf '%s\n' '{"project":"locav","code":"LCV-0"}' >"${tmp}/meta.json"
git -C "${tmp}/worktree/git" init -q
git -C "${tmp}/worktree/git" config user.email t@t
git -C "${tmp}/worktree/git" config user.name t

cat >"${tmp}/worktree/git/.cursor/rules/demo.mdc" <<'EOF'
---
description: demo heavy rule
alwaysApply: true
---

# Demo body that must not stay discoverable
EOF
git -C "${tmp}/worktree/git" add .cursor/rules/demo.mdc
git -C "${tmp}/worktree/git" commit -qm demo

workvm_host_card_silence_meta_clone_always_apply "$tmp" locav
test ! -f "${tmp}/worktree/git/.cursor/rules/demo.mdc"
test -f "${tmp}/worktree/git/.cursor/rules.hostcard-hidden/demo.mdc"
grep -q 'Demo body' "${tmp}/worktree/git/.cursor/rules.hostcard-hidden/demo.mdc"

# Olie must not hide
cat >"${tmp}/worktree/git/.cursor/rules/olie.mdc" <<'EOF'
---
description: olie keep
alwaysApply: true
---

# Olie keep body
EOF
git -C "${tmp}/worktree/git" add .cursor/rules/olie.mdc
git -C "${tmp}/worktree/git" commit -qm olie
workvm_host_card_silence_meta_clone_always_apply "$tmp" olie
test -f "${tmp}/worktree/git/.cursor/rules/olie.mdc"
grep -q 'Olie keep body' "${tmp}/worktree/git/.cursor/rules/olie.mdc"

echo "ok host_card_meta_rules_dedupe_test"
