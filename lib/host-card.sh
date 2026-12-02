<<<<<<< HEAD
# Host card unit (no WorkVM): state, workspace, ensure/destroy.
=======
# Host card unit: state, workspace, ensure/destroy (jarvis; no libvirt guest).
>>>>>>> experiment/host-cards-no-vm
# Problema: N cards no jarvis colidem sem id/porta/workspace próprios; a domain
# libvirt fazia isso de graça. Este helper é o contrato mínimo do
# host-cards-no-vm.md até o compose namespaced estar completo por projeto.

<<<<<<< HEAD
=======
# shellcheck source=safe-fs.sh
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/safe-fs.sh"

>>>>>>> experiment/host-cards-no-vm
workvm_host_card_root() {
    printf '%s\n' "${WORKVM_HOST_CARD_ROOT:-${XDG_DATA_HOME:-$HOME/.local/share}/workvm/host-cards}"
}

workvm_host_card_git_root() {
    printf '%s\n' "${GIT_ROOT:-$HOME/git}"
}

workvm_host_card_meta_repo() {
    local here
    here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
    printf '%s\n' "$here"
}

workvm_host_card_log() {
    printf 'workvm-host-card: %s\n' "$*" >&2
}

# Escreve SB_MEM/SB_CPUS no .env do compose e, por padrão, tira cpus/mem_limit
# dos YAMLs do card. Problema: default 1 CPU/1G por serviço fazia Pest disputar
# mal e o MySQL bater no teto enquanto o host ainda tinha folga; host-card deve
# deixar o CFS do kernel ratear. Teto só se WORKVM_HOST_CARD_MEM e/ou
# WORKVM_HOST_CARD_CPUS estiverem setados (ex.: MEM=2g CPUS=2).
# Uso: workvm_host_card_write_resource_env >> partial; depois
# workvm_host_card_apply_compose_limits "$compose_dir".
workvm_host_card_write_resource_env() {
    if [ -n "${WORKVM_HOST_CARD_MEM:-}" ]; then
        printf 'SB_MEM=%s\n' "$WORKVM_HOST_CARD_MEM"
    else
        # placeholders inócuos se algum YAML ainda interpolar
        printf 'SB_MEM=0\n'
    fi
    if [ -n "${WORKVM_HOST_CARD_CPUS:-}" ]; then
        printf 'SB_CPUS=%s\n' "$WORKVM_HOST_CARD_CPUS"
    else
        printf 'SB_CPUS=0\n'
    fi
}

workvm_host_card_apply_compose_limits() {
    local compose_dir="$1"
    local f
    if [ -n "${WORKVM_HOST_CARD_MEM:-}" ] || [ -n "${WORKVM_HOST_CARD_CPUS:-}" ]; then
        workvm_host_card_log "teto de recurso: MEM=${WORKVM_HOST_CARD_MEM:-∅} CPUS=${WORKVM_HOST_CARD_CPUS:-∅}"
        return 0
    fi
    workvm_host_card_log "sem cpus/mem_limit — containers disputam o host"
    for f in "$compose_dir"/compose.yaml "$compose_dir"/compose.*.yml; do
        [ -f "$f" ] || continue
        # remove hard caps do slim/front (mem_limit / cpus)
        sed -i -E '/^[[:space:]]*(mem_limit|cpus):/d' "$f"
    done
}

<<<<<<< HEAD
# Isolamento Olie por card: worktree de cada CLONE_REPOS + meta-repo ~/git,
=======
# Isolamento Olie por card: clone de cada CLONE_REPOS + meta-repo ~/git,
>>>>>>> experiment/host-cards-no-vm
# reflink/copy de vendor e node_modules a partir da base instalada.
# Problema: só api-main isolado + clones shared no workspace era frágil (SCM
# (shared), edição no path errado). Contrato: host-cards-no-vm.md §4.
# Uso: prepare no ensure; remove no destroy (antes do rm -rf do state dir).
<<<<<<< HEAD
# Código do card (ex. DOP-1273) → checkout da branch no worktree (não na base).
=======
# Código do card (ex. DOP-1273) → checkout da branch no clone (não na base).
# Clones (não `git worktree`): ver workvm_host_card_clone_repo.
>>>>>>> experiment/host-cards-no-vm

workvm_host_card_api_src() {
    printf '%s/olie/api-main\n' "$(workvm_host_card_git_root)"
}

# Reflink (btrfs) ou rsync. $1=src dir $2=dst dir (árvore final).
# Skip se dst já tem conteúdo (resume barato).
workvm_host_card_copy_heavy() {
    local src="$1"
    local dst="$2"

    if [ ! -d "$src" ]; then
        return 1
    fi
<<<<<<< HEAD
=======
    workvm_assert_safe_destructive_path "$dst" || return 1
>>>>>>> experiment/host-cards-no-vm
    if [ -d "$dst" ] && [ -n "$(ls -A "$dst" 2>/dev/null || true)" ]; then
        workvm_host_card_log "heavy já existe: $dst"
        return 0
    fi
    mkdir -p "$(dirname "$dst")"
    rm -rf "$dst"
    if cp --reflink=always -a "$src" "$dst" 2>/dev/null; then
        workvm_host_card_log "reflink $src → $dst"
        return 0
    fi
    workvm_host_card_log "rsync $src → $dst"
    mkdir -p "$dst"
    rsync -a "${src}/" "${dst}/" || return 1
}

# Resolve branch cujo nome contém $code (local, senão origin). Exit 1 se não achar.
workvm_host_card_resolve_card_branch() {
    local src="$1"
    local code="$2"
    local ref short

    [ -n "$code" ] || return 1

    while IFS= read -r ref; do
        [ -n "$ref" ] || continue
        if printf '%s' "$ref" | grep -qiF -- "$code"; then
            printf '%s\n' "$ref"
            return 0
        fi
    done < <(git -C "$src" for-each-ref --sort=-committerdate --format='%(refname:short)' refs/heads/)

    while IFS= read -r ref; do
        [ -n "$ref" ] || continue
        case "$ref" in
            origin/HEAD) continue ;;
        esac
        short="${ref#origin/}"
        if printf '%s' "$short" | grep -qiF -- "$code"; then
            printf '%s\n' "$short"
            return 0
        fi
    done < <(git -C "$src" for-each-ref --sort=-committerdate --format='%(refname:short)' refs/remotes/origin/)

    return 1
}

# Compat: nome antigo usado em logs/chamadas.
workvm_host_card_resolve_api_card_branch() {
    workvm_host_card_resolve_card_branch "$@"
}

