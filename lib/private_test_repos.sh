# Clone pessoal das suítes privadas (Playwright + Vitest). Não versionar no meta.
# Policy: televisao/prompts/workflow-policy/private-test-repos.md
#         olie/prompts/workflow-policy/private-test-repos.md

workvm_private_test_suite_map() {
    # stdout: dest_basename github_slug
    local project="$1"
    case "$project" in
        televisao)
            printf '%s\n' \
                "televisao-front-e2e fabriciogferreira/televisao-front-tests" \
                "televisao-meet-front-e2e fabriciogferreira/televisao-meet-front-tests"
            ;;
        olie)
            printf '%s\n' "olie-front-tests fabriciogferreira/olie-fronts-tests"
            ;;
    esac
}

workvm_private_test_clone_url() {
    printf 'https://github.com/%s.git\n' "$1"
}

# Clone or refresh dest from slug. Does not clobber a dirty working tree.
# $1=dest $2=github slug (owner/name) $3=optional branch hint
workvm_ensure_private_test_clone() {
    local dest="$1"
    local slug="$2"
    local branch_hint="${3:-}"
    local url current remote

    url="$(workvm_private_test_clone_url "$slug")"
    mkdir -p "$(dirname "$dest")"

    if [ -d "$dest" ] && [ ! -e "${dest}/.git" ]; then
        # Leftover versioned tree (or empty dir) — replace with the private clone.
        if [ -n "$(ls -A "$dest" 2>/dev/null || true)" ]; then
            local bak="${dest}.legacy-meta.$$"
            mv "$dest" "$bak"
            printf 'workvm: moved leftover suite tree %s → %s\n' "$dest" "$bak" >&2
        else
            rmdir "$dest" 2>/dev/null || true
        fi
    fi

    if [ ! -d "${dest}/.git" ]; then
        if command -v gh >/dev/null 2>&1 && gh auth status >/dev/null 2>&1; then
            gh repo clone "$slug" "$dest" -- --branch main
        else
            git clone --branch main "$url" "$dest"
        fi
    fi

    remote="$(git -C "$dest" remote get-url origin 2>/dev/null || true)"
    case "$remote" in
        *"${slug}"*) ;;
        *)
            printf 'workvm: %s origin is %s (expected %s)\n' "$dest" "$remote" "$slug" >&2
            return 1
            ;;
    esac

    current="$(git -C "$dest" branch --show-current 2>/dev/null || true)"

    # Dirty work must follow the card branch. Leaving it on main makes
    # Finalize skip the suite (checkout != card branch) and still pass.
    if [ -n "$(git -C "$dest" status --porcelain 2>/dev/null)" ]; then
        if [ -n "$branch_hint" ] && [ "$current" != "$branch_hint" ]; then
            git -C "$dest" checkout -B "$branch_hint" >/dev/null 2>&1 || true
        fi
        return 0
    fi

    git -C "$dest" fetch --quiet origin || true
    current="$(git -C "$dest" branch --show-current 2>/dev/null || true)"

    if [ -n "$branch_hint" ] && git -C "$dest" show-ref --verify --quiet "refs/remotes/origin/${branch_hint}"; then
        if [ "$current" != "$branch_hint" ]; then
            git -C "$dest" checkout -B "$branch_hint" "origin/${branch_hint}"
        else
            git -C "$dest" merge --ff-only "origin/${branch_hint}" >/dev/null 2>&1 || true
        fi
        return 0
    fi

    if [ -n "$branch_hint" ] && git -C "$dest" show-ref --verify --quiet "refs/heads/${branch_hint}"; then
        if [ "$current" != "$branch_hint" ]; then
            git -C "$dest" checkout "$branch_hint"
        fi
        return 0
    fi

    # No suite branch yet: create the card branch from main instead of
    # staying on main (reviewer specs would otherwise never be committed).
    if [ -n "$branch_hint" ]; then
        if git -C "$dest" show-ref --verify --quiet "refs/remotes/origin/main"; then
            if [ "$current" != "main" ]; then
                git -C "$dest" checkout -B main origin/main
            else
                git -C "$dest" merge --ff-only origin/main >/dev/null 2>&1 || true
            fi
        fi
        git -C "$dest" checkout -B "$branch_hint"
        return 0
    fi

    if git -C "$dest" show-ref --verify --quiet "refs/remotes/origin/main"; then
        if [ "$current" != "main" ]; then
            git -C "$dest" checkout -B main origin/main
        else
            git -C "$dest" merge --ff-only origin/main >/dev/null 2>&1 || true
        fi
    fi
}

# Product card branch, when a shared clone already has it.
workvm_private_test_card_branch() {
    local project="$1"
    local code="$2"
    local git_root repo branch
    git_root="${GIT_ROOT:-$HOME/git}"
    case "$project" in
        televisao)
            for repo in televisao-front televisao-api televisao-meet-front; do
                if [ -d "${git_root}/televisao/${repo}/.git" ] || [ -f "${git_root}/televisao/${repo}/.git" ]; then
                    branch="$(git -C "${git_root}/televisao/${repo}" branch --show-current 2>/dev/null || true)"
                    case "$branch" in
                        *"${code}"*|*"$(printf '%s' "$code" | tr '[:upper:]' '[:lower:]')"*)
                            printf '%s\n' "$branch"
                            return 0
                            ;;
                    esac
                fi
            done
            ;;
        olie)
            for repo in olie-fronts api-main; do
                if [ -d "${git_root}/olie/${repo}/.git" ] || [ -f "${git_root}/olie/${repo}/.git" ]; then
                    branch="$(git -C "${git_root}/olie/${repo}" branch --show-current 2>/dev/null || true)"
                    case "$branch" in
                        *"${code}"*)
                            printf '%s\n' "$branch"
                            return 0
                            ;;
                    esac
                fi
            done
            ;;
    esac
    return 1
}

# Ensure every private suite for $project under $parent (e.g. …/televisao).
workvm_ensure_project_private_test_clones() {
    local project="$1"
    local parent="$2"
    local branch_hint="${3:-}"
    local line dest slug

    while IFS= read -r line; do
        [ -n "$line" ] || continue
        dest="${parent}/${line%% *}"
        slug="${line#* }"
        workvm_ensure_private_test_clone "$dest" "$slug" "$branch_hint" || return 1
    done < <(workvm_private_test_suite_map "$project")
}