<<<<<<< HEAD
# Checkout da branch do card num worktree já existente (não mexe na base).
workvm_host_card_checkout_worktree_branch() {
    local wt="$1"
=======
# Checkout da branch do card no clone do card (não mexe na base).
# Ordem: branch local do clone → branch local da base (nunca deu push) → origin/<branch>.
workvm_host_card_checkout_card_branch() {
    local dst="$1"
>>>>>>> experiment/host-cards-no-vm
    local src="$2"
    local code="$3"
    local name branch cur

    [ -n "$code" ] || return 0
<<<<<<< HEAD
    if [ ! -d "$wt" ] || { [ ! -d "${wt}/.git" ] && [ ! -f "${wt}/.git" ]; }; then
        return 0
    fi
    name="$(basename "$wt")"

    git -C "$src" fetch origin --prune --quiet 2>/dev/null \
        || workvm_host_card_log "fetch origin falhou em $name (refs locais)"

    branch="$(workvm_host_card_resolve_card_branch "$src" "$code" || true)"
    if [ -z "$branch" ]; then
        workvm_host_card_log "$name: sem branch com $code — worktree em HEAD"
        return 0
    fi

    cur="$(git -C "$wt" branch --show-current 2>/dev/null || true)"
    if [ "$cur" = "$branch" ]; then
        workvm_host_card_log "$name worktree já em $branch"
        return 0
    fi

    if git -C "$src" show-ref --verify --quiet "refs/heads/${branch}"; then
        workvm_host_card_log "$name worktree → $branch"
        git -C "$wt" -c core.hooksPath=/dev/null checkout "$branch" \
            || workvm_host_card_log "checkout $branch falhou em $name (dirty? branch noutro worktree?)"
    elif git -C "$src" show-ref --verify --quiet "refs/remotes/origin/${branch}"; then
        workvm_host_card_log "$name worktree → $branch (de origin)"
        git -C "$wt" -c core.hooksPath=/dev/null checkout -B "$branch" "origin/${branch}" \
=======
    if [ ! -d "$dst" ] || { [ ! -d "${dst}/.git" ] && [ ! -f "${dst}/.git" ]; }; then
        return 0
    fi
    name="$(basename "$dst")"

    branch="$(workvm_host_card_resolve_card_branch "$src" "$code" || true)"
    if [ -z "$branch" ]; then
        workvm_host_card_log "$name: sem branch com $code — clone em HEAD"
        return 0
    fi

    cur="$(git -C "$dst" branch --show-current 2>/dev/null || true)"
    if [ "$cur" = "$branch" ]; then
        workvm_host_card_log "$name já em $branch"
        return 0
    fi

    if git -C "$dst" show-ref --verify --quiet "refs/heads/${branch}"; then
        workvm_host_card_log "$name → $branch"
        git -C "$dst" checkout "$branch" \
            || workvm_host_card_log "checkout $branch falhou em $name (dirty?)"
    elif git -C "$src" show-ref --verify --quiet "refs/heads/${branch}"; then
        # Branch só local na base (nunca deu push): copia a ref para o clone.
        workvm_host_card_log "$name → $branch (local da base)"
        git -C "$dst" fetch --quiet "$src" "refs/heads/${branch}:refs/heads/${branch}" \
            && git -C "$dst" checkout "$branch" \
            || workvm_host_card_log "checkout $branch falhou em $name"
    elif git -C "$dst" show-ref --verify --quiet "refs/remotes/origin/${branch}"; then
        workvm_host_card_log "$name → $branch (de origin)"
        git -C "$dst" checkout -B "$branch" "origin/${branch}" \
>>>>>>> experiment/host-cards-no-vm
            || workvm_host_card_log "checkout -B $branch falhou em $name"
    else
        workvm_host_card_log "$name: branch $branch sumiu após resolve"
    fi
}

workvm_host_card_checkout_api_card_branch() {
    local dir="$1"
    local code="$2"
<<<<<<< HEAD
    workvm_host_card_checkout_worktree_branch \
        "${dir}/worktree/api-main" "$(workvm_host_card_api_src)" "$code"
}

# Cria (ou retoma) um worktree em $wt a partir da base $src.
# Com $code: tenta a branch do card; se estiver noutro worktree → --detach no tip.
workvm_host_card_add_repo_worktree() {
    local src="$1"
    local wt="$2"
    local code="${3:-}"
    local name branch
    name="$(basename "$wt")"

=======
    git -C "$(workvm_host_card_api_src)" fetch origin --prune --quiet 2>/dev/null || true
    workvm_host_card_checkout_card_branch \
        "${dir}/worktree/api-main" "$(workvm_host_card_api_src)" "$code"
}

# Ajustes que o clone do card não herda da base: `git clone --local` copia só
# refs/heads (vira origin/* no clone) e não o info/exclude nem o origin real.
# origin volta para a URL real (push/pull e refspec do meta funcionam); as
# origin/* da base são copiadas (local, sem rede) para branches só-remotas
# acharem o checkout; info/exclude vem junto (overlay `.cursor` fica fora do status).
workvm_host_card_seal_clone() {
    local src="$1"
    local dst="$2"
    local url

    url="$(git -C "$src" remote get-url origin 2>/dev/null || true)"
    if [ -n "$url" ]; then
        git -C "$dst" remote set-url origin "$url"
    fi
    git -C "$dst" fetch --quiet "$src" "+refs/remotes/origin/*:refs/remotes/origin/*" 2>/dev/null || true
    if [ -f "${src}/.git/info/exclude" ]; then
        cp -f "${src}/.git/info/exclude" "${dst}/.git/info/exclude"
    fi
}

# Clone do repo base $src em $dst para o card (sem `git worktree`).
# Problema: worktree prende cada branch a um único checkout — a base não podia
# estar na branch do card e o fallback --detach escondia isso. `git clone --local`
# copia objetos por hardlink (disco barato) e cada clone tem branch/index próprios.
# Com $code: checkout da branch do card (workvm_host_card_checkout_card_branch).
# Resume: clone (ou worktree legado já criado) é mantido.
workvm_host_card_clone_repo() {
    local src="$1"
    local dst="$2"
    local code="${3:-}"
    local name

    name="$(basename "$dst")"
>>>>>>> experiment/host-cards-no-vm
    if [ ! -d "${src}/.git" ] && [ ! -f "${src}/.git" ]; then
        workvm_host_card_log "base não é git, skip: $src"
        return 1
    fi

<<<<<<< HEAD
    if [ -d "$wt" ] && { [ -d "${wt}/.git" ] || [ -f "${wt}/.git" ]; }; then
        workvm_host_card_log "worktree já existe: $wt"
        if [ -n "$code" ]; then
            workvm_host_card_checkout_worktree_branch "$wt" "$src" "$code"
        fi
        return 0
    fi

    rm -rf "$wt"
    mkdir -p "$(dirname "$wt")"
    branch=""
    if [ -n "$code" ]; then
        git -C "$src" fetch origin --prune --quiet 2>/dev/null || true
        branch="$(workvm_host_card_resolve_card_branch "$src" "$code" || true)"
    fi

    # Hooks do clone podem chamar docker exec olie-api-main (ausente no host).
    if [ -n "$branch" ] && git -C "$src" show-ref --verify --quiet "refs/heads/${branch}"; then
        if git -C "$src" -c core.hooksPath=/dev/null worktree add "$wt" "$branch" 2>/dev/null; then
            workvm_host_card_log "worktree add $name → $branch"
            return 0
        fi
        workvm_host_card_log "worktree add --detach $name @ $branch (branch noutro worktree)"
        git -C "$src" -c core.hooksPath=/dev/null worktree add --detach "$wt" "$branch" || return 1
        return 0
    fi
    if [ -n "$branch" ] && git -C "$src" show-ref --verify --quiet "refs/remotes/origin/${branch}"; then
        if git -C "$src" -c core.hooksPath=/dev/null worktree add -b "$branch" "$wt" "origin/${branch}" 2>/dev/null; then
            workvm_host_card_log "worktree add -b $name → $branch (origin)"
            return 0
        fi
        workvm_host_card_log "worktree add --detach $name @ origin/$branch"
        git -C "$src" -c core.hooksPath=/dev/null worktree add --detach "$wt" "origin/${branch}" || return 1
        return 0
    fi

    workvm_host_card_log "worktree add --detach $name (HEAD)"
    git -C "$src" -c core.hooksPath=/dev/null worktree add --detach "$wt" HEAD || return 1
}

# Meta-repo: sempre --detach (a branch de ~/git fica no clone “ao vivo”).
workvm_host_card_add_meta_worktree() {
=======
    # Refs do origin atualizadas na base ANTES de clonar (o clone copia refs/remotes).
    if [ -n "$code" ]; then
        git -C "$src" fetch origin --prune --quiet 2>/dev/null \
            || workvm_host_card_log "fetch origin falhou em $name (refs locais)"
    fi

    if [ -e "${dst}/.git" ]; then
        workvm_host_card_log "clone já existe: $dst"
        workvm_host_card_checkout_card_branch "$dst" "$src" "$code"
        return 0
    fi
    if [ -e "$dst" ]; then
        workvm_host_card_rm_rf "$dst" || return 1
    fi
    mkdir -p "$(dirname "$dst")"

    if ! git clone --quiet --local -- "$src" "$dst"; then
        workvm_host_card_log "git clone $name falhou (base: $src)"
        return 1
    fi
    workvm_host_card_seal_clone "$src" "$dst"
    workvm_host_card_log "clone $name ← $src"
    workvm_host_card_checkout_card_branch "$dst" "$src" "$code"
}

# Alinha o clone meta do card ao HEAD do ~/git ao vivo (detached).
# Problema: open/ensure em card já criado deixava prompts/sandbox velhos no
# worktree/git (pasta do clone); updates no meta-repo não apareciam na janela do card.
workvm_host_card_sync_meta_clone() {
    local dir="$1"
    local src wt live short card
    src="$(workvm_host_card_meta_repo)"
    wt="${dir}/worktree/git"

    if [ ! -d "$wt" ] || { [ ! -d "${wt}/.git" ] && [ ! -f "${wt}/.git" ]; }; then
        return 0
    fi
    if [ ! -d "${src}/.git" ] && [ ! -f "${src}/.git" ]; then
        return 0
    fi

    live="$(git -C "$src" rev-parse HEAD)" || return 1
    short="$(git -C "$src" log -1 --oneline)"
    card="$(git -C "$wt" rev-parse HEAD 2>/dev/null || true)"
    if [ "$card" = "$live" ]; then
        workvm_host_card_log "meta clone já em $short"
        return 0
    fi
    workvm_host_card_log "meta clone → $short (sync do meta ao vivo)"
    # Objetos do commit vivo entram por fetch local; depois reset: tracked dirty
    # no card some; untracked (rascunho e2e) fica.
    git -C "$wt" fetch --quiet "$src" HEAD || return 1
    git -C "$wt" -c core.hooksPath=/dev/null reset --hard FETCH_HEAD || return 1
}

# Meta-repo: sempre detached no HEAD do ~/git ao vivo (o clone do card não fica
# na branch que o ~/git já usa). Todo host-card (Olie e demais): sem isto, N
# janelas abrem o mesmo ~/git e o SCM/Explorer mostra dirty de outro card.
# Push do card segue por origin (refspec HEAD:<branch-viva>), ver rule meta.
# rm -rf que sobrevive a artefatos root/nobody (Playwright e2e antigo em 0:0).
# Problema: `rm -rf` do usuário falha em test-results/report; open/destroy
# deixavam worktree/git órfão e o próximo clone/worktree morria.
workvm_host_card_rm_rf() {
    local path="$1"
    local parent base

    # Antes de qualquer rm (e do docker root): recusa vazio/$HOME/`/`.
    workvm_assert_safe_destructive_path "$path" || return 1
    [ -e "$path" ] || [ -L "$path" ] || return 0
    if rm -rf "$path" 2>/dev/null; then
        return 0
    fi
    parent="$(cd "$(dirname "$path")" 2>/dev/null && pwd)" || return 1
    base="$(basename "$path")"
    [ -n "$parent" ] && [ -n "$base" ] || return 1
    workvm_assert_safe_destructive_path "$parent/$base" || return 1
    workvm_host_card_log "rm via docker (uid alheio): ${path}"
    docker run --rm \
        -v "${parent}:/rmparent" \
        alpine:3.20 \
        rm -rf "/rmparent/${base}" 2>/dev/null || true
    rm -rf "$path" 2>/dev/null || true
    if [ -e "$path" ] || [ -L "$path" ]; then
        workvm_host_card_log "falha ao remover: ${path}"
        return 1
    fi
    return 0
}

# Clone do meta-repo deste card (detached no HEAD vivo; ver sync_meta_clone).
workvm_host_card_ensure_meta_clone() {
>>>>>>> experiment/host-cards-no-vm
    local dir="$1"
    local src wt
    src="$(workvm_host_card_meta_repo)"
    wt="${dir}/worktree/git"

    if [ ! -d "${src}/.git" ] && [ ! -f "${src}/.git" ]; then
        workvm_host_card_log "meta-repo não é git: $src"
        return 1
    fi
<<<<<<< HEAD
    if [ -d "$wt" ] && { [ -d "${wt}/.git" ] || [ -f "${wt}/.git" ]; }; then
        workvm_host_card_log "meta worktree já existe: $wt"
        return 0
    fi
    rm -rf "$wt"
    mkdir -p "$(dirname "$wt")"
    workvm_host_card_log "worktree add --detach git (meta) @ HEAD"
    git -C "$src" -c core.hooksPath=/dev/null worktree add --detach "$wt" HEAD || return 1
=======
    if [ -e "${wt}/.git" ]; then
        workvm_host_card_sync_meta_clone "$dir" || return 1
        return 0
    fi
    # Dir órfão (sem .git) ou lixo de e2e root — limpar antes do clone.
    if [ -e "$wt" ]; then
        workvm_host_card_rm_rf "$wt" || return 1
    fi
    mkdir -p "$(dirname "$wt")"
    workvm_host_card_log "clone meta (git) @ HEAD"
    git clone --quiet --local -- "$src" "$wt" || return 1
    git -C "$wt" checkout --quiet --detach || return 1
    workvm_host_card_seal_clone "$src" "$wt"
}

# Apaga o clone de um repo do card. Worktree legado (`.git` arquivo, criado antes
# desta mudança) sai do repo base via `worktree remove`; senão fica órfão em
# .git/worktrees da base.
workvm_host_card_remove_repo_dir() {
    local src="$1"
    local wt="$2"

    if [ -f "${wt}/.git" ] && [ -e "${src}/.git" ]; then
        git -C "$src" worktree remove --force "$wt" 2>/dev/null || true
        git -C "$src" worktree prune 2>/dev/null || true
    fi
    workvm_host_card_rm_rf "$wt" || true
}

# Remove o clone do meta-repo deste card (idempotente).
workvm_host_card_remove_meta_clone() {
    local dir="$1"
    local src wt
    src="$(workvm_host_card_meta_repo)"
    wt="${dir}/worktree/git"

    if [ ! -e "$wt" ]; then
        return 0
    fi
    workvm_host_card_log "remove meta clone ${wt}"
    workvm_host_card_remove_repo_dir "$src" "$wt"
}

# Espelha o Card Spec (~/git/<project>/cards/<CODE>) no clone meta do card.
# Problema: notebook/ e *.json são gitignored, então o clone do card não traz a
# spec completa (a janela só via README/project/media). rsync sem --delete.
# Uso: workvm_host_card_mirror_card_spec <project> <CODE> [dir]
workvm_host_card_mirror_card_spec() {
    local project="$1"
    local code="$2"
    local dir="${3:-}"
    local code_u src dst id

    case "$project" in
        olie|locav|televisao) ;;
        *) return 0 ;;
    esac
    [ -n "$code" ] || return 0
    code_u="$(printf '%s' "$code" | tr '[:lower:]' '[:upper:]')"
    src="$(workvm_host_card_git_root)/${project}/cards/${code_u}"
    [ -d "$src" ] || return 0

    if [ -z "$dir" ]; then
        id="$(workvm_host_card_id "$project" "$code_u")"
        dir="$(workvm_host_card_dir "$project" "$id")"
    fi
    [ -d "${dir}/worktree/git" ] || return 0

    dst="${dir}/worktree/git/${project}/cards/${code_u}"
    workvm_assert_safe_destructive_path "$dst" || return 1
    mkdir -p "$dst"
    if ! rsync -a "${src}/" "${dst}/"; then
        workvm_host_card_log "card-spec mirror falhou: $src → $dst"
        return 1
    fi
    workvm_host_card_log "card-spec mirror ${code_u} → ${dst}"
    return 0
}

# Card Spec no open: dump (projeto + Caderno + media) → ~/git/<project>/cards/<CODE>
# e depois o espelho no clone meta do card. Só olie/locav/televisao (têm funil).
# Problema: abrir o card não atualizava a spec; o agente pedia MCP de novo.
# Falha do dump não derruba o open: vira aviso com o exit code e segue com o
# último dump que existir.
workvm_host_card_refresh_card_spec() {
    local project="$1"
    local code="$2"
    local dir="$3"
    local code_u cards_root dump status=0

    case "$project" in
        olie|locav|televisao) ;;
        *) return 0 ;;
    esac
    [ -n "$code" ] || return 0
    code_u="$(printf '%s' "$code" | tr '[:lower:]' '[:upper:]')"
    cards_root="$(workvm_host_card_git_root)/${project}/cards"
    dump="$(workvm_host_card_meta_repo)/bin/workvm-olie-card-dump"

    if [ -f "$dump" ]; then
        workvm_host_card_log "card spec ${code_u} ($project) → dump"
        bash "$dump" --code "$code_u" --project "$project" --cards-root "$cards_root" || status=$?
        if [ "$status" -ne 0 ]; then
            workvm_host_card_log "aviso: card spec dump falhou (exit $status) — abrindo com o último dump; rode Card Spec no manager"
        fi
    else
        workvm_host_card_log "aviso: dump ausente: $dump — card spec não atualizada"
    fi

    workvm_host_card_mirror_card_spec "$project" "$code_u" "$dir" \
        || workvm_host_card_log "aviso: espelho do card spec falhou (${code_u})"
    return 0
}

# Aponta o api-main do card para os hooks host-card (CaptainHook).
# Problema: os hooks do repo base hardcodam `docker exec olie-api-main` (container
# que não existe no host do card), e o commit-msg do host não enxerga o COMMIT_EDITMSG.
workvm_host_card_install_api_captainhook() {
    local dir="$1"
    local api_wt hooks meta_repo
    api_wt="${dir}/worktree/api-main"
    meta_repo="$(workvm_host_card_meta_repo)"
    hooks="${meta_repo}/lib/host-card-hooks/api-main"

    if [ ! -d "$api_wt" ] || { [ ! -d "${api_wt}/.git" ] && [ ! -f "${api_wt}/.git" ]; }; then
        return 0
    fi
    if [ ! -x "${meta_repo}/bin/workvm-host-card-captainhook" ]; then
        workvm_host_card_log "captainhook wrapper ausente: ${meta_repo}/bin/workvm-host-card-captainhook"
        return 0
    fi
    if [ ! -x "${hooks}/commit-msg" ]; then
        workvm_host_card_log "host-card hooks ausentes: $hooks"
        return 0
    fi

    git -C "$api_wt" config core.hooksPath "$hooks"
    workvm_host_card_log "api-main core.hooksPath → $hooks"
>>>>>>> experiment/host-cards-no-vm
}

# Lista "basename src_abs" dos CLONE_REPOS do project.conf Olie (+ meta).
workvm_host_card_olie_repo_bases() {
    local meta_repo git_root conf
    meta_repo="$(workvm_host_card_meta_repo)"
    git_root="$(workvm_host_card_git_root)"
    conf="${meta_repo}/olie/project.conf"
    # shellcheck source=/dev/null
    source "$conf"
    local entry url path branch name
    for entry in "${CLONE_REPOS[@]}"; do
        # shellcheck disable=SC2086
        set -- $entry
        path="${2:-}"
        [ -n "$path" ] || continue
        name="$(basename "$path")"
        printf '%s %s\n' "$name" "${git_root}/${path}"
    done
}

workvm_host_card_prepare_olie_isolation() {
    local dir="$1"
    local code="${2:-}"
    local wt_root wt_api vendor_dst src_api fronts_base fronts_wt line name src
    local nm_src nm_dst pkg

    wt_root="${dir}/worktree"
    wt_api="${wt_root}/api-main"
    vendor_dst="${dir}/vendor"
    src_api="$(workvm_host_card_api_src)"
    fronts_base="$(workvm_host_card_git_root)/olie/olie-fronts"
    fronts_wt="${wt_root}/olie-fronts"

    mkdir -p "$wt_root"

<<<<<<< HEAD
    workvm_host_card_add_meta_worktree "$dir" || return 1
=======
    workvm_host_card_ensure_meta_clone "$dir" || return 1
>>>>>>> experiment/host-cards-no-vm

    while IFS= read -r line; do
        [ -n "$line" ] || continue
        name="${line%% *}"
        src="${line#* }"
        if [ ! -d "$src" ]; then
<<<<<<< HEAD
            workvm_host_card_log "clone ausente, skip worktree: $src"
            continue
        fi
        workvm_host_card_add_repo_worktree "$src" "${wt_root}/${name}" "$code" \
            || workvm_host_card_log "worktree falhou: $name"
    done < <(workvm_host_card_olie_repo_bases)

    if [ ! -d "$wt_api" ] || { [ ! -d "${wt_api}/.git" ] && [ ! -f "${wt_api}/.git" ]; }; then
        workvm_host_card_log "api-main worktree obrigatório ausente: $wt_api"
=======
            workvm_host_card_log "clone ausente na base, skip: $src"
            continue
        fi
        workvm_host_card_clone_repo "$src" "${wt_root}/${name}" "$code" \
            || workvm_host_card_log "clone do card falhou: $name"
    done < <(workvm_host_card_olie_repo_bases)

    if [ ! -d "$wt_api" ] || { [ ! -d "${wt_api}/.git" ] && [ ! -f "${wt_api}/.git" ]; }; then
        workvm_host_card_log "api-main (clone do card) obrigatório ausente: $wt_api"
>>>>>>> experiment/host-cards-no-vm
        return 1
    fi
    if [ ! -f "${src_api}/vendor/autoload.php" ]; then
        workvm_host_card_log "vendor ausente na base: ${src_api}/vendor (composer install)"
        return 1
    fi

    mkdir -p \
        "${wt_api}/storage/logs" \
        "${wt_api}/storage/framework/cache" \
        "${wt_api}/storage/framework/sessions" \
        "${wt_api}/storage/framework/views" \
        "${wt_api}/bootstrap/cache" \
        "${wt_api}/vendor"
    # Placeholder: vendor real via bind SB_API_VENDOR (cópia por card).
    if [ ! -f "${wt_api}/vendor/README.host-card.md" ]; then
        printf '# vendor montado em runtime (SB_API_VENDOR → /var/www/html/vendor)\n' \
            >"${wt_api}/vendor/README.host-card.md"
    fi

    # vendor do card (compose bind); resume não re-copia se já populado.
    if [ -f "${vendor_dst}/autoload.php" ]; then
        workvm_host_card_log "vendor do card já existe: $vendor_dst"
    else
        workvm_host_card_copy_heavy "${src_api}/vendor" "$vendor_dst" || return 1
    fi

    # .env do card (não o da base)
    if [ ! -f "${wt_api}/.env" ]; then
        if [ -f "${src_api}/.env" ]; then
            cp -f "${src_api}/.env" "${wt_api}/.env"
        elif [ -f "${src_api}/.env.example" ]; then
            cp -f "${src_api}/.env.example" "${wt_api}/.env"
        else
            printf 'APP_KEY=base64:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA=\n' >"${wt_api}/.env"
        fi
    fi

<<<<<<< HEAD
    # node_modules da base → worktree olie-fronts (compose monta o worktree).
=======
    # node_modules da base → clone olie-fronts (compose monta o worktree/).
>>>>>>> experiment/host-cards-no-vm
    if [ -d "$fronts_wt" ] && [ -d "${fronts_base}/node_modules" ]; then
        workvm_host_card_copy_heavy "${fronts_base}/node_modules" "${fronts_wt}/node_modules" \
            || workvm_host_card_log "copy node_modules root falhou"
        for pkg in "${fronts_base}/packages"/*/node_modules; do
            [ -d "$pkg" ] || continue
            nm_src="$pkg"
            nm_dst="${fronts_wt}/packages/$(basename "$(dirname "$pkg")")/node_modules"
            mkdir -p "$(dirname "$nm_dst")"
            workvm_host_card_copy_heavy "$nm_src" "$nm_dst" \
                || workvm_host_card_log "copy $nm_dst falhou"
        done
    fi
<<<<<<< HEAD
=======

    workvm_host_card_install_api_captainhook "$dir" || true
>>>>>>> experiment/host-cards-no-vm
}

# Compat nome antigo (destroy hook / ensure).
workvm_host_card_prepare_api_isolation() {
    workvm_host_card_prepare_olie_isolation "$@"
}

workvm_host_card_remove_olie_isolation() {
    local dir="$1"
<<<<<<< HEAD
    local wt_root meta_src line name src wt

    wt_root="${dir}/worktree"
    meta_src="$(workvm_host_card_meta_repo)"

    if [ -d "${wt_root}/git" ]; then
        workvm_host_card_log "git worktree remove meta ${wt_root}/git"
        git -C "$meta_src" worktree remove --force "${wt_root}/git" 2>/dev/null \
            || rm -rf "${wt_root}/git"
    fi
=======
    local wt_root line name src wt

    wt_root="${dir}/worktree"

    workvm_host_card_remove_meta_clone "$dir"
>>>>>>> experiment/host-cards-no-vm

    while IFS= read -r line; do
        [ -n "$line" ] || continue
        name="${line%% *}"
        src="${line#* }"
        wt="${wt_root}/${name}"
<<<<<<< HEAD
        [ -d "$wt" ] || continue
        workvm_host_card_log "git worktree remove $name"
        if [ -d "$src" ]; then
            git -C "$src" worktree remove --force "$wt" 2>/dev/null || rm -rf "$wt"
        else
            rm -rf "$wt"
        fi
    done < <(workvm_host_card_olie_repo_bases)

    rm -rf "${dir}/worktree" "${dir}/vendor"
=======
        [ -e "$wt" ] || continue
        workvm_host_card_log "remove clone do card: $name"
        workvm_host_card_remove_repo_dir "$src" "$wt"
    done < <(workvm_host_card_olie_repo_bases)

    workvm_host_card_rm_rf "${dir}/worktree" || true
    workvm_host_card_rm_rf "${dir}/vendor" || true
>>>>>>> experiment/host-cards-no-vm
}

workvm_host_card_remove_api_isolation() {
    workvm_host_card_remove_olie_isolation "$@"
}

workvm_host_card_normalize_code() {
    # DOP-1165 → dop-1165
    printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9' '-' | sed -E 's/-+/-/g; s/^-//; s/-$//'
}

<<<<<<< HEAD
=======
# Card Spec dumps to UPPERCASE dirs (actions/card-spec.sh). Menu/Open may store
# lowercase in cards.tsv — canonicalize so Gap/Pre-QA find the dump.
workvm_host_card_board_code() {
    printf '%s' "$1" | tr '[:lower:]' '[:upper:]'
}

# Resolve olie|locav|televisao/cards/<CODE> case-insensitively across parents.
# Prefers a directory that already has README.md or project.md.
# Usage: workvm_host_card_resolve_spec_dir <code> <parent> [parent...]
workvm_host_card_resolve_spec_dir() {
    local code="$1"
    shift
    local parent candidate upper want d name
    upper="$(workvm_host_card_board_code "$code")"
    want="$(printf '%s' "$code" | tr '[:upper:]' '[:lower:]')"

    for parent in "$@"; do
        [ -n "$parent" ] || continue
        for candidate in "$parent/$code" "$parent/$upper"; do
            if [ -f "$candidate/README.md" ] || [ -f "$candidate/project.md" ]; then
                printf '%s\n' "$candidate"
                return 0
            fi
        done
    done

    for parent in "$@"; do
        [ -n "$parent" ] && [ -d "$parent" ] || continue
        for d in "$parent"/*; do
            [ -d "$d" ] || continue
            name="$(basename "$d")"
            if [ "$(printf '%s' "$name" | tr '[:upper:]' '[:lower:]')" = "$want" ]; then
                if [ -f "$d/README.md" ] || [ -f "$d/project.md" ]; then
                    printf '%s\n' "$d"
                    return 0
                fi
            fi
        done
    done

    for parent in "$@"; do
        [ -n "$parent" ] || continue
        for candidate in "$parent/$upper" "$parent/$code"; do
            if [ -d "$candidate" ]; then
                printf '%s\n' "$candidate"
                return 0
            fi
        done
    done

    printf '%s/%s\n' "${1:-.}" "$upper"
}

>>>>>>> experiment/host-cards-no-vm
workvm_host_card_id() {
    local project="$1"
    local code="$2"
    local norm
    norm="$(workvm_host_card_normalize_code "$code")"
    printf '%s-%s\n' "$project" "$norm"
}

workvm_host_card_dir() {
    local project="$1"
    local id="$2"
    printf '%s/%s/%s\n' "$(workvm_host_card_root)" "$project" "$id"
}

workvm_host_card_meta_path() {
    printf '%s/meta.json\n' "$(workvm_host_card_dir "$1" "$2")"
}

<<<<<<< HEAD
=======
# Meta-repo do card (detached). Agente edita aqui; ~/git é só runtime/bootstrap.
workvm_host_card_meta_worktree() {
    printf '%s/worktree/git\n' "$(workvm_host_card_dir "$1" "$2")"
}

# Prefere ficheiro versionado no worktree/git do card; senão o fallback (live).
# Problema: Mutation/Coverage liam score.py do ROOT do bin (= ~/git) enquanto o
# agente só pode editar o worktree → fix no card não valia na próxima medição.
workvm_host_card_prefer_meta_file() {
    local project="$1"
    local id="$2"
    local rel="$3"
    local fallback="$4"
    local candidate
    candidate="$(workvm_host_card_meta_worktree "$project" "$id")/${rel}"
    if [ -f "$candidate" ]; then
        printf '%s\n' "$candidate"
        return 0
    fi
    printf '%s\n' "$fallback"
}

>>>>>>> experiment/host-cards-no-vm
workvm_host_card_port_base() {
    # Same formula as workvm_sandbox_port_base (stable 20000–29900).
    local id="$1"
    local hash
    hash=$(printf '%s' "$id" | cksum | awk '{ print $1 }')
    printf '%s\n' $((20000 + hash % 100 * 100))
}

workvm_host_card_project_ok() {
    case "$1" in
<<<<<<< HEAD
        olie|locav|televisao|opbed) return 0 ;;
=======
        olie|locav|televisao|opbed|boilerplate-laravel|boilerplate-next|use-url-query|fabriciogferreira) return 0 ;;
>>>>>>> experiment/host-cards-no-vm
        *) return 1 ;;
    esac
}

<<<<<<< HEAD
=======
# Funnel projects that use manager Mutation/Coverage (warm-pool bins).
workvm_host_card_mutation_coverage_project_ok() {
    case "$1" in
        olie|locav|televisao) return 0 ;;
        *) return 1 ;;
    esac
}

# Default warm-pool width: Olie 4; Locav/Televisão 2 (project_max sandbox).
workvm_host_card_mutation_coverage_default_jobs() {
    local project="$1"
    case "$project" in
        olie) printf '%s\n' 4 ;;
        *) printf '%s\n' 2 ;;
    esac
}

# Resolve Laravel API tree + sandbox --repo name for mutation/coverage.
# Sets WORKVM_HC_API_MAIN and WORKVM_HC_API_REPO. Prefer card worktree, else clone.
workvm_host_card_resolve_api_main() {
    local project="$1"
    local id="$2"
    local dir git_root meta_api
    dir="$(workvm_host_card_dir "$project" "$id")"
    git_root="$(workvm_host_card_git_root)"
    meta_api="$(python3 -c "import json;print(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('api_worktree') or '')" 2>/dev/null || true)"

    case "$project" in
        olie)
            WORKVM_HC_API_REPO="api-main"
            if [ -n "$meta_api" ] && [ -d "${meta_api}/api-main" ]; then
                WORKVM_HC_API_MAIN="${meta_api}/api-main"
            elif [ -n "$meta_api" ] && [ -f "${meta_api}/artisan" ]; then
                WORKVM_HC_API_MAIN="$meta_api"
            elif [ -d "${dir}/worktree/api-main" ]; then
                WORKVM_HC_API_MAIN="${dir}/worktree/api-main"
            else
                WORKVM_HC_API_MAIN="${git_root}/olie/api-main"
            fi
            ;;
        locav)
            WORKVM_HC_API_REPO="LocavApi"
            if [ -d "${dir}/worktree/LocavApi" ]; then
                WORKVM_HC_API_MAIN="${dir}/worktree/LocavApi"
            else
                WORKVM_HC_API_MAIN="${git_root}/locav/LocavApi"
            fi
            ;;
        televisao)
            WORKVM_HC_API_REPO="televisao-api"
            if [ -d "${dir}/worktree/televisao-api" ]; then
                WORKVM_HC_API_MAIN="${dir}/worktree/televisao-api"
            else
                # Host-card TV monta o clone compartilhado (ensure hook).
                WORKVM_HC_API_MAIN="${git_root}/televisao/televisao-api"
            fi
            ;;
        *)
            workvm_host_card_log "resolve_api_main: projeto sem API Laravel: $project"
            return 1
            ;;
    esac
    if [ ! -d "$WORKVM_HC_API_MAIN" ] || [ ! -f "$WORKVM_HC_API_MAIN/artisan" ]; then
        workvm_host_card_log "API ausente ou sem artisan: ${WORKVM_HC_API_MAIN:-∅}"
        return 1
    fi
    export WORKVM_HC_API_MAIN WORKVM_HC_API_REPO
}

>>>>>>> experiment/host-cards-no-vm
workvm_host_card_workspace_src() {
    local project="$1"
    printf '%s/%s/workspace.code-workspace\n' "$(workvm_host_card_meta_repo)" "$project"
}

workvm_host_card_write_workspace() {
    local project="$1"
    local id="$2"
    local code="${3:-$id}"
    local src project_dir dest
    src="$(workvm_host_card_workspace_src "$project")"
    if [ ! -f "$src" ]; then
        workvm_host_card_log "workspace fonte ausente: $src"
        return 1
    fi
    project_dir="$(dirname "$src")"
    dest="${project_dir}/${id}.code-workspace"

    # Olie: stub só se o arquivo ainda não existe. Nunca zerar folders num
    # resume — o Cursor hot-reloada o stub vazio com a janela aberta e o
    # bind_workspace_worktree (depois do hook) preenche o disco sem a UI
    # recarregar → Explorer/SCM vazios. Bind é a única escrita de folders.
    if [ "$project" = "olie" ]; then
        WORKVM_HC_DEST="$dest" python3 <<'PY'
import json, os
from pathlib import Path
dest = Path(os.environ["WORKVM_HC_DEST"])
if not dest.is_file():
    raw = {
        "folders": [],
        "settings": {
            "git.detectWorktrees": False,
<<<<<<< HEAD
            "git.autoRepositoryDetection": False,
=======
            "git.autoRepositoryDetection": True,
            "scm.alwaysShowRepositories": True,
            "scm.repositories.visible": 20,
>>>>>>> experiment/host-cards-no-vm
        },
    }
    dest.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
PY
        printf '%s\n' "$dest"
        return 0
    fi

    # Outros projetos: paths relative; sem meta-repo `..` (foco / SCM).
    WORKVM_HC_SRC="$src" WORKVM_HC_DEST="$dest" \
        WORKVM_HC_PROJECT_DIR="$project_dir" WORKVM_HC_CODE="$code" \
        WORKVM_HC_PROJECT="$project" python3 <<'PY'
import json, os
from pathlib import Path
src = Path(os.environ["WORKVM_HC_SRC"])
dest = Path(os.environ["WORKVM_HC_DEST"])
project_dir = Path(os.environ["WORKVM_HC_PROJECT_DIR"])
raw = json.loads(src.read_text(encoding="utf-8"))
clones = []
for ent in raw.get("folders", []):
    rel = ent.get("path") or ""
    name = ent.get("name") or rel
    if not rel or rel == ".":
        continue
    if rel in ("..", "../"):
        continue
    target = (project_dir / rel).resolve()
    if not target.exists():
        continue
    clones.append({"name": name, "path": rel})
<<<<<<< HEAD
prompts = project_dir / "prompts"
if prompts.is_dir():
    clones.append({"name": "prompts", "path": "prompts"})
=======
# prompts ficam sob o meta worktree `git/<project>/prompts` no bind —
# não viram root separado (Explorer duplicava a pasta).
>>>>>>> experiment/host-cards-no-vm
raw["folders"] = clones
raw.setdefault("settings", {})
text = json.dumps(raw, indent=2) + "\n"
if dest.is_file() and dest.read_text(encoding="utf-8") == text:
    pass
else:
    dest.write_text(text, encoding="utf-8")
PY
    printf '%s\n' "$dest"
}

<<<<<<< HEAD
# Rule alwaysApply no meta/e2e do card: specs vão no worktree, não em ~/git/olie/olie-e2e
=======
# Rule alwaysApply no meta/e2e do card: specs vão no clone do card, não em ~/git/olie/olie-e2e
>>>>>>> experiment/host-cards-no-vm
# (fora do workspace → pedido de permissão). Arquivo local + exclude; sem commit.
workvm_host_card_write_olie_e2e_path_rule() {
    local dir="$1"
    local meta_wt e2e_wt rule_rel rule_body dest parent exclude

    meta_wt="${dir}/worktree/git"
    e2e_wt="${meta_wt}/olie/olie-e2e"
    rule_rel=".cursor/rules/host-card-e2e-path.mdc"
    rule_body="$(cat <<'EOF'
---
description: Host-card — write private Playwright under workspace olie-e2e, not ~/git/olie/olie-e2e
alwaysApply: true
---

# Host-card: olie-e2e path

This window is a **host-card** workspace. The private Playwright suite is the
<<<<<<< HEAD
workspace folder named **`olie-e2e`** (this card’s meta worktree), not
=======
workspace folder named **`olie-e2e`** (this card’s meta clone), not
>>>>>>> experiment/host-cards-no-vm
`~/git/olie/olie-e2e`.

- Create/update specs only under that `olie-e2e` folder (e.g. `tests/features/…`).
- Do **not** write to `~/git/olie/olie-e2e` or `/home/**/git/olie/olie-e2e` —
  those paths are outside this workspace and trigger permission prompts.
- When a prompt says `~/git/olie/olie-e2e`, resolve it to this workspace
  `olie-e2e` folder instead (**Private E2E suites** / path resolution in
  `workflow-policy.md`).
EOF
)"

    for parent in "$e2e_wt" "$meta_wt"; do
        [ -d "$parent" ] || continue
        dest="${parent}/${rule_rel}"
        mkdir -p "$(dirname "$dest")"
        if [ ! -f "$dest" ] || [ "$(cat "$dest")" != "$rule_body" ]; then
            printf '%s\n' "$rule_body" >"$dest"
        fi
        exclude="${parent}/.git/info/exclude"
        if [ -f "${parent}/.git" ]; then
            # worktree: .git is a file → info/exclude lives in the main repo; use
            # the worktree's git dir from `git rev-parse --git-dir`.
            exclude="$(git -C "$parent" rev-parse --git-dir 2>/dev/null)/info/exclude"
        fi
        if [ -n "$exclude" ] && [ -d "$(dirname "$exclude")" ]; then
            mkdir -p "$(dirname "$exclude")"
            if [ ! -f "$exclude" ] || ! grep -qxF "$rule_rel" "$exclude" 2>/dev/null; then
                printf '%s\n' "$rule_rel" >>"$exclude"
            fi
        fi
    done
<<<<<<< HEAD
    workvm_host_card_log "rule host-card-e2e-path → worktree olie-e2e/meta"
}

# Olie: .code-workspace = só worktrees do card (CLONE_REPOS + meta + e2e).
# Sem clones shared e sem pasta api-main (shared).
=======
    workvm_host_card_log "rule host-card-e2e-path → clone olie-e2e/meta"
}

# .code-workspace do card: meta-repo = worktree/git (nunca o ~/git ao vivo).
# Olie: só worktrees do card (CLONE_REPOS + meta + e2e).
# Outros: clones do projeto (shared) + prompts no meta worktree + git.
>>>>>>> experiment/host-cards-no-vm
workvm_host_card_bind_workspace_worktree() {
    local project="$1"
    local workspace="$2"
    local dir="$3"
<<<<<<< HEAD
    local wt_root

    [ "$project" = "olie" ] || return 0
    [ -f "$workspace" ] || return 0
    wt_root="${dir}/worktree"
    [ -d "$wt_root" ] || return 0

    WORKVM_HC_WS="$workspace" WORKVM_HC_WT_ROOT="$wt_root" python3 <<'PY'
=======
    local wt_root project_dir

    [ -f "$workspace" ] || return 0
    wt_root="${dir}/worktree"
    [ -d "${wt_root}/git" ] || return 0
    project_dir="$(workvm_host_card_meta_repo)/${project}"

    WORKVM_HC_WS="$workspace" WORKVM_HC_WT_ROOT="$wt_root" \
        WORKVM_HC_PROJECT="$project" WORKVM_HC_PROJECT_DIR="$project_dir" \
        python3 <<'PY'
>>>>>>> experiment/host-cards-no-vm
import json, os
from pathlib import Path
ws = Path(os.environ["WORKVM_HC_WS"])
root = Path(os.environ["WORKVM_HC_WT_ROOT"]).resolve()
<<<<<<< HEAD
# Ordem estável: produto primeiro; meta-repo por último (não roubar o foco).
order = [
    "api-main",
    "olie-fronts",
    "backoffice",
    "landing",
    "docker-workspace",
    "websocket",
    "docs",
]
folders = []
seen = set()
for name in order:
    p = root / name
    if p.is_dir() and ((p / ".git").exists()):
        folders.append({"name": name, "path": str(p)})
        seen.add(name)
e2e = root / "git" / "olie" / "olie-e2e"
if e2e.is_dir():
    folders.append({"name": "olie-e2e", "path": str(e2e)})
meta = root / "git"
if meta.is_dir() and ((meta / ".git").exists()):
    folders.append({"name": "git", "path": str(meta)})
# Qualquer outro worktree sob root/ (futuro).
for p in sorted(root.iterdir()):
    if not p.is_dir() or p.name in seen or p.name == "git":
        continue
    if (p / ".git").exists():
        folders.append({"name": p.name, "path": str(p)})
=======
project = os.environ["WORKVM_HC_PROJECT"]
project_dir = Path(os.environ["WORKVM_HC_PROJECT_DIR"]).resolve()
meta = root / "git"

folders = []
seen = set()

if project == "olie":
    # Ordem estável: produto primeiro; meta-repo por último (não roubar o foco).
    order = [
        "api-main",
        "olie-fronts",
        "backoffice",
        "landing",
        "docker-workspace",
        "websocket",
        "docs",
    ]
    for name in order:
        p = root / name
        if p.is_dir() and ((p / ".git").exists()):
            folders.append({"name": name, "path": str(p)})
            seen.add(name)
    e2e = meta / "olie" / "olie-e2e"
    if e2e.is_dir():
        folders.append({"name": "olie-e2e", "path": str(e2e)})
        seen.add("olie-e2e")
    for p in sorted(root.iterdir()):
        if not p.is_dir() or p.name in seen or p.name == "git":
            continue
        if (p / ".git").exists():
            folders.append({"name": p.name, "path": str(p)})
            seen.add(p.name)
else:
    # Clones shared sob a pasta do projeto; meta = worktree/git.
    # prompts já estão em git/<project>/prompts — sem root extra.
    raw0 = {}
    if ws.is_file():
        try:
            raw0 = json.loads(ws.read_text(encoding="utf-8"))
        except Exception:
            raw0 = {}
    for ent in raw0.get("folders") or []:
        name = ent.get("name") or ""
        rel = ent.get("path") or ""
        if not rel or name in ("git", "prompts") or rel in (".", "..", "../"):
            continue
        target = Path(rel)
        if not target.is_absolute():
            target = (project_dir / rel).resolve()
        if not target.exists():
            continue
        folders.append({"name": name or target.name, "path": str(target)})
        seen.add(name or target.name)

if meta.is_dir() and ((meta / ".git").exists()):
    folders.append({"name": "git", "path": str(meta)})

>>>>>>> experiment/host-cards-no-vm
raw = {}
if ws.is_file():
    try:
        raw = json.loads(ws.read_text(encoding="utf-8"))
    except Exception:
        raw = {}
raw["folders"] = folders
settings = raw.setdefault("settings", {})
<<<<<<< HEAD
settings["git.detectWorktrees"] = False
settings["git.autoRepositoryDetection"] = False
=======
# Multi-root: mostrar a lista de repos no SCM (não só o "ativo").
settings["git.detectWorktrees"] = False
settings["git.autoRepositoryDetection"] = True
settings["scm.alwaysShowRepositories"] = True
settings["scm.repositories.visible"] = 20
>>>>>>> experiment/host-cards-no-vm
settings["git.ignoredRepositories"] = []
settings.pop("git.repositoryScanIgnoredFolders", None)
text = json.dumps(raw, indent=2) + "\n"
old = ws.read_text(encoding="utf-8") if ws.is_file() else None
if old == text:
<<<<<<< HEAD
    print(f"workvm-host-card: workspace já é só worktrees em {root}", file=__import__("sys").stderr, flush=True)
else:
    ws.write_text(text, encoding="utf-8")
    print(f"workvm-host-card: workspace → {len(folders)} worktrees em {root}", file=__import__("sys").stderr, flush=True)
PY
}

# Garante que o worktree api-main aparece no Source Control.
# Problema: ao trocar a pasta do clone compartilhado pelo worktree, o Cursor
# mantinha scm:view:visibleRepositories sem o índice 0 (worktree) — Explorer
# listava a pasta, SCM não. Chamar com a janela do card fechada (senão o WAL
# do state.vscdb pode ignorar o write).
=======
    print(f"workvm-host-card: workspace já com meta worktree em {meta}", file=__import__("sys").stderr, flush=True)
else:
    ws.write_text(text, encoding="utf-8")
    print(f"workvm-host-card: workspace → {len(folders)} folders (meta={meta})", file=__import__("sys").stderr, flush=True)
PY
}

# Source Control: todos os roots git do .code-workspace ficam visíveis.
# Problema: Cursor grava scm:view:visibleRepositories só com um subset
# (ex. só meta `git`, ou sem o worktree api-main). Em use-url-query o SCM
# omitia lib/demo-web/demo-api. Chamar com a janela do card fechada (senão
# o WAL do state.vscdb pode ignorar o write).
>>>>>>> experiment/host-cards-no-vm
workvm_host_card_ensure_scm_repos_visible() {
    local workspace="${1:-}"
    local wt_api="${2:-}"
    local storage

    [ -n "$workspace" ] || return 0
    storage="${XDG_CONFIG_HOME:-$HOME/.config}/Cursor/User/workspaceStorage"
    [ -d "$storage" ] || return 0
    workspace="$(realpath -m "$workspace" 2>/dev/null || echo "$workspace")"
    [ -n "$wt_api" ] && wt_api="$(realpath -m "$wt_api" 2>/dev/null || echo "$wt_api")"

    WORKVM_HC_WS="$workspace" WORKVM_HC_WT_API="${wt_api:-}" python3 - "$storage" <<'PY'
import json, os, sqlite3, sys
from pathlib import Path

root = Path(sys.argv[1])
ws = Path(os.environ["WORKVM_HC_WS"]).resolve()
wt = (os.environ.get("WORKVM_HC_WT_API") or "").strip()
ws_uri = "file://" + str(ws)
<<<<<<< HEAD
wt_uri = ("file://" + wt) if wt else ""
want_key = f"git:Git:{wt_uri}" if wt_uri else ""
=======
want_key = f"git:Git:file://{wt}" if wt else ""
>>>>>>> experiment/host-cards-no-vm

def find_storage():
    for d in root.iterdir():
        if not d.is_dir():
            continue
        for name in ("meta.json", "workspace.json"):
            p = d / name
            if not p.is_file():
                continue
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                continue
            conf = data.get("configuration") or data.get("workspace") or ""
            if conf.rstrip("/") == ws_uri.rstrip("/"):
                return d
    return None

<<<<<<< HEAD
=======
def git_key(path: Path):
    p = path.resolve()
    if not ((p / ".git").exists() or (p / ".git").is_file()):
        return None
    return f"git:Git:file://{p}"

>>>>>>> experiment/host-cards-no-vm
d = find_storage()
if d is None:
    sys.exit(0)
db = d / "state.vscdb"
if not db.is_file():
    sys.exit(0)

<<<<<<< HEAD
=======
# Fonte da verdade: folders do .code-workspace (multi-root).
all_repos = []
seen = set()
try:
    raw_ws = json.loads(ws.read_text(encoding="utf-8"))
except Exception:
    raw_ws = {}
for ent in raw_ws.get("folders") or []:
    rel = ent.get("path") or ""
    if not rel:
        continue
    target = Path(rel)
    if not target.is_absolute():
        target = (ws.parent / rel).resolve()
    key = git_key(target)
    if key and key not in seen:
        all_repos.append(key)
        seen.add(key)
# Olie: garantir worktree api-main no topo se passado.
if want_key and want_key not in seen:
    all_repos.insert(0, want_key)
    seen.add(want_key)
# Tirar clone compartilhado ~/git/olie/api-main se o worktree já está.
shared_suffix = "/olie/api-main"
if want_key:
    all_repos = [
        r
        for r in all_repos
        if r == want_key
        or not (r.endswith(shared_suffix) or r.endswith(shared_suffix + "/"))
    ]

>>>>>>> experiment/host-cards-no-vm
con = sqlite3.connect(str(db), timeout=5)
cur = con.cursor()
# Sem isto o WAL da sessão anterior (isHidden=true) sobrescreve o write no reopen.
try:
    cur.execute("PRAGMA wal_checkpoint(TRUNCATE)")
except Exception:
    pass
<<<<<<< HEAD
changed = False
row = cur.execute(
    "SELECT value FROM ItemTable WHERE key = ?",
    ("scm:view:visibleRepositories",),
).fetchone()
if row:
    try:
        data = json.loads(row[0])
    except Exception:
        data = None
    if isinstance(data, dict):
        all_repos = list(data.get("all") or [])
        # Tirar o clone compartilhado ~/git/olie/api-main (segundo "api-main").
        shared_suffix = "/olie/api-main"
        all_repos = [
            r
            for r in all_repos
            if not (
                r.endswith(shared_suffix)
                or r.endswith(shared_suffix + "/")
            )
            or (want_key and r == want_key)
        ]
        if want_key and want_key not in all_repos:
            all_repos.insert(0, want_key)
        # Mostrar todos os restantes — o bug era o worktree fora de visible.
        visible = list(range(len(all_repos)))
        new = {
            "all": all_repos,
            "sortKey": data.get("sortKey") or "discoveryTime",
            "visible": visible,
        }
        if new != data:
            cur.execute(
                "INSERT OR REPLACE INTO ItemTable (key, value) VALUES (?, ?)",
                ("scm:view:visibleRepositories", json.dumps(new, separators=(",", ":"))),
            )
            changed = True
else:
    if want_key:
        new = {
            "all": [want_key],
            "sortKey": "discoveryTime",
            "visible": [0],
        }
        cur.execute(
            "INSERT OR REPLACE INTO ItemTable (key, value) VALUES (?, ?)",
            ("scm:view:visibleRepositories", json.dumps(new, separators=(",", ":"))),
        )
        changed = True

# Painel SCM vazio: após close/reopen o Cursor grava workbench.scm* com
# isHidden=true. Apagar o state faz o default (views visíveis); só setar
# isHidden=false era revertido no startup.
cur.execute(
    "DELETE FROM ItemTable WHERE key IN (?, ?, ?, ?)",
    (
        "workbench.scm.views.state",
        "workbench.view.scm.numberOfVisibleViews",
        "scm.viewState2",
        "workbench.panel.hidden",
    ),
=======

changed = False
if all_repos:
    new = {
        "all": all_repos,
        "sortKey": "discoveryTime",
        "visible": list(range(len(all_repos))),
    }
    cur.execute(
        "INSERT OR REPLACE INTO ItemTable (key, value) VALUES (?, ?)",
        ("scm:view:visibleRepositories", json.dumps(new, separators=(",", ":"))),
    )
    changed = True

# Painel: Cursor no startup regrava workbench.scm.repositories.isHidden=true
# (lista some; fica só o repo ativo — ex. meta `git`). Merge + forçar unhide.
views_state = {}
row_vs = cur.execute(
    "SELECT value FROM ItemTable WHERE key = ?",
    ("workbench.scm.views.state",),
).fetchone()
if row_vs:
    try:
        views_state = json.loads(row_vs[0])
    except Exception:
        views_state = {}
if not isinstance(views_state, dict):
    views_state = {}
for view_id in (
    "workbench.scm.repositories",
    "workbench.scm",
    "workbench.scm.history",
):
    ent = views_state.get(view_id)
    if not isinstance(ent, dict):
        ent = {}
    ent["collapsed"] = False
    ent["isHidden"] = False
    views_state[view_id] = ent
for i in range(max(len(all_repos), 1)):
    ent = views_state.get(f"scm{i}")
    if not isinstance(ent, dict):
        ent = {}
    ent["collapsed"] = False
    ent["isHidden"] = False
    views_state[f"scm{i}"] = ent
cur.execute(
    "INSERT OR REPLACE INTO ItemTable (key, value) VALUES (?, ?)",
    ("workbench.scm.views.state", json.dumps(views_state, separators=(",", ":"))),
)
cur.execute(
    "DELETE FROM ItemTable WHERE key IN (?, ?)",
    ("scm.viewState2", "workbench.panel.hidden"),
>>>>>>> experiment/host-cards-no-vm
)
cur.execute(
    "INSERT OR REPLACE INTO ItemTable (key, value) VALUES (?, ?)",
    ("workbench.sidebar.activeviewletid", "workbench.view.scm"),
)
cur.execute(
    "INSERT OR REPLACE INTO ItemTable (key, value) VALUES (?, ?)",
    ("workbench.sideBar.hidden", "false"),
)
changed = True

if changed:
    con.commit()
    try:
        cur.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    except Exception:
        pass
    print(
<<<<<<< HEAD
        f"workvm-host-card: SCM visible + views unhide → worktree api-main ({d.name})",
=======
        f"workvm-host-card: SCM visible + views unhide → {len(all_repos)} repos ({d.name})",
>>>>>>> experiment/host-cards-no-vm
        file=sys.stderr,
        flush=True,
    )
con.close()
PY
}

<<<<<<< HEAD
=======
# Lê se workbench.scm.repositories está isHidden no state.vscdb do workspace.
workvm_host_card_scm_repos_hidden() {
    local workspace="${1:-}"
    WORKVM_HC_WS="$workspace" python3 - <<'PY'
import json, os, sqlite3, sys
from pathlib import Path
ws = Path(os.environ["WORKVM_HC_WS"]).resolve()
ws_uri = "file://" + str(ws)
root = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "Cursor/User/workspaceStorage"
for d in root.iterdir():
    if not d.is_dir():
        continue
    for name in ("meta.json", "workspace.json"):
        p = d / name
        if not p.is_file():
            continue
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        conf = data.get("configuration") or data.get("workspace") or ""
        if conf.rstrip("/") != ws_uri.rstrip("/"):
            continue
        db = d / "state.vscdb"
        if not db.is_file():
            print("missing")
            raise SystemExit(0)
        con = sqlite3.connect(str(db), timeout=5)
        row = con.execute(
            "SELECT value FROM ItemTable WHERE key = ?",
            ("workbench.scm.views.state",),
        ).fetchone()
        con.close()
        if not row:
            print("missing")
            raise SystemExit(0)
        try:
            st = json.loads(row[0])
        except Exception:
            print("bad")
            raise SystemExit(0)
        repos = st.get("workbench.scm.repositories") or {}
        print("hidden" if repos.get("isHidden", True) else "ok")
        raise SystemExit(0)
print("missing")
PY
}

# Cursor regrava isHidden=true depois do open (Olie demora mais); watchdog ~20s.
workvm_host_card_reapply_scm_repos_visible() {
    local workspace="${1:-}"
    local wt_api="${2:-}"
    local _i hidden ok_streak=0

    [ -n "$workspace" ] || return 0
    for _i in $(seq 1 40); do
        sleep 0.5
        workvm_host_card_ensure_scm_repos_visible "$workspace" "$wt_api" || true
        hidden="$(workvm_host_card_scm_repos_hidden "$workspace")"
        if [ "$hidden" = "ok" ]; then
            ok_streak=$((ok_streak + 1))
            # Exige vários checks OK seguidos — Olie reverte após o 1º unhide.
            if [ "$ok_streak" -ge 6 ]; then
                workvm_host_card_log "SCM repositories view unhidden (após open)"
                return 0
            fi
        else
            ok_streak=0
        fi
    done
    workvm_host_card_log "aviso: SCM repositories ainda isHidden após retries — troque de aba SCM ou reabra"
    return 0
}

>>>>>>> experiment/host-cards-no-vm
workvm_host_card_meta_write() {
    local project="$1"
    local code="$2"
    local id="$3"
    local dir="$4"
    local port_base="$5"
    local workspace="$6"
    local compose_project="$7"
    local now
    now="$(date -u +'%Y-%m-%dT%H:%M:%SZ')"
    mkdir -p "$dir"
    WORKVM_HC_PROJECT="$project" WORKVM_HC_CODE="$code" WORKVM_HC_ID="$id" \
        WORKVM_HC_PORT_BASE="$port_base" WORKVM_HC_WORKSPACE="$workspace" \
        WORKVM_HC_COMPOSE="$compose_project" WORKVM_HC_NOW="$now" \
        python3 - "$dir/meta.json" <<'PY'
import json, os, sys
path = sys.argv[1]
meta = {
    "project": os.environ["WORKVM_HC_PROJECT"],
    "code": os.environ["WORKVM_HC_CODE"],
    "id": os.environ["WORKVM_HC_ID"],
    "port_base": int(os.environ["WORKVM_HC_PORT_BASE"]),
    "workspace": os.environ["WORKVM_HC_WORKSPACE"],
    "compose_project": os.environ["WORKVM_HC_COMPOSE"],
    "created_at": os.environ["WORKVM_HC_NOW"],
    "updated_at": os.environ["WORKVM_HC_NOW"],
}
if os.path.isfile(path):
    with open(path, encoding="utf-8") as f:
        old = json.load(f)
    meta["created_at"] = old.get("created_at", meta["created_at"])
<<<<<<< HEAD
=======
    # Preserve hook fields (stack_groups, compose_dir, dns, …) across resume.
    for k, v in old.items():
        if k not in meta:
            meta[k] = v
>>>>>>> experiment/host-cards-no-vm
with open(path, "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2)
    f.write("\n")
PY
}

workvm_host_card_run_hook() {
    local project="$1"
    local phase="$2" # ensure|destroy
    local id="$3"
    local dir="$4"
    local hook
    hook="$(workvm_host_card_meta_repo)/${project}/sandbox/host-card-${phase}.sh"
    if [ -f "$hook" ]; then
        # shellcheck source=/dev/null
        source "$hook"
        "workvm_host_card_${phase}_hook" "$id" "$dir" || return $?
    fi
    return 0
}

# Aponta Boost MCP para o app do card (mcp.json user-level é compartilhado).
workvm_host_card_set_boost_container() {
    local id="$1"
    local pointer="${XDG_CONFIG_HOME:-$HOME/.config}/workvm/host-card-boost-container"
    mkdir -p "$(dirname "$pointer")"
    printf 'hc-%s-app-1\n' "$id" >"$pointer"
}

# Aponta Playwright MCP para o olie-e2e do card (mesmo mcp.json compartilhado).
workvm_host_card_set_e2e_container() {
    local id="$1"
    local pointer="${XDG_CONFIG_HOME:-$HOME/.config}/workvm/host-card-e2e-container"
    mkdir -p "$(dirname "$pointer")"
    printf 'hc-%s-olie-e2e-1\n' "$id" >"$pointer"
}

<<<<<<< HEAD
# MCP no jarvis (igual ao login da WorkVM): olie-flow-ai + Boost + playwright.
=======
# Overlay → worktree/<repo>/.cursor (rules/skills na janela do card).
# Problema: `git clone` não traz `.cursor` (gitignored); o ensure só
# aplicava overlay nos clones ao vivo e o Cursor do card abria roots vazios.
# Vale para todo projeto com `overlay/` (olie, locav, televisao) quando existir
# `dir/worktree/<repo>`. MCP continua em ~/.cursor/mcp.json — stub no worktree.
workvm_host_card_apply_overlay_worktrees() {
    local project="$1"
    local dir="$2"
    local meta_repo overlay wt_root child base dest synced=0
    local marker_name

    meta_repo="$(workvm_host_card_meta_repo)"
    overlay="${meta_repo}/${project}/overlay"
    wt_root="${dir}/worktree"

    [ -n "$project" ] && [ -n "$dir" ] || return 0
    [ -d "$overlay" ] || return 0
    [ -d "$wt_root" ] || return 0

    # shellcheck source=/dev/null
    source "${meta_repo}/lib/common.sh"
    marker_name="${WORKVM_MCP_USER_MARKER:-mcp.workvm-user}"

    workvm_host_card_log "overlay → worktrees do card ($project)"
    shopt -s nullglob dotglob
    for child in "$overlay"/*; do
        base="$(basename "$child")"
        if [ "$base" = ".gitkeep" ] || [ "$base" = "README.md" ]; then
            continue
        fi
        dest="${wt_root}/${base}"
        if [ ! -d "$dest" ]; then
            continue
        fi
        workvm_host_card_log "  sync: worktree/${base}/.cursor"
        workvm_sync_overlay_repo "$child" "$dest" || true
        if declare -F workvm_mcp_stub_project_file >/dev/null; then
            workvm_mcp_stub_project_file \
                "${dest}/.cursor/mcp.json" \
                "${dest}/.cursor/${marker_name}" || true
        fi
        if declare -F workvm_patch_clone_cursor >/dev/null; then
            workvm_patch_clone_cursor "$dest" || true
        fi
        synced=$((synced + 1))
    done
    shopt -u nullglob dotglob

    if [ "$synced" -eq 0 ]; then
        workvm_host_card_log "overlay: nenhum worktree/<repo> (janela usa clone ao vivo?)"
    fi
}

# MCP no jarvis (igual ao project-start do login): olie-flow-ai + Boost + playwright.
>>>>>>> experiment/host-cards-no-vm
# Problema: host-card não roda project-start — sem overlay/`mcp.json` + proxy
# o colleague review para e o Laravel Boost não aparece.
workvm_host_card_ensure_olie_mcp() {
    local project="$1"
    local id="${2:-}"
<<<<<<< HEAD
    local meta_repo conf project_dir dest
=======
    local meta_repo conf project_dir dest stack_groups want_e2e
>>>>>>> experiment/host-cards-no-vm
    meta_repo="$(workvm_host_card_meta_repo)"
    conf="${meta_repo}/${project}/project.conf"
    project_dir="${meta_repo}/${project}"
    dest="${HOME}/.cursor/mcp.json"

    case "$project" in
        olie|locav|televisao) ;;
        *) return 0 ;;
    esac
    if [ ! -f "$conf" ]; then
        return 0
    fi

    # shellcheck source=/dev/null
    source "${meta_repo}/lib/common.sh"
    # shellcheck source=/dev/null
    source "$conf"
    if [ "${MCP:-}" != "olie" ]; then
        return 0
    fi

    export GIT_ROOT="$(workvm_host_card_git_root)"
    # Overlay traz api-main/.cursor/mcp.json (laravel-boost → olie-api-main).
    workvm_host_card_log "overlay → clones (MCP Boost/Playwright)"
    workvm_apply_files "$project_dir" "$project" || true

<<<<<<< HEAD
=======
    # PrimeVue MCP: npx via mise — repara install lazy quebrado antes do merge.
    if [ -x "${meta_repo}/bin/workvm-ensure-mise-node.sh" ]; then
        "${meta_repo}/bin/workvm-ensure-mise-node.sh" || true
    fi

>>>>>>> experiment/host-cards-no-vm
    workvm_host_card_log "MCP → ~/.cursor/mcp.json + proxy :47331"
    workvm_apply_cursor_permissions "$meta_repo" || true
    # Resume + agent sandbox: MCP merge may fail writing ~/.cursor while olie-flow-ai
    # already works in the chat. Soft-fail when dest already has servers.
    if ! workvm_apply_mcp "$meta_repo" "olie" "$project_dir"; then
        if [ -f "$dest" ] && python3 - "$dest" <<'PY'
import json, sys
try:
    data = json.load(open(sys.argv[1], encoding="utf-8"))
except Exception:
    raise SystemExit(1)
servers = data.get("mcpServers") or {}
raise SystemExit(0 if servers else 1)
PY
        then
            workvm_host_card_log "aviso: MCP merge falhou (sandbox?); mantendo $dest existente"
        else
            return 1
        fi
    fi
    if ! workvm_sync_olie_mcp_proxy "$meta_repo"; then
        if ss -ltn 2>/dev/null | grep -q ':47331'; then
            workvm_host_card_log "aviso: proxy MCP sync falhou; :47331 já escuta — seguindo"
        else
            return 1
        fi
    fi

<<<<<<< HEAD
    # WorkVM: Boost→olie-api-main, Playwright→olie-e2e. Host-card: wrappers.
    if [ "$project" = "olie" ] && [ -f "$dest" ]; then
        WORKVM_HC_MCP_DEST="$dest" \
            WORKVM_HC_BOOST_WRAPPER="${meta_repo}/bin/workvm-host-card-boost-mcp.sh" \
            WORKVM_HC_PW_WRAPPER="${meta_repo}/bin/workvm-host-card-playwright-mcp.sh" \
=======
    # Login stack: Boost→olie-api-main, Playwright→olie-e2e. Host-card: wrappers.
    # Playwright só com front no stack (sobe olie-e2e); back-only → omitir do
    # mcp.json (senão Cursor fica em loading 180s num container que não existe).
    # PrimeVue → workvm-primevue-mcp.sh (npx absoluto + ensure mise).
    if [ "$project" = "olie" ] && [ -f "$dest" ]; then
        stack_groups=""
        want_e2e=0
        if [ -n "$id" ]; then
            stack_groups="$(python3 -c "import json;print(' '.join(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('stack_groups') or []))" 2>/dev/null || true)"
            case " ${stack_groups} " in
                *" front "*|*" frontend "*) want_e2e=1 ;;
            esac
        fi
        WORKVM_HC_MCP_DEST="$dest" \
            WORKVM_HC_BOOST_WRAPPER="${meta_repo}/bin/workvm-host-card-boost-mcp.sh" \
            WORKVM_HC_PW_WRAPPER="${meta_repo}/bin/workvm-host-card-playwright-mcp.sh" \
            WORKVM_HC_PV_WRAPPER="${meta_repo}/bin/workvm-primevue-mcp.sh" \
            WORKVM_HC_WANT_E2E="$want_e2e" \
>>>>>>> experiment/host-cards-no-vm
            python3 <<'PY'
import json, os
from pathlib import Path
dest = Path(os.environ["WORKVM_HC_MCP_DEST"])
boost_w = os.environ["WORKVM_HC_BOOST_WRAPPER"]
pw_w = os.environ["WORKVM_HC_PW_WRAPPER"]
<<<<<<< HEAD
=======
pv_w = os.environ["WORKVM_HC_PV_WRAPPER"]
want_e2e = os.environ.get("WORKVM_HC_WANT_E2E", "0") == "1"
>>>>>>> experiment/host-cards-no-vm
data = json.loads(dest.read_text(encoding="utf-8"))
servers = data.setdefault("mcpServers", {})
boost = servers.get("laravel-boost")
if isinstance(boost, dict):
    boost["command"] = boost_w
    boost["args"] = []
    servers["laravel-boost"] = boost
<<<<<<< HEAD
pw = servers.get("playwright")
if isinstance(pw, dict):
    # Container olie-e2e do card (pointer); wrapper = workvm-playwright-mcp
    pw["command"] = pw_w
    pw["args"] = []
    servers["playwright"] = pw
=======
pv = servers.get("primevue")
if isinstance(pv, dict) or pv is None:
    servers["primevue"] = {"command": pv_w, "args": []}
if want_e2e:
    pw = servers.get("playwright")
    if isinstance(pw, dict):
        pw["command"] = pw_w
        pw["args"] = []
        servers["playwright"] = pw
    else:
        servers["playwright"] = {"command": pw_w, "args": []}
else:
    servers.pop("playwright", None)
>>>>>>> experiment/host-cards-no-vm
dest.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PY
        if [ -n "$id" ]; then
            workvm_host_card_set_boost_container "$id"
<<<<<<< HEAD
            workvm_host_card_set_e2e_container "$id"
            workvm_host_card_log "laravel-boost → hc-${id}-app-1"
            workvm_host_card_log "playwright → hc-${id}-olie-e2e-1"
=======
            workvm_host_card_log "laravel-boost → hc-${id}-app-1"
            if [ "$want_e2e" -eq 1 ]; then
                workvm_host_card_set_e2e_container "$id"
                workvm_host_card_log "playwright → hc-${id}-olie-e2e-1"
            else
                workvm_host_card_log "playwright omitido (stack back-only; add --group front)"
            fi
            workvm_host_card_log "primevue → workvm-primevue-mcp.sh"
>>>>>>> experiment/host-cards-no-vm
        fi
    fi
}

<<<<<<< HEAD
# Clone/pull CLONE_REPOS do project.conf (mesmo conjunto da WorkVM).
=======
# Shared heal (card + sandbox). Prefer workvm_host_card_log when available.
# shellcheck source=docker-stale-network.sh
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/docker-stale-network.sh"
WORKVM_DOCKER_HEAL_LOG=workvm_host_card_log

# Wrappers estáveis (shared-data e ensure hooks).
# Uso: workvm_host_card_heal_stale_network_endpoints <net_name> <container>…
workvm_host_card_heal_stale_network_endpoints() {
    workvm_docker_heal_stale_network_endpoints "$@"
}

# Uso: workvm_host_card_heal_card_stack_networks <compose_project> [shared_net…]
workvm_host_card_heal_card_stack_networks() {
    workvm_docker_heal_compose_stack_networks "$@"
}

# Depois do clone/pull: se o working tree perdeu arquivos que o HEAD ainda tem
# (ex. rm em massa com pull pulado por branch ≠ project.conf), restaura do HEAD.
# Sem isso o Docker do Televisão (e reflink/vendor Olie) monta tree oco.
workvm_host_card_heal_clone_trees() {
    local project="$1"
    local meta_repo conf git_root line rel path candidate
    local -a markers
    meta_repo="$(workvm_host_card_meta_repo)"
    conf="${meta_repo}/${project}/project.conf"
    git_root="$(workvm_host_card_git_root)"
    [ -f "$conf" ] || return 0

    # shellcheck source=/dev/null
    source "${meta_repo}/lib/common.sh"
    # shellcheck source=/dev/null
    source "$conf"
    if ! declare -p CLONE_REPOS >/dev/null 2>&1 || [ "${#CLONE_REPOS[@]}" -eq 0 ]; then
        return 0
    fi

    for line in "${CLONE_REPOS[@]}"; do
        # shellcheck disable=SC2086
        set -- $line
        rel="${2:-}"
        [ -n "$rel" ] || continue
        case "$rel" in
            */docs|olie/docs) continue ;;
        esac
        path="${git_root}/${rel}"
        if [ ! -d "${path}/.git" ] && [ ! -f "${path}/.git" ]; then
            continue
        fi
        markers=()
        for candidate in composer.json composer.lock package.json \
            docker/entrypoint.sh artisan; do
            if git -C "$path" cat-file -e "HEAD:${candidate}" 2>/dev/null; then
                markers+=("$candidate")
            fi
        done
        [ "${#markers[@]}" -gt 0 ] || continue
        if ! workvm_ensure_repo_tracked_files "$path" "${markers[@]}"; then
            workvm_host_card_log "heal falhou (tree oco): $rel"
            return 1
        fi
    done
    return 0
}

# Clone/pull CLONE_REPOS do project.conf (mesmo conjunto do project-setup).
>>>>>>> experiment/host-cards-no-vm
workvm_host_card_ensure_clones() {
    local project="$1"
    local meta_repo conf
    meta_repo="$(workvm_host_card_meta_repo)"
    conf="${meta_repo}/${project}/project.conf"
    if [ ! -f "$conf" ]; then
        workvm_host_card_log "project.conf ausente: $conf (pula clones)"
        return 0
    fi
    # shellcheck source=/dev/null
    source "${meta_repo}/lib/common.sh"
    # shellcheck source=/dev/null
    source "$conf"
    if ! declare -p CLONE_REPOS >/dev/null 2>&1 || [ "${#CLONE_REPOS[@]}" -eq 0 ]; then
        return 0
    fi
    export GIT_ROOT="$(workvm_host_card_git_root)"
<<<<<<< HEAD
    workvm_host_card_log "CLONE_REPOS ($project) — clone/pull como na WorkVM"
    workvm_clone_project_repos "${CLONE_REPOS[@]}"
=======
    workvm_host_card_log "CLONE_REPOS ($project) — clone/pull como no project-setup"
    workvm_clone_project_repos "${CLONE_REPOS[@]}"
    workvm_host_card_heal_clone_trees "$project"
>>>>>>> experiment/host-cards-no-vm
}

# open PROJECT CODE: ensure + foca/abre o .code-workspace do card (não o clone ~/git/olie/api-main).
workvm_host_card_open() {
<<<<<<< HEAD
    local project="" code=""
=======
    local project="" code="" groups=""
>>>>>>> experiment/host-cards-no-vm
    while [ $# -gt 0 ]; do
        case "$1" in
            --project) project="$2"; shift 2 ;;
            --code) code="$2"; shift 2 ;;
<<<<<<< HEAD
            *)
                workvm_host_card_log "uso: open --project <…> --code <CODE>"
=======
            --groups) groups="$2"; shift 2 ;;
            *)
                workvm_host_card_log "uso: open --project <…> --code <CODE> [--groups back|front|back,front]"
>>>>>>> experiment/host-cards-no-vm
                return 2
                ;;
        esac
    done
    [ -n "$project" ] && [ -n "$code" ] || {
<<<<<<< HEAD
        workvm_host_card_log "uso: open --project <…> --code <CODE>"
        return 2
    }
    # ensure sem Cursor: fecha → conserta SCM visible → abre uma vez (evita 2× --new-window).
    WORKVM_HOST_CARD_OPEN_CURSOR=0 workvm_host_card_ensure --project "$project" --code "$code" || return $?
    local id workspace wt_api
    id="$(workvm_host_card_id "$project" "$code")"
=======
        workvm_host_card_log "uso: open --project <…> --code <CODE> [--groups back|front|back,front]"
        return 2
    }
    # ensure sem Cursor: fecha → conserta SCM visible → abre uma vez (evita 2× --new-window).
    local -a ensure_args=(--project "$project" --code "$code")
    [ -n "$groups" ] && ensure_args+=(--groups "$groups")
    WORKVM_HOST_CARD_OPEN_CURSOR=0 workvm_host_card_ensure "${ensure_args[@]}" || return $?
    local id workspace wt_api dir
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    # Belt: ensure/olie já synca via ensure_meta_clone; open em qualquer projeto com worktree/git.
    workvm_host_card_sync_meta_clone "$dir" || true
    # Card Spec antes da janela abrir: o agente já encontra a spec atualizada.
    workvm_host_card_refresh_card_spec "$project" "$code" "$dir" || true
>>>>>>> experiment/host-cards-no-vm
    workspace="$(python3 -c "import json;print(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('workspace') or '')" 2>/dev/null || true)"
    wt_api="$(python3 -c "import json;print(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('api_worktree') or '')" 2>/dev/null || true)"
    if [ -n "$workspace" ] && [ -f "$workspace" ]; then
        # shellcheck source=session.sh
        source "$(workvm_host_card_meta_repo)/lib/session.sh"
        workvm_close_cursor_workspace "$workspace" || true
        # Espera a janela sumir — senão o WAL do Cursor vivo anula o unhide do SCM.
        local _i
        for _i in 1 2 3 4 5 6 7 8 9 10; do
            if ! workvm_cursor_workspace_open "$workspace"; then
                break
            fi
            workvm_close_cursor_workspace "$workspace" || true
            sleep 0.3
        done
        workvm_host_card_ensure_scm_repos_visible "$workspace" "${wt_api:+$wt_api/api-main}"
        if [ "$project" = "olie" ]; then
            workvm_host_card_set_boost_container "$id"
            workvm_host_card_set_e2e_container "$id" 2>/dev/null || true
        fi
        workvm_open_cursor "$workspace" --new-window || true
<<<<<<< HEAD
=======
        # Startup do Cursor esconde workbench.scm.repositories; reaplicar ao vivo.
        workvm_host_card_reapply_scm_repos_visible "$workspace" "${wt_api:+$wt_api/api-main}"
>>>>>>> experiment/host-cards-no-vm
        printf 'workspace=%s\n' "$workspace"
        printf 'api_worktree=%s\n' "${wt_api}"
    fi
}

workvm_host_card_ensure() {
<<<<<<< HEAD
    local project="" code=""
=======
    local project="" code="" groups=""
>>>>>>> experiment/host-cards-no-vm
    while [ $# -gt 0 ]; do
        case "$1" in
            --project) project="$2"; shift 2 ;;
            --code) code="$2"; shift 2 ;;
<<<<<<< HEAD
=======
            --groups) groups="$2"; shift 2 ;;
>>>>>>> experiment/host-cards-no-vm
            *)
                workvm_host_card_log "flag desconhecida: $1"
                return 2
                ;;
        esac
    done
    if [ -z "$project" ] || [ -z "$code" ]; then
<<<<<<< HEAD
        workvm_host_card_log "uso: ensure --project <olie|locav|televisao|opbed> --code <CODE>"
=======
        workvm_host_card_log "uso: ensure --project <olie|locav|televisao|opbed|boilerplate-laravel|boilerplate-next|use-url-query|fabriciogferreira> --code <CODE> [--groups back|front|back,front]"
>>>>>>> experiment/host-cards-no-vm
        return 2
    fi
    if ! workvm_host_card_project_ok "$project"; then
        workvm_host_card_log "projeto inválido: $project"
        return 2
    fi

    local id dir port_base workspace compose_project resumed=0
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    compose_project="hc-${id}"
    mkdir -p "$(workvm_host_card_root)/${project}"

    if [ -f "$(workvm_host_card_meta_path "$project" "$id")" ]; then
        resumed=1
        port_base="$(python3 -c "import json;print(json.load(open('$(workvm_host_card_meta_path "$project" "$id")'))['port_base'])")"
        workvm_host_card_log "resume $id (port_base=$port_base)"
    else
        port_base="$(workvm_host_card_port_base "$id")"
        workvm_host_card_log "create $id (port_base=$port_base)"
    fi

<<<<<<< HEAD
    # Same clones as WorkVM project-setup (olie-fronts, backoffice, …).
    # Clone/pull warnings are non-fatal for resume (agent sandbox often cannot FETCH_HEAD).
    if ! workvm_host_card_ensure_clones "$project"; then
        if [ "$resumed" = "1" ]; then
            workvm_host_card_log "aviso: CLONE_REPOS falhou no resume — seguindo com worktree do card"
=======
    # Same clones as project-setup (olie-fronts, backoffice, …).
    # Clone/pull warnings are non-fatal for resume (agent sandbox often cannot FETCH_HEAD).
    if ! workvm_host_card_ensure_clones "$project"; then
        if [ "$resumed" = "1" ]; then
            workvm_host_card_log "aviso: CLONE_REPOS falhou no resume — seguindo com os clones do card"
>>>>>>> experiment/host-cards-no-vm
        else
            return 1
        fi
    fi
    # Antes do Cursor: MCP + proxy (VM fazia isso no project-start/login).
    if ! workvm_host_card_ensure_olie_mcp "$project" "$id"; then
        if [ "$resumed" = "1" ]; then
            workvm_host_card_log "aviso: MCP/proxy falhou no resume — seguindo (chat pode já ter olie-flow-ai)"
        else
            return 1
        fi
    fi
    workspace="$(workvm_host_card_write_workspace "$project" "$id" "$code")" || return 1

    workvm_host_card_meta_write "$project" "$code" "$id" "$dir" "$port_base" "$workspace" "$compose_project" || return 1
<<<<<<< HEAD
    # Compose/hook needs docker.sock. Agent sandbox hides it → clear signal for bridge.
=======
    # Clone meta para todo projeto (Olie também cria no prepare — idempotente).
    # Sem isto, Opbed/boilerplate/… abriam o ~/git ao vivo e dirty vazava entre janelas.
    mkdir -p "$dir"
    if ! workvm_host_card_ensure_meta_clone "$dir"; then
        workvm_host_card_log "clone meta falhou — workspace pode apontar ao ~/git ao vivo"
    fi
    # Override de stack (Olie): --groups / WORKVM_HOST_CARD_GROUPS → meta antes do hook.
    if [ -n "$groups" ]; then
        export WORKVM_HOST_CARD_GROUPS="$groups"
    fi
    # Compose/hook needs docker.sock. Distingue: sandbox do agent (sock oculto),
    # EACCES (fora do grupo docker), daemon parado — senão o hook mente "imagem ausente".
    if [ ! -S /var/run/docker.sock ]; then
        if pgrep -x dockerd >/dev/null 2>&1 \
            || systemctl is-active --quiet docker.socket 2>/dev/null; then
            workvm_host_card_log "WORKVM_AGENT_SANDBOX=1 docker.sock oculto (dockerd/socket vivo) — use required_permissions all ou workvm-host-card agent-ensure"
            return 75
        fi
        workvm_host_card_log "docker.sock ausente; inicie o Docker (systemctl enable --now docker.socket)"
        return 1
    fi
    if [ ! -r /var/run/docker.sock ] || [ ! -w /var/run/docker.sock ]; then
        workvm_host_card_log "sem acesso a /var/run/docker.sock (fora do grupo docker?). sudo usermod -aG docker \"\$USER\" e re-login"
        return 1
    fi
>>>>>>> experiment/host-cards-no-vm
    if ! workvm_host_card_run_hook "$project" ensure "$id" "$dir"; then
        if [ ! -S /var/run/docker.sock ] && pgrep -x dockerd >/dev/null 2>&1; then
            workvm_host_card_log "WORKVM_AGENT_SANDBOX=1 docker.sock oculto (dockerd vivo) — use required_permissions all ou workvm-host-card-agent-ensure"
            return 75
        fi
        return 1
    fi

<<<<<<< HEAD
=======
    # Hook persiste stack_groups (add --group front). Reaplica MCP para
    # registrar Playwright só depois do e2e existir no meta — o merge cedo
    # acima ainda via meta antigo (back-only) e omitia o server.
    if ! workvm_host_card_ensure_olie_mcp "$project" "$id"; then
        workvm_host_card_log "aviso: MCP pós-hook falhou — Playwright pode ficar omitido"
    fi

>>>>>>> experiment/host-cards-no-vm
    # Re-read compose_project after hook (olie/televisao may rewrite it).
    if [ -f "$(workvm_host_card_meta_path "$project" "$id")" ]; then
        compose_project="$(python3 -c "import json;print(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('compose_project','$compose_project'))")"
    fi

    # Depois do worktree: api-main no .code-workspace = path do card (não o clone).
    if [ "$project" = "olie" ]; then
        workvm_host_card_write_olie_e2e_path_rule "$dir" || true
    fi
<<<<<<< HEAD
=======
    # Rules/skills do overlay nos worktrees (depois do hook que os cria).
    workvm_host_card_apply_overlay_worktrees "$project" "$dir" || true
    # Sync de novo após o hook (Olie prepare pode ter recriado; outros só sync).
    workvm_host_card_ensure_meta_clone "$dir" || true
>>>>>>> experiment/host-cards-no-vm
    if ! workvm_host_card_bind_workspace_worktree "$project" "$workspace" "$dir"; then
        workvm_host_card_log "bind_workspace_worktree falhou (workspace pode ficar sem folders)"
    fi

    if [ "${WORKVM_HOST_CARD_OPEN_CURSOR:-1}" != "0" ] && [ -f "$workspace" ]; then
        # shellcheck source=session.sh
        source "$(workvm_host_card_meta_repo)/lib/session.sh"
        # Boost user-level: aponta para o card desta janela antes de abrir.
        if [ "$project" = "olie" ]; then
            workvm_host_card_set_boost_container "$id"
            workvm_host_card_set_e2e_container "$id" 2>/dev/null || true
        fi
        # Janela já aberta (colleague review / resume no próprio card): só foca.
        # Fechar+reabrir aqui derrubava o chat no meio do ensure (hack SCM).
        # O close+SCM fica no `workvm-host-card open`, quando o usuário pede.
        # Exceção: folders[] no disco (bug antigo / bind atrasado) — reabre senão
        # Explorer/SCM ficam vazios até o próximo `open`.
        local _folders_n=0
        _folders_n="$(python3 -c "import json;print(len(json.load(open('$workspace')).get('folders') or []))" 2>/dev/null || echo 0)"
        if workvm_cursor_workspace_open "$workspace" && [ "${_folders_n:-0}" -gt 0 ]; then
            workvm_focus_cursor_workspace "$workspace" || true
            workvm_host_card_log "Cursor já aberto para $(basename "$workspace") — focus (sem close)"
        else
            workvm_close_cursor_workspace "$workspace" || true
            workvm_host_card_ensure_scm_repos_visible "$workspace" "${dir}/worktree/api-main"
            # --new-window: two cards share front clones; without -n Cursor reuses one window.
            workvm_open_cursor "$workspace" --new-window \
                || workvm_host_card_log "Cursor não abriu (sem sessão gráfica?); workspace=$workspace"
<<<<<<< HEAD
=======
            workvm_host_card_reapply_scm_repos_visible "$workspace" "${dir}/worktree/api-main"
>>>>>>> experiment/host-cards-no-vm
        fi
    fi

    local dns_slug api_dns front_dns
    dns_slug="$(python3 -c "import json;print(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('dns_slug') or '')" 2>/dev/null || true)"
    if [ -z "$dns_slug" ]; then
        # shellcheck source=host-card-proxy.sh
        source "$(workvm_host_card_meta_repo)/lib/host-card-proxy.sh"
        dns_slug="$(workvm_host_card_dns_slug "$code")"
    fi
    api_dns="http://api.${dns_slug}.olie.localhost"
    front_dns="http://devframe.${dns_slug}.olie.localhost"

<<<<<<< HEAD
=======
    local stack_groups_out
    stack_groups_out="$(python3 -c "import json;print(' '.join(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('stack_groups') or []))" 2>/dev/null || true)"

>>>>>>> experiment/host-cards-no-vm
    printf 'id=%s\n' "$id"
    printf 'project=%s\n' "$project"
    printf 'code=%s\n' "$code"
    printf 'resumed=%s\n' "$resumed"
    printf 'port_base=%s\n' "$port_base"
    printf 'dns_slug=%s\n' "$dns_slug"
    printf 'api_url=http://127.0.0.1:%s\n' "$port_base"
    printf 'front_url=http://127.0.0.1:%s\n' "$((port_base + 1))"
    printf 'api_dns=%s\n' "$api_dns"
    printf 'front_dns=%s\n' "$front_dns"
    printf 'workspace=%s\n' "$workspace"
    printf 'compose_project=%s\n' "$compose_project"
<<<<<<< HEAD
    printf 'state_dir=%s\n' "$dir"
}

=======
    printf 'stack_groups=%s\n' "${stack_groups_out:-}"
    printf 'state_dir=%s\n' "$dir"
}

# add --group front|back: une ao meta.stack_groups e re-ensure (Olie).
# Problema: card aberto só com back; browser/e2e pedem front sem re-inferir.
workvm_host_card_add() {
    local project="" code="" group=""
    while [ $# -gt 0 ]; do
        case "$1" in
            --project) project="$2"; shift 2 ;;
            --code) code="$2"; shift 2 ;;
            --group) group="$2"; shift 2 ;;
            *)
                workvm_host_card_log "uso: add --project olie --code <CODE> --group front|back"
                return 2
                ;;
        esac
    done
    [ -n "$project" ] && [ -n "$code" ] && [ -n "$group" ] || {
        workvm_host_card_log "uso: add --project olie --code <CODE> --group front|back"
        return 2
    }
    if [ "$project" != "olie" ]; then
        workvm_host_card_log "add --group só implementado para olie (got $project)"
        return 2
    fi
    case "$group" in
        front|back|api|frontend) ;;
        *)
            workvm_host_card_log "grupo inválido: $group (use front|back)"
            return 2
            ;;
    esac
    local id meta existing merged
    id="$(workvm_host_card_id "$project" "$code")"
    meta="$(workvm_host_card_meta_path "$project" "$id")"
    if [ ! -f "$meta" ]; then
        workvm_host_card_log "card ausente: $id — rode ensure/open antes"
        return 1
    fi
    existing="$(python3 -c "import json;print(' '.join(json.load(open('$meta')).get('stack_groups') or ['back']))" 2>/dev/null || echo back)"
    # shellcheck source=/dev/null
    source "$(workvm_host_card_meta_repo)/olie/sandbox/host-card-ensure.sh"
    # shellcheck disable=SC2086
    merged="$(workvm_host_card_olie_normalize_stack_groups $existing $group)"
    workvm_host_card_log "add group=$group → stack_groups=$merged"
    WORKVM_HOST_CARD_OPEN_CURSOR=0 workvm_host_card_ensure --project "$project" --code "$code" --groups "$merged"
}

>>>>>>> experiment/host-cards-no-vm
workvm_host_card_status() {
    local project="" code=""
    while [ $# -gt 0 ]; do
        case "$1" in
            --project) project="$2"; shift 2 ;;
            --code) code="$2"; shift 2 ;;
            *)
                workvm_host_card_log "flag desconhecida: $1"
                return 2
                ;;
        esac
    done
    if [ -z "$project" ] || [ -z "$code" ]; then
        workvm_host_card_log "uso: status --project <…> --code <CODE>"
        return 2
    fi
    local id meta
    id="$(workvm_host_card_id "$project" "$code")"
    meta="$(workvm_host_card_meta_path "$project" "$id")"
    if [ ! -f "$meta" ]; then
        workvm_host_card_log "ausente: $id"
        return 1
    fi
    cat "$meta"
}

workvm_host_card_destroy() {
    local project="" code=""
    while [ $# -gt 0 ]; do
        case "$1" in
            --project) project="$2"; shift 2 ;;
            --code) code="$2"; shift 2 ;;
            *)
                workvm_host_card_log "flag desconhecida: $1"
                return 2
                ;;
        esac
    done
    if [ -z "$project" ] || [ -z "$code" ]; then
        workvm_host_card_log "uso: destroy --project <…> --code <CODE>"
        return 2
    fi
    local id dir meta workspace compose_project
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    meta="$(workvm_host_card_meta_path "$project" "$id")"
    if [ ! -f "$meta" ]; then
        workvm_host_card_log "já ausente: $id"
        return 0
    fi
    workspace="$(python3 -c "import json;print(json.load(open('$meta')).get('workspace',''))")"
    compose_project="$(python3 -c "import json;print(json.load(open('$meta')).get('compose_project',''))")"

    workvm_host_card_run_hook "$project" destroy "$id" "$dir" || true

    if [ -n "$compose_project" ] && command -v docker >/dev/null 2>&1; then
        # Best-effort: no Docker socket / empty project must not fail destroy.
        docker ps -aq --filter "label=com.docker.compose.project=${compose_project}" 2>/dev/null \
            | xargs -r docker rm -f >/dev/null 2>&1 || true
        docker network ls --format '{{.Name}}' 2>/dev/null \
            | grep -E "^${compose_project}" \
            | while read -r net; do docker network rm "$net" >/dev/null 2>&1 || true; done || true
    fi

<<<<<<< HEAD
    if [ -n "$workspace" ] && [ -f "$workspace" ]; then
        rm -f "$workspace"
    fi
    rm -rf "$dir"
    # Se o worktree remove falhou no meio, sobra entrada em .git/worktrees.
    if [ "$project" = "olie" ] && [ -d "$(workvm_host_card_git_root)/olie/api-main/.git" ]; then
        git -C "$(workvm_host_card_git_root)/olie/api-main" worktree prune 2>/dev/null || true
    fi
=======
    # Clone meta de qualquer projeto (Olie já remove no hook — idempotente).
    workvm_host_card_remove_meta_clone "$dir"

    if [ -n "$workspace" ] && [ -f "$workspace" ]; then
        rm -f "$workspace"
    fi
    workvm_host_card_rm_rf "$dir" || true
>>>>>>> experiment/host-cards-no-vm
    workvm_host_card_log "destroyed $id"

    # Pointers MCP não podem apontar para container já apagado.
    workvm_host_card_clear_mcp_pointers "$id"

    # Open Recent do Cursor ainda listava o .code-workspace apagado.
    if [ -n "$workspace" ]; then
        workvm_host_card_forget_cursor_workspace "$workspace"
    fi

    # Drop DNS routes for this card (meta already gone).
    # shellcheck source=host-card-proxy.sh
    source "$(workvm_host_card_meta_repo)/lib/host-card-proxy.sh"
    workvm_host_card_proxy_reload || true

    # Colleague review deixa api-main/olie-fronts na branch do card; volta à base.
    workvm_host_card_restore_clone_bases "$project" "$id" || true

    # Não fecha a janela Cursor: finish/finalize roda dentro dela — close no
    # meio do prompt dispara o diálogo “prompts running”. O humano fecha à mão.
    workvm_host_card_log "teardown ok ($id) — pode fechar manualmente a janela Cursor deste card"
    printf 'close_cursor=manual\n'
    printf 'hint=Pode fechar a janela Cursor deste card agora (não fechamos automaticamente).\n'
}

# Volta clones compartilhados à branch do project.conf (ex. develop).
# Problema: finish card limpava o host-card, mas api-main/olie-fronts ficavam
# na feature do review e o próximo card herdava o checkout errado.
workvm_host_card_restore_clone_bases() {
    local project="$1"
    local id="${2:-}"
    local meta_repo conf git_root line url rel branch path cur
    meta_repo="$(workvm_host_card_meta_repo)"
    conf="${meta_repo}/${project}/project.conf"
    git_root="$(workvm_host_card_git_root)"
    [ -f "$conf" ] || return 0

    # shellcheck source=/dev/null
    source "$conf"
    if ! declare -p CLONE_REPOS >/dev/null 2>&1 || [ "${#CLONE_REPOS[@]}" -eq 0 ]; then
        return 0
    fi

    for line in "${CLONE_REPOS[@]}"; do
        # "<url> <relative-path> <branch>"
        url=""
        rel=""
        branch=""
        # shellcheck disable=SC2086
        set -- $line
        url="${1:-}"
        rel="${2:-}"
        branch="${3:-}"
        [ -n "$rel" ] && [ -n "$branch" ] || continue
        # olie-docs-hands-off: nunca checkout no clone docs.
        case "$rel" in
            */docs|olie/docs) continue ;;
        esac
        path="${git_root}/${rel}"
        if [ ! -d "${path}/.git" ] && [ ! -f "${path}/.git" ]; then
            continue
        fi
        cur="$(git -C "$path" branch --show-current 2>/dev/null || true)"
        if [ "$cur" = "$branch" ]; then
            workvm_host_card_log "clone já em $branch: $rel"
            continue
        fi
        if ! git -C "$path" diff --quiet 2>/dev/null \
            || ! git -C "$path" diff --cached --quiet 2>/dev/null \
            || [ -n "$(git -C "$path" status --porcelain -uall 2>/dev/null | head -1)" ]; then
            workvm_host_card_log "stash local em $rel (antes de $branch) [$id]"
            git -C "$path" stash push -u -m "workvm-host-card destroy ${id:-?} → ${branch}" >/dev/null 2>&1 \
                || workvm_host_card_log "stash falhou em $rel — tentando checkout mesmo assim"
        fi
        workvm_host_card_log "checkout $branch ← $rel (era ${cur:-detached})"
        if git -C "$path" show-ref --verify --quiet "refs/heads/${branch}"; then
            git -C "$path" -c core.hooksPath=/dev/null checkout "$branch" >/dev/null 2>&1 \
                || workvm_host_card_log "checkout $branch falhou: $rel"
        elif git -C "$path" show-ref --verify --quiet "refs/remotes/origin/${branch}"; then
            git -C "$path" -c core.hooksPath=/dev/null checkout -B "$branch" "origin/${branch}" >/dev/null 2>&1 \
                || workvm_host_card_log "checkout origin/$branch falhou: $rel"
        else
            workvm_host_card_log "branch $branch ausente em $rel"
        fi
    done
}

# Limpa pointers Boost/Playwright se ainda apontam para este card.
workvm_host_card_clear_mcp_pointers() {
    local id="$1"
    local cfg boost e2e
    cfg="${XDG_CONFIG_HOME:-$HOME/.config}/workvm"
    boost="${cfg}/host-card-boost-container"
    e2e="${cfg}/host-card-e2e-container"
    if [ -f "$boost" ] && grep -q "hc-${id}-app-1" "$boost" 2>/dev/null; then
        rm -f "$boost"
        workvm_host_card_log "pointer boost limpo ($id)"
    fi
    if [ -f "$e2e" ] && grep -q "hc-${id}-olie-e2e-1" "$e2e" 2>/dev/null; then
        rm -f "$e2e"
        workvm_host_card_log "pointer e2e limpo ($id)"
    fi
}

# Remove workspaceStorage do Cursor que ainda referencia o .code-workspace.
# Problema: destroy apagava o arquivo, mas Open Recent / storage mantinha o path.
workvm_host_card_forget_cursor_workspace() {
    local workspace="$1"
    local storage uri
    storage="${XDG_CONFIG_HOME:-$HOME/.config}/Cursor/User/workspaceStorage"
    [ -d "$storage" ] || return 0
    workspace="$(realpath -m "$workspace" 2>/dev/null || echo "$workspace")"
    uri="file://${workspace}"
    WORKVM_HC_WS_URI="$uri" python3 - "$storage" <<'PY'
import json, os, shutil, sys
from pathlib import Path
root = Path(sys.argv[1])
uri = os.environ["WORKVM_HC_WS_URI"]
# also accept trailing variants
want = {uri, uri.rstrip("/")}
for d in root.iterdir():
    if not d.is_dir():
        continue
    meta = d / "workspace.json"
    if not meta.is_file():
        continue
    try:
        data = json.loads(meta.read_text(encoding="utf-8"))
    except Exception:
        continue
    w = data.get("workspace") or data.get("folder") or ""
    if w in want or w.rstrip("/") in want:
        shutil.rmtree(d, ignore_errors=True)
        print(f"workvm-host-card: Cursor workspaceStorage removido ({d.name})", file=sys.stderr)
PY
}

<<<<<<< HEAD
=======
# Quantos host-cards (meta.json) existem neste projeto.
workvm_host_card_count_project_metas() {
    local project="$1"
    local root n
    root="$(workvm_host_card_root)/${project}"
    if [ ! -d "$root" ]; then
        printf '0\n'
        return 0
    fi
    n="$(find "$root" -mindepth 2 -maxdepth 2 -type f -name meta.json 2>/dev/null | wc -l)"
    printf '%s\n' "$(printf '%s' "$n" | tr -d '[:space:]')"
}

# Para hc-*-data quando o último card do projeto fecha (libera RAM; volumes ficam).
workvm_host_card_stop_shared_data() {
    local project="$1"
    local root data_dir pname
    root="$(workvm_host_card_root)"
    case "$project" in
        olie)
            data_dir="${root}/olie/_shared-data"
            pname="hc-olie-data"
            ;;
        locav)
            data_dir="${root}/locav/_shared-data"
            pname="hc-locav-data"
            ;;
        televisao)
            data_dir="${root}/televisao/_shared-data"
            pname="hc-televisao-data"
            ;;
        opbed)
            data_dir="${root}/opbed/_shared-data"
            pname="hc-opbed-data"
            ;;
        boilerplate-laravel)
            data_dir="${root}/boilerplate-laravel/_shared-data"
            pname="hc-boilerplate-laravel-data"
            ;;
        *)
            return 0
            ;;
    esac
    if [ ! -d "$data_dir" ] || [ ! -f "$data_dir/compose.yaml" ]; then
        return 0
    fi
    workvm_host_card_log "shared data stop ($pname) — último card do projeto"
    (
        cd "$data_dir"
        set -a
        # shellcheck disable=SC1091
        [ -f .env ] && source .env
        set +a
        export COMPOSE_PROJECT_NAME="$pname"
        docker compose stop
    ) || true
}

# Para containers do card, fecha Cursor; se for o único meta do projeto, para shared data.
# Não apaga worktree/meta (≠ destroy). Problema: Stop só dava compose stop e deixava
# janela + hc-*-data vivos com 0 cards.
workvm_host_card_close() {
    local project="" code=""
    while [ $# -gt 0 ]; do
        case "$1" in
            --project) project="$2"; shift 2 ;;
            --code) code="$2"; shift 2 ;;
            *)
                workvm_host_card_log "flag desconhecida: $1"
                return 2
                ;;
        esac
    done
    if [ -z "$project" ] || [ -z "$code" ]; then
        workvm_host_card_log "uso: close --project <…> --code <CODE>"
        return 2
    fi
    if ! workvm_host_card_project_ok "$project"; then
        workvm_host_card_log "projeto inválido: $project"
        return 2
    fi

    local id dir meta workspace compose_dir pname n
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    meta="$(workvm_host_card_meta_path "$project" "$id")"
    if [ ! -f "$meta" ]; then
        workvm_host_card_log "card ausente: $id"
        return 1
    fi

    workspace="$(python3 -c "import json;print(json.load(open('$meta')).get('workspace') or '')")"
    compose_dir="$(python3 -c "import json;print(json.load(open('$meta')).get('compose_dir') or '')")"
    pname="$(python3 -c "import json;print(json.load(open('$meta')).get('compose_project') or '')")"
    [ -n "$compose_dir" ] || compose_dir="${dir}/compose"
    [ -n "$pname" ] || pname="hc-${id}"

    if [ -d "$compose_dir" ] && {
        [ -f "$compose_dir/compose.yaml" ] || [ -f "$compose_dir/compose.yml" ] \
            || [ -f "$compose_dir/docker-compose.yml" ] || [ -f "$compose_dir/compose.slim.yml" ]
    }; then
        workvm_host_card_log "compose stop ($pname)"
        (
            cd "$compose_dir"
            set -a
            # shellcheck disable=SC1091
            [ -f .env ] && source .env
            set +a
            export COMPOSE_PROJECT_NAME="$pname"
            docker compose --profile "*" stop 2>/dev/null \
                || docker compose stop 2>/dev/null \
                || true
        ) || true
    elif [ -n "$pname" ] && command -v docker >/dev/null 2>&1; then
        workvm_host_card_log "compose stop via project name ($pname)"
        docker compose -p "$pname" stop 2>/dev/null || true
    else
        workvm_host_card_log "sem compose do card — só Cursor / shared"
    fi

    n="$(workvm_host_card_count_project_metas "$project")"
    if [ "${n:-0}" -le 1 ]; then
        workvm_host_card_stop_shared_data "$project" || true
    else
        workvm_host_card_log "shared data mantido ($n cards em $project)"
    fi

    if [ -n "$workspace" ]; then
        # shellcheck source=session.sh
        source "$(workvm_host_card_meta_repo)/lib/session.sh"
        workvm_close_cursor_workspace "$workspace" || true
    fi

    workvm_host_card_log "closed $id"
    printf 'id=%s\n' "$id"
    printf 'shared_stopped=%s\n' "$([ "${n:-0}" -le 1 ] && echo 1 || echo 0)"
    printf 'cursor_closed=%s\n' "$([ -n "$workspace" ] && echo 1 || echo 0)"
}

>>>>>>> experiment/host-cards-no-vm
workvm_host_card_list() {
    local root
    root="$(workvm_host_card_root)"
    if [ ! -d "$root" ]; then
        return 0
    fi
    find "$root" -mindepth 3 -maxdepth 3 -name meta.json -print 2>/dev/null \
        | while read -r m; do
            python3 -c "import json;d=json.load(open('$m'));print(d.get('id','?'), d.get('project','?'), d.get('code','?'), d.get('port_base','?'))"
        done
}
