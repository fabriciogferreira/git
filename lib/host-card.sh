# Host card unit: state, workspace, ensure/destroy (jarvis; no libvirt guest).
# Problema: N cards no jarvis colidem sem id/porta/workspace próprios; a domain
# libvirt fazia isso de graça. Este helper é o contrato mínimo do
# host-cards-no-vm.md até o compose namespaced estar completo por projeto.

# shellcheck source=safe-fs.sh
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/safe-fs.sh"
# shellcheck source=private_test_repos.sh
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/private_test_repos.sh"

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

# Porcelain of staged + unstaged + untracked. Coverage/Mutation skip sandbox
# rsync only when this is empty. `--untracked-files=no` treated a new *Test.php
# as a clean tip, so Pest ran without the Via file (LCV-38).
workvm_host_card_worktree_dirty() {
    local repo="$1"
    git -C "$repo" status --porcelain --untracked-files=all 2>/dev/null || true
}

# Batimento enquanto um comando bloqueante roda (job de sandbox só devolve a
# saída no fim). Problema: mutation/coverage ficavam mudos por minutos e
# pareciam travados. Uso: start "rótulo" … comando … stop.
workvm_host_card_heartbeat_start() {
    local label="$1" every="${WORKVM_HEARTBEAT_S:-30}" t0=$SECONDS
    (
        while sleep "$every"; do
            workvm_host_card_log "ainda rodando ($((SECONDS - t0))s): $label"
        done
    ) &
    WORKVM_HEARTBEAT_PID=$!
}

workvm_host_card_heartbeat_stop() {
    [ -n "${WORKVM_HEARTBEAT_PID:-}" ] || return 0
    kill "$WORKVM_HEARTBEAT_PID" 2>/dev/null || true
    wait "$WORKVM_HEARTBEAT_PID" 2>/dev/null || true
    WORKVM_HEARTBEAT_PID=""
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
    local f base
    if [ -n "${WORKVM_HOST_CARD_MEM:-}" ] || [ -n "${WORKVM_HOST_CARD_CPUS:-}" ]; then
        workvm_host_card_log "teto de recurso: MEM=${WORKVM_HOST_CARD_MEM:-∅} CPUS=${WORKVM_HOST_CARD_CPUS:-∅}"
        return 0
    fi
    workvm_host_card_log "sem cpus/mem_limit — containers disputam o host (e2e mantém 15g)"
    for f in "$compose_dir"/compose.yaml "$compose_dir"/compose.*.yml; do
        [ -f "$f" ] || continue
        base="$(basename "$f")"
        # Playwright (olie-e2e / televisao-*-e2e): keep mem_limit like mut-* (15g).
        # Stripping here left Chromium uncapped and systemd-oomd killed Cursor.
        if [ "$base" = "compose.e2e-host.yml" ]; then
            continue
        fi
        # remove hard caps do slim/front (mem_limit / cpus)
        sed -i -E '/^[[:space:]]*(mem_limit|memswap_limit|cpus):/d' "$f"
    done
}

# Isolamento Olie por card: clone seletivo (repos.json) + meta-repo ~/git.
# Revisão produção: workspace só meta `git` (gui1); repos.json sticky.
# reflink/copy de vendor e node_modules a partir da base instalada.
# Problema: clonar todos os CLONE_REPOS no workspace injetava CLAUDE.md de
# backoffice/docs/landing/… em todo chat (~28K tokens só de Rules).
# Contrato: api-main + git (author/QA); produção → só git; demais via infer/expand.
# Uso: prepare no ensure; remove no destroy (antes do rm -rf do state dir).
# Código do card (ex. DOP-1273) → checkout da branch no clone (não na base).
# Clones (não `git worktree`): ver workvm_host_card_clone_repo.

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
    workvm_assert_safe_destructive_path "$dst" || return 1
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

# sha256 do composer.lock (determinístico p/ cache de vendor).
workvm_host_card_composer_lock_sha() {
    local api="$1"
    local lock="${api}/composer.lock"

    [ -f "$lock" ] || return 1
    sha256sum "$lock" | awk '{print $1}'
}

# Clone compartilhado da API Laravel por projeto de card (olie/locav/televisao).
workvm_host_card_project_api_base() {
    local project="$1"
    local git_root

    git_root="$(workvm_host_card_git_root)"
    case "$project" in
        olie) printf '%s/olie/api-main\n' "$git_root" ;;
        locav) printf '%s/locav/LocavApi\n' "$git_root" ;;
        televisao) printf '%s/televisao/televisao-api\n' "$git_root" ;;
        *)
            workvm_host_card_log "project_api_base: projeto sem API Laravel de card: $project"
            return 1
            ;;
    esac
}

# composer install no tree da API. $2 opcional: vendor fora da tree (cache/card).
# Mesmo núcleo do olie/post-clone.sh.
workvm_host_card_composer_install_api() {
    local api="$1"
    local vendor_dst="${2:-}"
    local install_cmd
    local -a vols

    [ -d "$api" ] || return 1
    install_cmd='composer install --ignore-platform-reqs --no-plugins --no-scripts --no-interaction && composer dump-autoload --optimize --no-plugins --ignore-platform-reqs'
    # Pest: dump de plugins só quando o projeto declara pestphp/pest.
    if grep -q 'pestphp/pest' "${api}/composer.lock" 2>/dev/null \
        || grep -q 'pestphp/pest' "${api}/composer.json" 2>/dev/null; then
        install_cmd="${install_cmd} && composer pest:dump-plugins --no-interaction"
    fi

    vols=(-v "$(cd "$api" && pwd):/var/www/html")
    if [ -n "$vendor_dst" ]; then
        mkdir -p "$vendor_dst"
        vols+=(-v "$(cd "$vendor_dst" && pwd):/var/www/html/vendor")
    fi

    docker run --rm \
        -u "1000:1000" \
        "${vols[@]}" \
        -w /var/www/html \
        laravelsail/php84-composer:latest \
        bash -c "$install_cmd"
}

# Vendor no clone base: reusa se stamp == sha do lock; senão composer install
# e grava stamp. Cards com o mesmo lock copiam este vendor.
workvm_host_card_ensure_base_vendor() {
    local api="$1"
    local lock_sha stamp vendor

    [ -d "$api" ] || {
        workvm_host_card_log "API base ausente: $api"
        return 1
    }
    [ -f "${api}/composer.lock" ] || {
        workvm_host_card_log "composer.lock ausente em $api"
        return 1
    }

    lock_sha="$(workvm_host_card_composer_lock_sha "$api")" || return 1
    vendor="${api}/vendor"
    stamp="${vendor}/.workvm-lock-sha"

    if [ -f "${vendor}/autoload.php" ] && [ -f "$stamp" ] \
        && [ "$(cat "$stamp" 2>/dev/null || true)" = "$lock_sha" ]; then
        workvm_host_card_log "vendor base ok (lock $lock_sha)"
        return 0
    fi

    if [ -f "${vendor}/autoload.php" ] && [ -f "$stamp" ]; then
        workvm_host_card_log "vendor base stale (lock mudou) — composer install"
    elif [ -f "${vendor}/autoload.php" ]; then
        workvm_host_card_log "vendor base sem stamp — composer install"
    else
        workvm_host_card_log "vendor ausente na base — composer install"
    fi

    workvm_host_card_composer_install_api "$api" || {
        workvm_host_card_log "composer install falhou em $api"
        return 1
    }

    [ -f "${vendor}/autoload.php" ] || {
        workvm_host_card_log "vendor/autoload.php ausente após composer install"
        return 1
    }
    printf '%s\n' "$lock_sha" >"$stamp" || return 1
    workvm_host_card_log "vendor base instalado (lock $lock_sha)"
}

workvm_host_card_vendor_stamp_ok() {
    local vendor="$1"
    local lock_sha="$2"
    [ -f "${vendor}/autoload.php" ] && [ -f "${vendor}/.workvm-lock-sha" ] \
        && [ "$(cat "${vendor}/.workvm-lock-sha" 2>/dev/null || true)" = "$lock_sha" ]
}

# Cache por sha do composer.lock: cards atrás da develop não herdam vendor novo.
workvm_host_card_vendor_cache_dir() {
    local lock_sha="$1"
    printf '%s/vendor-cache/%s\n' "$(workvm_host_card_root)" "$lock_sha"
}

# Acha vendor já instalado para este lock (cache ou outro card).
workvm_host_card_find_vendor_for_lock() {
    local lock_sha="$1"
    local skip_vendor="${2:-}"
    local cache stamp vendor

    cache="$(workvm_host_card_vendor_cache_dir "$lock_sha")"
    if workvm_host_card_vendor_stamp_ok "$cache" "$lock_sha"; then
        printf '%s\n' "$cache"
        return 0
    fi

    shopt -s nullglob
    for stamp in "$(workvm_host_card_root)"/*/*/vendor/.workvm-lock-sha; do
        vendor="$(dirname "$stamp")"
        [ "$vendor" = "$skip_vendor" ] && continue
        if workvm_host_card_vendor_stamp_ok "$vendor" "$lock_sha"; then
            shopt -u nullglob
            printf '%s\n' "$vendor"
            return 0
        fi
    done
    shopt -u nullglob
    return 1
}

# Garante vendor-cache/<lock> para um composer.lock que não é o da base.
workvm_host_card_ensure_lock_vendor() {
    local api="$1"
    local lock_sha="$2"
    local skip_vendor="${3:-}"
    local cache found

    cache="$(workvm_host_card_vendor_cache_dir "$lock_sha")"
    if workvm_host_card_vendor_stamp_ok "$cache" "$lock_sha"; then
        workvm_host_card_log "vendor cache ok (lock $lock_sha)"
        printf '%s\n' "$cache"
        return 0
    fi

    if found="$(workvm_host_card_find_vendor_for_lock "$lock_sha" "$skip_vendor")"; then
        workvm_host_card_log "vendor cache ← $found (lock $lock_sha)"
        mkdir -p "$(dirname "$cache")"
        workvm_host_card_copy_heavy "$found" "$cache" || return 1
        printf '%s\n' "$lock_sha" >"${cache}/.workvm-lock-sha" || return 1
        printf '%s\n' "$cache"
        return 0
    fi

    workvm_host_card_log "vendor do lock do card — composer install ($lock_sha)"
    mkdir -p "$cache"
    workvm_host_card_composer_install_api "$api" "$cache" || {
        workvm_host_card_log "composer install falhou para lock $lock_sha"
        return 1
    }
    [ -f "${cache}/autoload.php" ] || {
        workvm_host_card_log "vendor/autoload.php ausente no cache $cache"
        return 1
    }
    printf '%s\n' "$lock_sha" >"${cache}/.workvm-lock-sha" || return 1
    printf '%s\n' "$cache"
}

# packages.php/services.php são gerados para o vendor montado. Troca de lock
# com cache antigo registra provider que o vendor novo/velho não tem
# (DOP-1140: Intervention\Image\ImageServiceProvider vs image 4.4.4).
workvm_host_card_clear_laravel_package_cache() {
    local api="$1"
    rm -f "${api}/bootstrap/cache/packages.php" "${api}/bootstrap/cache/services.php"
}

# composer install no vendor do card a partir do lock do worktree.
# A base (~/git/olie/api-main) segue develop; o card pode estar numa branch
# cujo lock ainda pede outro conjunto (ex. intervention/image 2.x vs 4.x).
workvm_host_card_composer_install_card_vendor() {
    local api="$1"
    local vendor="$2"
    local lock_sha stamp

    [ -f "${api}/composer.lock" ] || {
        workvm_host_card_log "composer.lock ausente em $api"
        return 1
    }
    lock_sha="$(workvm_host_card_composer_lock_sha "$api")" || return 1
    mkdir -p "$vendor"
    stamp="${vendor}/.workvm-lock-sha"

    workvm_host_card_composer_install_api "$api" "$vendor" || {
        workvm_host_card_log "composer install falhou no vendor do card ($api)"
        return 1
    }

    [ -f "${vendor}/autoload.php" ] || {
        workvm_host_card_log "vendor/autoload.php ausente após composer install do card"
        return 1
    }
    printf '%s\n' "$lock_sha" >"$stamp" || return 1
    workvm_host_card_log "vendor do card instalado pelo lock do worktree ($lock_sha)"
}

# Recusa vendor cujo stamp não é o sha do composer.lock do worktree do card.
workvm_host_card_assert_card_vendor_matches_lock() {
    local card_api="$1"
    local vendor="$2"
    local lock_sha stamp

    lock_sha="$(workvm_host_card_composer_lock_sha "$card_api")" || return 1
    stamp="${vendor}/.workvm-lock-sha"
    if [ -f "${vendor}/autoload.php" ] && [ -f "$stamp" ] \
        && [ "$(cat "$stamp" 2>/dev/null || true)" = "$lock_sha" ]; then
        return 0
    fi
    workvm_host_card_log "vendor do card não bate com composer.lock do worktree — rode ensure"
    return 1
}

# Copia vendor → card; re-copia se stamp ≠ sha do lock **do card**.
# 4 args (src_api src_vendor dst_vendor card_api): stamp = lock do worktree;
# copia a base só se os locks coincidem, senão instala pelo lock do card.
workvm_host_card_sync_card_vendor() {
    local src_vendor dst_vendor lock_sha stamp
    local src_api card_api card_sha base_sha

    if [ "$#" -ge 4 ]; then
        src_api="$1"
        src_vendor="$2"
        dst_vendor="$3"
        card_api="$4"
        card_sha="$(workvm_host_card_composer_lock_sha "$card_api")" || return 1
        base_sha="$(workvm_host_card_composer_lock_sha "$src_api")" || return 1
        stamp="${dst_vendor}/.workvm-lock-sha"

        if [ -f "${dst_vendor}/autoload.php" ] && [ -f "$stamp" ] \
            && [ "$(cat "$stamp" 2>/dev/null || true)" = "$card_sha" ]; then
            workvm_host_card_log "vendor do card ok (lock $card_sha)"
            return 0
        fi

        if [ "$card_sha" != "$base_sha" ]; then
            workvm_host_card_log "lock do card diverge da base — composer install no vendor do card"
            workvm_host_card_composer_install_card_vendor "$card_api" "$dst_vendor" || return 1
            return 0
        fi

        lock_sha="$card_sha"
    else
        src_vendor="$1"
        dst_vendor="$2"
        lock_sha="$3"
    fi

    stamp="${dst_vendor}/.workvm-lock-sha"
    if [ -f "${dst_vendor}/autoload.php" ] && [ -f "$stamp" ] \
        && [ "$(cat "$stamp" 2>/dev/null || true)" = "$lock_sha" ]; then
        workvm_host_card_log "vendor do card ok (lock $lock_sha)"
        return 0
    fi

    if [ -d "$dst_vendor" ] && [ -n "$(ls -A "$dst_vendor" 2>/dev/null || true)" ]; then
        # rsync no mesmo inode: compose já monta SB_API_VENDOR. rm -rf troca o
        # diretório e o container em execução perde vendor/autoload.php.
        workvm_host_card_log "vendor do card stale/ausente stamp — re-copiando"
        workvm_assert_safe_destructive_path "$dst_vendor" || return 1
        rsync -a --delete "${src_vendor}/" "${dst_vendor}/" || return 1
    else
        workvm_host_card_copy_heavy "$src_vendor" "$dst_vendor" || return 1
    fi
    # Garantir stamp mesmo se a origem antiga não tinha (copy já traz se existir).
    if [ ! -f "${dst_vendor}/.workvm-lock-sha" ] \
        || [ "$(cat "${dst_vendor}/.workvm-lock-sha" 2>/dev/null || true)" != "$lock_sha" ]; then
        printf '%s\n' "$lock_sha" >"${dst_vendor}/.workvm-lock-sha" || return 1
    fi
}

# Vendor Olie do card segue o composer.lock do clone do card, não o da base.
# Base em develop (image 4.4.4) + branch antiga (2.7.2) quebrava o boot.
workvm_host_card_ensure_olie_card_vendor() {
    local src_api="$1"
    local wt_api="$2"
    local vendor_dst="$3"
    local base_sha card_sha src_vendor prev_stamp=""

    workvm_host_card_ensure_base_vendor "$src_api" || return 1
    base_sha="$(workvm_host_card_composer_lock_sha "$src_api")" || return 1
    card_sha="$(workvm_host_card_composer_lock_sha "$wt_api")" || {
        workvm_host_card_log "composer.lock ausente no api-main do card: $wt_api"
        return 1
    }

    if [ -f "${vendor_dst}/.workvm-lock-sha" ]; then
        prev_stamp="$(cat "${vendor_dst}/.workvm-lock-sha" 2>/dev/null || true)"
    fi

    if [ "$card_sha" = "$base_sha" ]; then
        src_vendor="${src_api}/vendor"
    else
        workvm_host_card_log "lock do card ≠ base — vendor do composer.lock do card"
        src_vendor="$(workvm_host_card_ensure_lock_vendor "$wt_api" "$card_sha" "$vendor_dst")" \
            || return 1
    fi

    workvm_host_card_sync_card_vendor "$src_vendor" "$vendor_dst" "$card_sha" || return 1
    if [ "$prev_stamp" != "$card_sha" ]; then
        workvm_host_card_clear_laravel_package_cache "$wt_api"
    fi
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

# Dump Card Spec do card (worktree do host-card, senão GIT_ROOT).
workvm_host_card_card_spec_dir() {
    local project="$1"
    local code="$2"
    local code_u id dir candidate

    code_u="$(workvm_host_card_board_code "$code")"
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    for candidate in \
        "${dir}/worktree/git/${project}/cards/${code_u}" \
        "$(workvm_host_card_git_root)/${project}/cards/${code_u}"; do
        if [ -f "${candidate}/media.md" ] || [ -f "${candidate}/prs.md" ]; then
            printf '%s\n' "$candidate"
            return 0
        fi
    done
    return 1
}

# Branch do PR atual no Card Spec. media.md (mais recente primeiro) dá a URL;
# prs.md dá `branch:`. Se o dump do PR falhou (gh 503) ou não trouxe a branch,
# consulta `gh pr view`.
# Problema: LCV-38 tinha PRs em feature/LCV-39-relatorio-vencimentos; resolve
# por código não achava nada. DL-102 tinha duas branches com o código
# (`…-locav-cards` e `…-relatorio-contabil-mensal`); o primeiro match ganhava
# e Gap/Open mediam o pacote antigo, não o PR 223/327.
workvm_host_card_branch_from_card_spec() {
    local project="$1"
    local code="$2"
    local repo="$3"
    local spec

    spec="$(workvm_host_card_card_spec_dir "$project" "$code" || true)"
    [ -n "$spec" ] || return 1
    python3 - "$spec" "$repo" <<'PY'
import json, re, subprocess, sys
from pathlib import Path

spec, repo = Path(sys.argv[1]), sys.argv[2]
side = {
    "LocavApi": "back",
    "locav-front": "front",
    "televisao-api": "back",
    "televisao-front": "front",
}.get(repo)
if not side:
    raise SystemExit(1)

media = spec / "media.md"
prs = spec / "prs.md"
if not media.is_file():
    raise SystemExit(1)

text = media.read_text(encoding="utf-8")
pat = re.compile(
    rf"Campo <b>Pull Request \({side}\)</b> alterada de .*? para <b>(https://github.com/[^<]+)</b>",
    re.I,
)
match = pat.search(text)
if not match:
    raise SystemExit(1)
url = match.group(1).rstrip("/")
pr = re.search(r"/([^/]+)/([^/]+)/pull/(\d+)$", url)
if not pr:
    raise SystemExit(1)

if prs.is_file():
    header = f"## {pr.group(1)}/{pr.group(2)}#{pr.group(3)}"
    body = prs.read_text(encoding="utf-8")
    idx = body.find(header)
    if idx >= 0:
        chunk = body[idx:]
        nxt = chunk.find("\n## ", 1)
        if nxt > 0:
            chunk = chunk[:nxt]
        branch = re.search(r"- branch: `([^`]+)`", chunk)
        if branch:
            print(branch.group(1))
            raise SystemExit(0)

try:
    raw = subprocess.check_output(
        ["gh", "pr", "view", url, "--json", "headRefName"],
        stderr=subprocess.DEVNULL,
        timeout=30,
    )
except (OSError, subprocess.SubprocessError):
    raise SystemExit(1)
name = (json.loads(raw).get("headRefName") or "").strip()
if not name:
    raise SystemExit(1)
print(name)
PY
}

# Branch do produto no clone do card: PR atual do Card Spec, senão nome com o código.
workvm_host_card_resolve_repo_branch() {
    local project="$1"
    local code="$2"
    local repo="$3"
    local src="$4"
    local path="${5:-}"
    local branch=""

    branch="$(workvm_host_card_branch_from_card_spec "$project" "$code" "$repo" || true)"
    if [ -z "$branch" ] && [ -n "$src" ]; then
        branch="$(workvm_host_card_resolve_card_branch "$src" "$code" || true)"
    fi
    if [ -z "$branch" ] && [ -n "$path" ]; then
        branch="$(workvm_host_card_resolve_card_branch "$path" "$code" || true)"
    fi
    [ -n "$branch" ] || return 1
    printf '%s\n' "$branch"
}

# Compat: nome antigo usado em logs/chamadas.
workvm_host_card_resolve_api_card_branch() {
    workvm_host_card_resolve_card_branch "$@"
}

# Checkout da branch do card no clone do card (não mexe na base).
# Com origin/<branch>: alinha o tip local a origin (rebase/force-push do autor).
# Sem origin: branch local do clone → branch local da base (nunca deu push).
# Problema: "já em $branch" early-return deixava ahead/behind pós-rebase e a
# colleague review lia commits velhos; Open/ensure parecia ok.
workvm_host_card_checkout_card_branch() {
    local dst="$1"
    local src="$2"
    local code="$3"
    local name branch cur want have

    [ -n "$code" ] || return 0
    if [ ! -d "$dst" ] || { [ ! -d "${dst}/.git" ] && [ ! -f "${dst}/.git" ]; }; then
        return 0
    fi
    name="$(basename "$dst")"

    # PR do Card Spec vence o match por código (duas branches DL-102-*).
    branch="$(workvm_host_card_resolve_repo_branch \
        "$(basename "$(dirname "$src")")" "$code" "$name" "$src" "$dst" || true)"
    if [ -z "$branch" ]; then
        workvm_host_card_log "$name: sem branch com $code — clone em HEAD"
        return 0
    fi

    # seal_clone / fetch_base já refrescaram origin/* na base → dst.
    if ! git -C "$dst" show-ref --verify --quiet "refs/remotes/origin/${branch}"; then
        git -C "$dst" fetch --quiet "$src" \
            "+refs/remotes/origin/${branch}:refs/remotes/origin/${branch}" 2>/dev/null || true
    fi

    if git -C "$dst" show-ref --verify --quiet "refs/remotes/origin/${branch}"; then
        want="$(git -C "$dst" rev-parse "origin/${branch}")"
        have="$(git -C "$dst" rev-parse "refs/heads/${branch}" 2>/dev/null || true)"
        cur="$(git -C "$dst" branch --show-current 2>/dev/null || true)"
        if [ "$cur" = "$branch" ] && [ -n "$have" ] && [ "$have" = "$want" ]; then
            workvm_host_card_log "$name já em $branch (= origin)"
            return 0
        fi
        if declare -F workvm_mcp_prepare_repo_pull >/dev/null; then
            workvm_mcp_prepare_repo_pull "$dst"
        fi
        if [ -n "$(git -C "$dst" status --porcelain 2>/dev/null)" ]; then
            workvm_host_card_log "stash local em $name (antes de alinhar origin/${branch})"
            git -C "$dst" stash push -u -m "workvm-host-card: align ${branch} to origin" >/dev/null 2>&1 \
                || workvm_host_card_log "stash falhou em $name (seguindo reset)"
        fi
        workvm_host_card_log "$name → $branch (origin/${branch})"
        git -C "$dst" checkout -B "$branch" "origin/${branch}" \
            || workvm_host_card_log "checkout -B $branch falhou em $name"
        if declare -F workvm_reapply_skip_worktree_repo >/dev/null; then
            workvm_reapply_skip_worktree_repo "$dst"
        fi
        return 0
    fi

    cur="$(git -C "$dst" branch --show-current 2>/dev/null || true)"
    if [ "$cur" = "$branch" ]; then
        workvm_host_card_log "$name já em $branch (sem origin — tip local)"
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
    else
        workvm_host_card_log "$name: branch $branch sumiu após resolve"
    fi
}

# Branch padrão do projeto. Televisão e Locav integram em preview.
workvm_host_card_default_branch() {
    case "$1" in
        televisao|locav) printf '%s\n' preview ;;
        olie) printf '%s\n' develop ;;
        *) return 1 ;;
    esac
}

# Product repos cloned per card (Olie already does this in prepare_olie_isolation).
workvm_host_card_product_repos() {
    case "$1" in
        locav) printf '%s\n' LocavApi locav-front ;;
        televisao) printf '%s\n' televisao-api televisao-front televisao-meet-front televisao-meet-core ;;
        *) return 1 ;;
    esac
}

# Align the card's product clones. Live ~/git/<project> stays the login base.
# Problema: o clone compartilhado ficava na branch de outro card (TV-41 mediu
# meet-front em refactor/TV-289-...). Checkout no clone ao vivo também trocava
# a branch de todas as janelas Locav/Televisão. Cada card tem clone em worktree/.
workvm_host_card_align_shared_branches() {
    local project="$1"
    local code="$2"
    local git_root default repo path src branch cur target want have id dir
    local -a repos=()

    case "$project" in
        televisao) repos=(televisao-api televisao-front televisao-meet-front televisao-meet-core) ;;
        locav) repos=(LocavApi locav-front) ;;
        *) return 0 ;;
    esac
    [ -n "$code" ] || return 0
    default="$(workvm_host_card_default_branch "$project")" || return 0
    git_root="$(workvm_host_card_git_root)"
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    workvm_host_card_prepare_product_isolation "$project" "$dir" "$code" || true

    for repo in "${repos[@]}"; do
        src="${git_root}/${project}/${repo}"
        path="${dir}/worktree/${repo}"
        if [ ! -d "${path}/.git" ] && [ ! -f "${path}/.git" ]; then
            continue
        fi
        if [ -d "${src}/.git" ] || [ -f "${src}/.git" ]; then
            workvm_host_card_fetch_base "$src" || true
            workvm_host_card_seal_clone "$src" "$path"
        fi
        branch="$(workvm_host_card_resolve_repo_branch "$project" "$code" "$repo" "$src" "$path" || true)"
        if [ -n "$branch" ]; then
            target="$branch"
        else
            target="$default"
        fi
        cur="$(git -C "$path" branch --show-current 2>/dev/null || true)"
        want=""
        have="$(git -C "$path" rev-parse HEAD 2>/dev/null || true)"
        if git -C "$path" show-ref --verify --quiet "refs/remotes/origin/${target}"; then
            want="$(git -C "$path" rev-parse "origin/${target}")"
        fi
        if [ "$cur" = "$target" ] && { [ -z "$want" ] || [ "$have" = "$want" ]; }; then
            continue
        fi
        if [ -n "$(git -C "$path" status --porcelain 2>/dev/null)" ]; then
            workvm_host_card_log "stash local em $repo (antes de ${cur:-detached} → $target)"
            git -C "$path" stash push -u -m "workvm-host-card: ${cur:-detached} before ${target}" >/dev/null \
                || {
                    workvm_host_card_log "stash falhou em $repo — checkout mantido em $cur"
                    continue
                }
        fi
        if [ "$target" = "$default" ]; then
            if git -C "$path" show-ref --verify --quiet "refs/remotes/origin/${default}"; then
                workvm_host_card_log "$repo sem branch com $code → origin/$default"
                git -C "$path" checkout -B "$default" "origin/${default}" \
                    || workvm_host_card_log "checkout origin/$default falhou em $repo"
            elif git -C "$path" show-ref --verify --quiet "refs/heads/${default}"; then
                workvm_host_card_log "$repo sem branch com $code → $default"
                git -C "$path" checkout "$default" \
                    || workvm_host_card_log "checkout $default falhou em $repo"
            else
                workvm_host_card_log "$repo: branch padrão $default ausente"
            fi
            continue
        fi
        if git -C "$path" show-ref --verify --quiet "refs/remotes/origin/${target}"; then
            workvm_host_card_log "$repo → $target (origin/${target})"
            git -C "$path" checkout -B "$target" "origin/${target}" \
                || workvm_host_card_log "checkout $target falhou em $repo"
        elif git -C "$path" show-ref --verify --quiet "refs/heads/${target}"; then
            workvm_host_card_log "$repo → $target"
            git -C "$path" checkout "$target" \
                || workvm_host_card_log "checkout $target falhou em $repo"
        else
            workvm_host_card_log "$repo: branch $target ausente após resolve"
        fi
    done
}

# Busca todas as branches do origin da base (refspec explícito, sem mudar a config).
# Problema: a base ~/git/olie/api-main tinha refspec de uma branch só
# (+refs/heads/develop:refs/remotes/origin/develop); o `fetch origin` não trazia a
# branch do card, resolve_card_branch não achava nada e o clone caía em develop sem aviso.
workvm_host_card_fetch_base() {
    local src="$1"
    git -C "$src" fetch origin --prune --quiet "+refs/heads/*:refs/remotes/origin/*" 2>/dev/null
}

workvm_host_card_checkout_api_card_branch() {
    local dir="$1"
    local code="$2"
    workvm_host_card_fetch_base "$(workvm_host_card_api_src)" || true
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
        mkdir -p "${dst}/.git/info"
        cp -f "${src}/.git/info/exclude" "${dst}/.git/info/exclude"
    fi
}

# CLONE_GIT_EXCLUDES do project.conf → base ~/git + clones do card (ensure).
# Problema: o exclude só rodava no project-start da base; host-card clones
# (e bases que nunca rodaram start depois do conf) ficavam com storage/phpstan
# untracked após Typecheck. Idempotente; resume de clone também precisa.
workvm_host_card_apply_clone_git_excludes() {
    local project="$1"
    local dir="$2"
    local meta_repo conf git_root entry rel pattern base dest
    local -a excludes=()

    meta_repo="$(workvm_host_card_meta_repo)"
    conf="${meta_repo}/${project}/project.conf"
    [ -f "$conf" ] || return 0

    # shellcheck source=/dev/null
    source "${meta_repo}/lib/git.sh"

    # Isolate array from conf without clobbering caller CLONE_REPOS etc.
    mapfile -t excludes < <(
        bash -c 'CLONE_GIT_EXCLUDES=(); source "$1" >/dev/null; printf "%s\n" "${CLONE_GIT_EXCLUDES[@]}"' \
            bash "$conf"
    )
    [ "${#excludes[@]}" -gt 0 ] || return 0

    git_root="$(workvm_host_card_git_root)"
    for entry in "${excludes[@]}"; do
        [ -n "$entry" ] || continue
        rel="${entry%% *}"
        pattern="${entry#* }"
        if [ -z "$rel" ] || [ -z "$pattern" ] || [ "$rel" = "$pattern" ]; then
            workvm_host_card_log "CLONE_GIT_EXCLUDES inválida: $entry"
            continue
        fi
        base="$(basename "$rel")"
        dest="${git_root}/${rel}"
        if [ -d "${dest}/.git" ] || [ -f "${dest}/.git" ]; then
            workvm_git_exclude_add "$dest" "$pattern"
        fi
        dest="${dir}/worktree/${base}"
        if [ -d "${dest}/.git" ] || [ -f "${dest}/.git" ]; then
            workvm_git_exclude_add "$dest" "$pattern"
            workvm_host_card_log "exclude card ${base}: $pattern"
        fi
    done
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
    if [ ! -d "${src}/.git" ] && [ ! -f "${src}/.git" ]; then
        workvm_host_card_log "base não é git, skip: $src"
        return 1
    fi

    # Refs do origin atualizadas na base ANTES de clonar (o clone copia refs/remotes).
    if [ -n "$code" ]; then
        workvm_host_card_fetch_base "$src" \
            || workvm_host_card_log "fetch origin falhou em $name (refs locais)"
    fi

    if [ -e "${dst}/.git" ]; then
        workvm_host_card_log "clone já existe: $dst"
        # Refresh exclude/origin from base (PHPStan cache etc. added after first clone).
        workvm_host_card_seal_clone "$src" "$dst"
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

# Alinha o clone meta do card à branch main do ~/git ao vivo, sempre em `main`.
# Problema: open/ensure em card já criado deixava prompts/sandbox velhos no
# worktree/git (pasta do clone); updates no meta-repo não apareciam na janela do card.
# Shared-clone host-cards (locav/televisão/…): product folders live under
# ~/git/<project>/… so Cursor parent-walks to ~/git/.cursor/rules AND also
# loads worktree/git/.cursor/rules → 2× alwaysApply (token burn every chat).
# Silence alwaysApply on the card meta copy only (local skip-worktree).
# Olie keeps card meta alwaysApply — product clones sit under worktree/, no
# ~/git parent walk.
# Rules hidden while Locav/TV workspaces pointed at ~/git clones. Isolated
# worktrees no longer parent-walk ~/git, so the card meta copy must stay visible.
workvm_host_card_restore_meta_clone_always_apply() {
    local dir="$1"
    local wt hide_dir f base meta_repo n=0

    wt="${dir}/worktree/git"
    hide_dir="${wt}/.cursor/rules.hostcard-hidden"
    [ -d "$hide_dir" ] || return 0
    if ! declare -F workvm_git_unskip_worktree >/dev/null; then
        meta_repo="$(workvm_host_card_meta_repo)"
        if [ -f "${meta_repo}/lib/common.sh" ]; then
            # shellcheck source=common.sh
            source "${meta_repo}/lib/common.sh"
        elif [ -f "$(workvm_host_card_git_root)/lib/common.sh" ]; then
            # shellcheck source=/dev/null
            source "$(workvm_host_card_git_root)/lib/common.sh"
        fi
    fi
    mkdir -p "${wt}/.cursor/rules"
    shopt -s nullglob
    for f in "${hide_dir}"/*.mdc; do
        base="$(basename "$f")"
        if declare -F workvm_git_unskip_worktree >/dev/null; then
            workvm_git_unskip_worktree "$wt" ".cursor/rules/${base}" 2>/dev/null || true
        fi
        mv -f "$f" "${wt}/.cursor/rules/${base}"
        n=$((n + 1))
    done
    shopt -u nullglob
    if [ "$n" -gt 0 ]; then
        workvm_host_card_log "meta clone rules: ${n} .mdc restaurado(s) de .cursor/rules.hostcard-hidden"
    fi
}

workvm_host_card_silence_meta_clone_always_apply() {
    local dir="$1"
    local project="${2:-}"
    local wt rules_dir f meta_repo n=0

    wt="${dir}/worktree/git"
    if [ -z "$project" ] && [ -f "${dir}/meta.json" ]; then
        project="$(python3 -c "import json;print(json.load(open('${dir}/meta.json')).get('project') or '')" 2>/dev/null || true)"
    fi
    case "$project" in
        olie | locav | televisao | opbed | "")
            # Product clones sit under worktree/ (Olie/Locav/TV) or the card
            # workspace still needs alwaysApply on `git/`. Restore rules a
            # previous shared-clone ensure may have hidden — Opbed included:
            # hiding them left host-card-meta-repo-path unloaded and agents
            # wrote bare ~/git.
            workvm_host_card_restore_meta_clone_always_apply "$dir" || true
            return 0
            ;;
    esac
    [ -d "${wt}/.cursor/rules" ] || return 0

    if ! declare -F workvm_git_skip_worktree >/dev/null; then
        meta_repo="$(workvm_host_card_meta_repo)"
        if [ -f "${meta_repo}/lib/common.sh" ]; then
            # shellcheck source=common.sh
            source "${meta_repo}/lib/common.sh"
        elif [ -f "$(workvm_host_card_git_root)/lib/common.sh" ]; then
            # shellcheck source=/dev/null
            source "$(workvm_host_card_git_root)/lib/common.sh"
        else
            workvm_host_card_log "aviso: sem common.sh — não silenciar rules do meta clone"
            return 0
        fi
    fi

    # Cursor discovers every .mdc under each workspace root's .cursor/rules —
    # alwaysApply false / stubs still show as duplicate entries and often still
    # cost tokens. Move meta-clone .mdc out of .cursor/rules (local only) so
    # only ~/git/.cursor/rules is discovered (parent-walk from shared clones).
    rules_dir="${wt}/.cursor/rules"
    hide_dir="${wt}/.cursor/rules.hostcard-hidden"
    mkdir -p "$hide_dir"
    if declare -F workvm_git_exclude_add >/dev/null; then
        workvm_git_exclude_add "$wt" ".cursor/rules.hostcard-hidden/" 2>/dev/null || true
    fi
    shopt -s nullglob
    for f in "${rules_dir}"/*.mdc; do
        base="$(basename "$f")"
        workvm_git_unskip_worktree "$wt" "$f" 2>/dev/null || true
        mv -f "$f" "${hide_dir}/${base}"
        # Index still has the path; skip-worktree keeps status clean with file absent.
        workvm_git_skip_worktree "$wt" ".cursor/rules/${base}" 2>/dev/null || true
        n=$((n + 1))
    done
    shopt -u nullglob
    if [ "$n" -gt 0 ]; then
        workvm_host_card_log "meta clone rules: ${n} .mdc movido(s) p/ .cursor/rules.hostcard-hidden (evita 2× discovery)"
    fi
}

# host-card.sh não carrega common.sh; o CLI do card também não. Sem isto,
# prepare/reapply de skip-worktree não existem no sync do meta clone.
workvm_host_card_source_common() {
    local meta_repo

    if declare -F workvm_mcp_prepare_repo_pull >/dev/null; then
        return 0
    fi
    meta_repo="$(workvm_host_card_meta_repo)"
    if [ -f "${meta_repo}/lib/common.sh" ]; then
        # shellcheck source=common.sh
        source "${meta_repo}/lib/common.sh"
        return 0
    fi
    if [ -f "$(workvm_host_card_git_root)/lib/common.sh" ]; then
        # shellcheck source=/dev/null
        source "$(workvm_host_card_git_root)/lib/common.sh"
        return 0
    fi
    return 1
}

workvm_host_card_sync_meta_clone() {
    local dir="$1"
    local src wt live short card branch project
    src="$(workvm_host_card_meta_repo)"
    wt="${dir}/worktree/git"

    if [ ! -d "$wt" ] || { [ ! -d "${wt}/.git" ] && [ ! -f "${wt}/.git" ]; }; then
        return 0
    fi
    if [ ! -d "${src}/.git" ] && [ ! -f "${src}/.git" ]; then
        return 0
    fi

    live="$(git -C "$src" rev-parse --verify --quiet main)" \
        || { workvm_host_card_log "meta-repo sem branch main: $src"; return 1; }
    short="$(git -C "$src" log -1 --oneline main)"
    card="$(git -C "$wt" rev-parse --verify --quiet HEAD 2>/dev/null || true)"
    branch="$(git -C "$wt" symbolic-ref --short -q HEAD 2>/dev/null || true)"
    if [ "$card" = "$live" ] && [ "$branch" = "main" ]; then
        workvm_host_card_log "meta clone já em main $short"
        workvm_host_card_silence_meta_clone_always_apply "$dir" || true
        return 0
    fi
    workvm_host_card_log "meta clone → main $short (sync do meta ao vivo)"
    # Stubs MCP com skip-worktree deixam `git status` limpo, mas o checkout
    # aborta com "Entry … not uptodate" quando a main apaga ou muda o path
    # (DOP-1291: televisao-*-e2e/.cursor/mcp.json). Restaura HEAD no mesmo
    # inode e tira o bit antes do fetch/checkout; reaplica depois.
    workvm_host_card_source_common || true
    if declare -F workvm_mcp_prepare_repo_pull >/dev/null; then
        workvm_mcp_prepare_repo_pull "$wt"
    fi
    # Objetos da main viva entram por fetch local; checkout -B aponta `main` para
    # ela e tira o clone de qualquer detached HEAD legado. Tracked dirty no card
    # some; untracked (rascunho e2e) fica. -c core.hooksPath desliga hooks do ~/git
    # (checkout roda post-checkout).
    git -C "$wt" fetch --quiet "$src" main || return 1
    git -C "$wt" -c core.hooksPath=/dev/null checkout --quiet -f -B main FETCH_HEAD || return 1
    if declare -F workvm_reapply_skip_worktree_repo >/dev/null; then
        workvm_reapply_skip_worktree_repo "$wt"
    fi
    workvm_host_card_silence_meta_clone_always_apply "$dir" || true
}

# Meta-repo: sempre na branch main (não detached). O clone do card espelha a main
# do ~/git ao vivo. Todo host-card (Olie e demais): sem isto, N janelas abrem o
# mesmo ~/git e o SCM/Explorer mostra dirty de outro card. Push do card segue por
# origin (`git push origin main`), ver rule host-card-meta-repo-path.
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

# Clone do meta-repo deste card (branch main, espelhando a main viva; ver sync_meta_clone).
workvm_host_card_ensure_meta_clone() {
    local dir="$1"
    local src wt
    src="$(workvm_host_card_meta_repo)"
    wt="${dir}/worktree/git"

    if [ ! -d "${src}/.git" ] && [ ! -f "${src}/.git" ]; then
        workvm_host_card_log "meta-repo não é git: $src"
        return 1
    fi
    if [ -e "${wt}/.git" ]; then
        workvm_host_card_sync_meta_clone "$dir" || return 1
        return 0
    fi
    # Dir órfão (sem .git) ou lixo de e2e root — limpar antes do clone.
    if [ -e "$wt" ]; then
        workvm_host_card_rm_rf "$wt" || return 1
    fi
    mkdir -p "$(dirname "$wt")"
    workvm_host_card_log "clone meta (git) @ main"
    git clone --quiet --local -- "$src" "$wt" || return 1
    workvm_host_card_seal_clone "$src" "$wt"
    workvm_host_card_sync_meta_clone "$dir" || return 1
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

# Card Spec no open: dump (projeto + Caderno + media) direto no clone meta do card
# (<dir>/worktree/git/<project>/cards/<CODE>). Só olie/locav/televisao (têm funil).
# Problema: o dump gravava em ~/git/<project>/cards (meta vivo) e depois copiava
# para o card, então README/project.md ficavam M no ~/git e no card a cada open.
# Sem worktree/git do card cai no ~/git (comportamento antigo).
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
    if [ -n "$dir" ] && [ -d "${dir}/worktree/git" ]; then
        cards_root="${dir}/worktree/git/${project}/cards"
    else
        cards_root="$(workvm_host_card_git_root)/${project}/cards"
    fi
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

    workvm_host_card_coalesce_card_spec_case "$cards_root" "$code_u"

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

# cards/<CODE> no meta clone do card (fallback: ~/git/olie/cards).
workvm_host_card_olie_cards_root() {
    local dir="${1:-}"
    if [ -n "$dir" ] && [ -d "${dir}/worktree/git" ]; then
        printf '%s\n' "${dir}/worktree/git/olie/cards"
    else
        printf '%s\n' "$(workvm_host_card_git_root)/olie/cards"
    fi
}

# Inferencer: card worktree when the clone already has the file, else live meta.
workvm_host_card_olie_repos_py() {
    local dir="${1:-}"
    local candidate
    if [ -n "$dir" ]; then
        candidate="${dir}/worktree/git/lib/host_card_repos.py"
        if [ -f "$candidate" ]; then
            printf '%s\n' "$candidate"
            return 0
        fi
    fi
    printf '%s\n' "$(workvm_host_card_meta_repo)/lib/host_card_repos.py"
}

# Card Spec em Revisão produção? Stdout: meta-only | product.
workvm_host_card_olie_workspace_mode() {
    local dir="$1"
    local code="$2"
    local cards_root git_root meta_repo mode

    cards_root="$(workvm_host_card_olie_cards_root "$dir")"
    git_root="$(workvm_host_card_git_root)"
    meta_repo="$(workvm_host_card_olie_repos_py "$dir")"
    mode="$(
        python3 "${meta_repo}" \
            --cards-dir "$cards_root" \
            --code "$code" \
            --git-root "$git_root" \
            --dry-run \
            --print workspace-mode 2>/dev/null || true
    )"
    case "$mode" in
        meta-only) printf 'meta-only\n' ;;
        *) printf 'product\n' ;;
    esac
}

# Resolve/escreve repos.json (api-main + PRs/branch/file/extras). Stdout: nomes.
# force_front=1 → inclui olie-fronts (stack front).
workvm_host_card_olie_resolve_repos() {
    local dir="$1"
    local code="$2"
    local force_front="${3:-0}"
    local extras="${4:-}"
    local cards_root git_root meta_repo py_args=() extra

    cards_root="$(workvm_host_card_olie_cards_root "$dir")"
    git_root="$(workvm_host_card_git_root)"
    meta_repo="$(workvm_host_card_olie_repos_py "$dir")"
    py_args=(
        "${meta_repo}"
        --cards-dir "$cards_root"
        --code "$code"
        --git-root "$git_root"
        --print names
    )
    [ "$force_front" = "1" ] && py_args+=(--force-front)
    for extra in $extras; do
        [ -n "$extra" ] || continue
        py_args+=(--extra "$extra")
    done
    python3 "${py_args[@]}"
}

# Lê repos.json (ou só api-main). Stdout: nomes separados por espaço.
workvm_host_card_olie_read_repos() {
    local dir="$1"
    local code="$2"
    local cards_root code_u path

    cards_root="$(workvm_host_card_olie_cards_root "$dir")"
    code_u="$(printf '%s' "$code" | tr '[:lower:]' '[:upper:]')"
    path="${cards_root}/${code_u}/repos.json"
    if [ -f "$path" ]; then
        python3 - "$path" <<'PY'
import json, sys
raw = json.load(open(sys.argv[1], encoding="utf-8"))
repos = raw.get("repos") or []
names = [r for r in repos if isinstance(r, str) and r.strip()]
if "api-main" not in names:
    names.insert(0, "api-main")
print(" ".join(names))
PY
        return 0
    fi
    printf 'api-main\n'
}

# Binário do agent headless (Grok Build / cursor-cli unificado).
workvm_host_card_olie_agent_bin() {
    if [ -n "${WORKVM_HOST_CARD_AGENT_BIN:-}" ] && [ -x "${WORKVM_HOST_CARD_AGENT_BIN}" ]; then
        printf '%s\n' "$WORKVM_HOST_CARD_AGENT_BIN"
        return 0
    fi
    if command -v agent >/dev/null 2>&1; then
        command -v agent
        return 0
    fi
    return 1
}

# Spec + infer (+ LLM se ambíguo) → repos.json. Não clona produto nem sobe compose.
# force_front=1 inclui olie-fronts. Stdout: nomes finais.
# Env: WORKVM_HOST_CARD_LLM_REPOS=auto|force|off (default auto).
# Revisão produção: não roda LLM; mantém repos.json sticky (workspace é meta-only no bind).
workvm_host_card_olie_discover_repos() {
    local dir="$1"
    local code="$2"
    local force_front="${3:-0}"
    local selected="" cards_root code_u meta_repo repos_py git_root
    local llm_mode decision reason agent_bin prompt_file out_file rc=0
    local llm_repos="" meta_cwd ws_mode

    meta_repo="$(workvm_host_card_meta_repo)"
    repos_py="$(workvm_host_card_olie_repos_py "$dir")"
    git_root="$(workvm_host_card_git_root)"

    workvm_host_card_ensure_meta_clone "$dir" || return 1
    workvm_host_card_refresh_card_spec olie "$code" "$dir" || true

    ws_mode="$(workvm_host_card_olie_workspace_mode "$dir" "$code")"
    if [ "$ws_mode" = "meta-only" ]; then
        selected="$(workvm_host_card_olie_read_repos "$dir" "$code" 2>/dev/null || true)"
        [ -n "$selected" ] || selected="api-main"
        workvm_host_card_log "discover skip LLM (Revisão produção) — sticky repos=$selected; workspace=meta-only"
        printf '%s\n' "$selected"
        return 0
    fi

    selected="$(workvm_host_card_olie_resolve_repos "$dir" "$code" "$force_front")" \
        || selected="api-main"
    [ -n "$selected" ] || selected="api-main"
    workvm_host_card_log "discover infer → $selected"

    cards_root="$(workvm_host_card_olie_cards_root "$dir")"
    code_u="$(printf '%s' "$code" | tr '[:lower:]' '[:upper:]')"
    llm_mode="${WORKVM_HOST_CARD_LLM_REPOS:-auto}"
    meta_cwd="${dir}/worktree/git"

    decision="$(
        python3 "$repos_py" \
            --cards-dir "$cards_root" \
            --code "$code_u" \
            --git-root "$git_root" \
            --dry-run \
            --llm-mode "$llm_mode" \
            --print ambiguous
    )" || decision='{"run":false,"reason":"ambiguous_check_failed"}'
    reason="$(python3 -c "import json,sys;print(json.loads(sys.argv[1]).get('reason') or '')" "$decision" 2>/dev/null || true)"
    if python3 -c "import json,sys;raise SystemExit(0 if json.loads(sys.argv[1]).get('run') else 1)" "$decision" 2>/dev/null; then
        workvm_host_card_log "discover LLM ($reason)"
        if ! agent_bin="$(workvm_host_card_olie_agent_bin)"; then
            workvm_host_card_log "aviso: agent CLI ausente — mantendo infer ($selected)"
            printf '%s\n' "$selected"
            return 0
        fi
        prompt_file="$(mktemp)"
        out_file="$(mktemp)"
        python3 "$repos_py" \
            --cards-dir "$cards_root" \
            --code "$code_u" \
            --git-root "$git_root" \
            --dry-run \
            --print prompt >"$prompt_file"
        set +e
        "$agent_bin" -p \
            --cwd "$meta_cwd" \
            --always-approve \
            --no-subagents \
            --disable-web-search \
            --max-turns "${WORKVM_HOST_CARD_LLM_MAX_TURNS:-6}" \
            --prompt-file "$prompt_file" \
            >"$out_file" 2>"${out_file}.err"
        rc=$?
        set -e
        if [ "$rc" -ne 0 ]; then
            workvm_host_card_log "aviso: agent LLM falhou (exit $rc) — mantendo infer"
            tail -n 20 "${out_file}.err" >&2 2>/dev/null || true
        else
            llm_repos="$(
                python3 - "$repos_py" "$out_file" <<'PY'
import importlib.util, sys
from pathlib import Path
spec = importlib.util.spec_from_file_location("host_card_repos", sys.argv[1])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
text = Path(sys.argv[2]).read_text(encoding="utf-8", errors="replace")
print(" ".join(mod.extract_repos_from_llm_text(text)))
PY
            )"
            if [ -n "$llm_repos" ]; then
                workvm_host_card_log "discover LLM repos → $llm_repos"
                selected="$(
                    WORKVM_HC_CARDS="$cards_root" WORKVM_HC_CODE="$code_u" \
                        WORKVM_HC_GIT_ROOT="$git_root" WORKVM_HC_FORCE_FRONT="$force_front" \
                        WORKVM_HC_LLM_REPOS="$llm_repos" WORKVM_HC_REPOS_PY="$repos_py" \
                        python3 <<'PY'
import importlib.util, os
from pathlib import Path
spec = importlib.util.spec_from_file_location("host_card_repos", os.environ["WORKVM_HC_REPOS_PY"])
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
extras = os.environ.get("WORKVM_HC_LLM_REPOS", "").split()
payload = mod.apply_llm_repos(
    cards_dir=Path(os.environ["WORKVM_HC_CARDS"]),
    code=os.environ["WORKVM_HC_CODE"],
    git_root=Path(os.environ["WORKVM_HC_GIT_ROOT"]),
    llm_repos=extras,
    force_front=os.environ.get("WORKVM_HC_FORCE_FRONT") == "1",
    write=True,
)
print(" ".join(payload.get("repos") or ["api-main"]))
PY
                )"
            else
                workvm_host_card_log "aviso: agent sem JSON de repos — mantendo infer"
            fi
        fi
        rm -f "$prompt_file" "$out_file" "${out_file}.err"
    else
        workvm_host_card_log "discover skip LLM ($reason)"
    fi

    [ -n "$selected" ] || selected="api-main"
    printf '%s\n' "$selected"
}

workvm_host_card_prepare_olie_isolation() {
    local dir="$1"
    local code="${2:-}"
    local wt_root wt_api vendor_dst src_api fronts_base fronts_wt line name src
    local nm_src nm_dst pkg
    local selected="" want=""

    wt_root="${dir}/worktree"
    wt_api="${wt_root}/api-main"
    vendor_dst="${dir}/vendor"
    src_api="$(workvm_host_card_api_src)"
    fronts_base="$(workvm_host_card_git_root)/olie/olie-fronts"
    fronts_wt="${wt_root}/olie-fronts"

    mkdir -p "$wt_root"

    workvm_host_card_ensure_meta_clone "$dir" || return 1

    # Allowlist: env (ensure hook) ou repos.json; fallback api-main.
    selected="${WORKVM_HC_OLIE_REPOS:-}"
    if [ -z "$selected" ] && [ -n "$code" ]; then
        selected="$(workvm_host_card_olie_read_repos "$dir" "$code")"
    fi
    [ -n "$selected" ] || selected="api-main"
    workvm_host_card_log "olie clones: $selected"

    while IFS= read -r line; do
        [ -n "$line" ] || continue
        name="${line%% *}"
        src="${line#* }"
        want=0
        case " $selected " in
            *" $name "*) want=1 ;;
        esac
        [ "$want" = "1" ] || continue
        if [ ! -d "$src" ]; then
            workvm_host_card_log "clone ausente na base, skip: $src"
            continue
        fi
        workvm_host_card_clone_repo "$src" "${wt_root}/${name}" "$code" \
            || workvm_host_card_log "clone do card falhou: $name"
    done < <(workvm_host_card_olie_repo_bases)

    if [ ! -d "$wt_api" ] || { [ ! -d "${wt_api}/.git" ] && [ ! -f "${wt_api}/.git" ]; }; then
        workvm_host_card_log "api-main (clone do card) obrigatório ausente: $wt_api"
        return 1
    fi
    workvm_host_card_ensure_base_vendor "$src_api" || return 1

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

    # vendor do card (compose bind); stamp = lock do clone do card, não da base.
    workvm_host_card_ensure_olie_card_vendor "$src_api" "$wt_api" "$vendor_dst" \
        || return 1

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

    # node_modules da base → clone olie-fronts (compose monta o worktree/).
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

    workvm_host_card_install_api_captainhook "$dir" || true
}

# Compat nome antigo (destroy hook / ensure).
workvm_host_card_prepare_api_isolation() {
    workvm_host_card_prepare_olie_isolation "$@"
}

workvm_host_card_remove_olie_isolation() {
    local dir="$1"
    local wt_root line name src wt

    wt_root="${dir}/worktree"

    workvm_host_card_remove_meta_clone "$dir"

    while IFS= read -r line; do
        [ -n "$line" ] || continue
        name="${line%% *}"
        src="${line#* }"
        wt="${wt_root}/${name}"
        [ -e "$wt" ] || continue
        workvm_host_card_log "remove clone do card: $name"
        workvm_host_card_remove_repo_dir "$src" "$wt"
    done < <(workvm_host_card_olie_repo_bases)

    workvm_host_card_rm_rf "${dir}/worktree" || true
    workvm_host_card_rm_rf "${dir}/vendor" || true
}

workvm_host_card_remove_api_isolation() {
    workvm_host_card_remove_olie_isolation "$@"
}

# Locav/Televisão: clone --local of each product repo into dir/worktree/<repo>.
# Same isolation as Olie. Live ~/git/<project>/<repo> stays the login base;
# Cursor and compose mount the card clone so two windows do not share HEAD.
workvm_host_card_prepare_product_isolation() {
    local project="$1"
    local dir="$2"
    local code="${3:-}"
    local git_root repo src dst required

    case "$project" in
        locav | televisao) ;;
        *) return 0 ;;
    esac
    git_root="$(workvm_host_card_git_root)"
    mkdir -p "${dir}/worktree"

    while IFS= read -r repo; do
        [ -n "$repo" ] || continue
        src="${git_root}/${project}/${repo}"
        dst="${dir}/worktree/${repo}"
        if [ ! -d "${src}/.git" ] && [ ! -f "${src}/.git" ]; then
            workvm_host_card_log "base ausente, skip: $src"
            continue
        fi
        workvm_host_card_clone_repo "$src" "$dst" "$code" || {
            workvm_host_card_log "clone do card falhou: $repo"
            return 1
        }
        if [ -f "${dst}/artisan" ]; then
            mkdir -p \
                "${dst}/storage/logs" \
                "${dst}/storage/framework/cache" \
                "${dst}/storage/framework/sessions" \
                "${dst}/storage/framework/views" \
                "${dst}/bootstrap/cache"
            if [ ! -f "${dst}/.env" ]; then
                if [ -f "${src}/.env" ]; then
                    cp -f "${src}/.env" "${dst}/.env"
                elif [ -f "${src}/.env.example" ]; then
                    cp -f "${src}/.env.example" "${dst}/.env"
                fi
            fi
        fi
        if [ -d "${src}/vendor" ]; then
            workvm_host_card_copy_heavy "${src}/vendor" "${dst}/vendor" \
                || workvm_host_card_log "copy vendor $repo falhou"
        fi
        if [ -d "${src}/node_modules" ]; then
            workvm_host_card_copy_heavy "${src}/node_modules" "${dst}/node_modules" \
                || workvm_host_card_log "copy node_modules $repo falhou"
        fi
    done < <(workvm_host_card_product_repos "$project")

    case "$project" in
        locav) required="LocavApi locav-front" ;;
        televisao) required="televisao-api televisao-front" ;;
    esac
    for repo in $required; do
        dst="${dir}/worktree/${repo}"
        if [ ! -d "${dst}/.git" ] && [ ! -f "${dst}/.git" ]; then
            workvm_host_card_log "clone do card obrigatório ausente: $dst"
            return 1
        fi
    done

    if [ -f "${dir}/meta.json" ]; then
        python3 - "${dir}/meta.json" "${dir}/worktree" <<'PY'
import json, sys
path, wt = sys.argv[1], sys.argv[2]
with open(path, encoding="utf-8") as f:
    meta = json.load(f)
meta["api_worktree"] = wt
with open(path, "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2)
    f.write("\n")
PY
    fi
    workvm_host_card_restore_meta_clone_always_apply "$dir" || true
}

workvm_host_card_normalize_code() {
    # DOP-1165 → dop-1165
    printf '%s' "$1" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9' '-' | sed -E 's/-+/-/g; s/^-//; s/-$//'
}

# Card Spec dumps to UPPERCASE dirs (actions/card-spec.sh). Menu/Open may store
# lowercase in cards.tsv — canonicalize so Gap/Pre-QA find the dump.
workvm_host_card_board_code() {
    printf '%s' "$1" | tr '[:lower:]' '[:upper:]'
}

# Skills/media sometimes mkdir cards/<code> lowercase while Card Spec dumps
# UPPERCASE (TV-16 vs tv-16). After dump, fold the lowercase sibling into UPPER
# so a prompt that opens the wrong case does not stop on "Spec incompleto".
# Usage: workvm_host_card_coalesce_card_spec_case <cards_root> <code>
workvm_host_card_coalesce_card_spec_case() {
    local cards_root="$1"
    local code="$2"
    local upper lower dest src path base dest_path child cbase
    [ -n "$cards_root" ] && [ -n "$code" ] || return 0
    upper="$(workvm_host_card_board_code "$code")"
    lower="$(printf '%s' "$upper" | tr '[:upper:]' '[:lower:]')"
    [ "$upper" != "$lower" ] || return 0
    src="${cards_root}/${lower}"
    dest="${cards_root}/${upper}"
    [ -d "$src" ] || return 0
    mkdir -p "$dest" || return 1

    for path in "$src"/*; do
        [ -e "$path" ] || continue
        base="$(basename "$path")"
        dest_path="${dest}/${base}"
        if [ -e "$dest_path" ]; then
            if [ -f "$path" ] && [ -f "$dest_path" ]; then
                rm -f -- "$path"
            elif [ -d "$path" ] && [ -d "$dest_path" ]; then
                for child in "$path"/*; do
                    [ -e "$child" ] || continue
                    cbase="$(basename "$child")"
                    if [ ! -e "${dest_path}/${cbase}" ]; then
                        mv -- "$child" "${dest_path}/${cbase}"
                    else
                        rm -f -- "$child" 2>/dev/null || true
                    fi
                done
                rmdir "$path" 2>/dev/null || true
            fi
        else
            mv -- "$path" "$dest_path"
        fi
    done

    if rmdir "$src" 2>/dev/null; then
        workvm_host_card_log "card spec coalesce: ${lower} → ${upper}"
    else
        workvm_host_card_log "aviso: sobrou ${src} após coalesce (conflito de nomes)"
    fi
    return 0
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

# Meta-repo do card (branch main). Agente edita aqui; ~/git é só runtime/bootstrap.
workvm_host_card_meta_worktree() {
    printf '%s/worktree/git\n' "$(workvm_host_card_dir "$1" "$2")"
}

# Carrega host-card-proxy.sh do worktree/git do card quando o arquivo existe.
# Problema: o hook do card já vem do worktree, mas ${meta_repo} ainda era ~/git
# — um fix de DNS no card não valia no próximo ensure.
workvm_host_card_source_proxy_lib() {
    local project="${1:-}"
    local id="${2:-}"
    local lib
    lib="$(workvm_host_card_meta_repo)/lib/host-card-proxy.sh"
    if [ -n "$project" ] && [ -n "$id" ]; then
        lib="$(workvm_host_card_prefer_meta_file "$project" "$id" \
            lib/host-card-proxy.sh "$lib")"
    fi
    # shellcheck source=/dev/null
    source "$lib"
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

workvm_host_card_port_base() {
    # Same formula as workvm_sandbox_port_base (stable 20000–29900).
    local id="$1"
    local hash
    hash=$(printf '%s' "$id" | cksum | awk '{ print $1 }')
    printf '%s\n' $((20000 + hash % 100 * 100))
}

workvm_host_card_project_ok() {
    case "$1" in
        olie|locav|televisao|opbed|boilerplate-laravel|boilerplate-next|use-url-query|fabriciogferreira) return 0 ;;
        *) return 1 ;;
    esac
}

# Funnel projects that use manager Mutation/Coverage (warm-pool bins).
workvm_host_card_mutation_coverage_project_ok() {
    case "$1" in
        olie|locav|televisao|opbed) return 0 ;;
        *) return 1 ;;
    esac
}

# Legacy helper; Coverage/Mutation bins default to 1 sandbox (Coverage nproc-1; Mutation min(nproc-1, 22)).
workvm_host_card_mutation_coverage_default_jobs() {
    : "$1"
    printf '%s\n' 1
}

# Dispara prewarm cov-<code>-i + mut-<code>-i em background (create only; gate synca depois).
# Problema: Coverage/Mutation frios ~90% wall em bootstrap (TIMINGS). Open não espera.
# Uso: workvm_host_card_sandbox_prewarm_kick <project> <code> [groups]
workvm_host_card_sandbox_prewarm_kick() {
    local project="$1"
    local code="$2"
    local groups="${3:-}"
    local id dir log_file bin meta_repo line
    if ! workvm_host_card_mutation_coverage_project_ok "$project"; then
        return 0
    fi
    if [ "${WORKVM_HOST_CARD_PREWARM:-1}" = "0" ]; then
        printf 'prewarm=skip reason=disabled\n'
        return 0
    fi
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    log_file="${dir}/sandbox-prewarm.log"
    meta_repo="$(workvm_host_card_meta_repo)"
    bin="${meta_repo}/bin/workvm-host-card-sandbox-prewarm"
    if [ ! -x "$bin" ]; then
        bin="$HOME/git/bin/workvm-host-card-sandbox-prewarm"
    fi
    if [ ! -x "$bin" ]; then
        printf 'prewarm=skip reason=no-bin\n'
        return 0
    fi
    mkdir -p "$dir" 2>/dev/null || true
    # Decisão rápida (skip vs would start) sem create.
    line="$("$bin" --project "$project" --code "$code" ${groups:+--groups "$groups"} --dry-run 2>/dev/null | tail -n 1 || true)"
    case "$line" in
        prewarm=skip*)
            printf '%s\n' "$line"
            return 0
            ;;
        prewarm=dry-run*)
            # Extrai n= do dry-run se presente
            local n_echo
            n_echo="$(printf '%s' "$line" | sed -n 's/.*cov_n=\([0-9][0-9]*\).*/\1/p')"
            [ -n "$n_echo" ] || n_echo="$(printf '%s' "$line" | sed -n 's/.*n=\([0-9][0-9]*\).*/\1/p')"
            [ -n "$n_echo" ] || n_echo="${WORKVM_HOST_CARD_PREWARM_COV_JOBS:-1}"
            printf 'prewarm=started n=%s log=%s\n' "$n_echo" "$log_file"
            (
                # shellcheck disable=SC2086
                nohup "$bin" --project "$project" --code "$code" ${groups:+--groups "$groups"} --worker \
                    >>"$log_file" 2>&1
            ) >/dev/null 2>&1 &
            return 0
            ;;
        *)
            printf 'prewarm=skip reason=unknown line=%s\n' "${line:-empty}"
            return 0
            ;;
    esac
}

# Dispara prewarm dos DBs Pest (_test_1..N) em background após ensure.
# Problema: 1º Tests pagava ~5 min de mysqldump×N workers Pest (TIMINGS DOP-1301).
# Uso: workvm_host_card_pest_db_prewarm_kick <project> <code>
workvm_host_card_pest_db_prewarm_kick() {
    local project="$1"
    local code="$2"
    local id dir log_file bin meta_repo line
    if [ "$project" != "olie" ]; then
        return 0
    fi
    if [ "${WORKVM_HOST_CARD_PEST_DB_PREWARM:-1}" = "0" ]; then
        printf 'pest-db-prewarm=skip reason=disabled\n'
        return 0
    fi
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    log_file="${dir}/pest-db-prewarm.log"
    meta_repo="$(workvm_host_card_meta_repo)"
    bin="${meta_repo}/bin/workvm-host-card-pest-db-prewarm"
    if [ ! -x "$bin" ]; then
        bin="$HOME/git/bin/workvm-host-card-pest-db-prewarm"
    fi
    if [ ! -x "$bin" ]; then
        printf 'pest-db-prewarm=skip reason=no-bin\n'
        return 0
    fi
    mkdir -p "$dir" 2>/dev/null || true
    line="$("$bin" --project "$project" --code "$code" --dry-run 2>/dev/null | tail -n 1 || true)"
    case "$line" in
        pest-db-prewarm=skip*)
            printf '%s\n' "$line"
            return 0
            ;;
        pest-db-prewarm=dry-run*)
            local procs_echo
            procs_echo="$(printf '%s' "$line" | sed -n 's/.*procs=\([0-9][0-9]*\).*/\1/p')"
            [ -n "$procs_echo" ] || procs_echo="?"
            printf 'pest-db-prewarm=started procs=%s log=%s\n' "$procs_echo" "$log_file"
            (
                nohup "$bin" --project "$project" --code "$code" --worker \
                    >>"$log_file" 2>&1
            ) >/dev/null 2>&1 &
            return 0
            ;;
        *)
            printf 'pest-db-prewarm=skip reason=unknown line=%s\n' "${line:-empty}"
            return 0
            ;;
    esac
}

# Lista ids de sandbox ligados ao CODE (mut/cov slots + ad-hoc tipo dop1136-reorder).
# Problema: destroy/close só derrubavam mut-/cov-<code>-0..3; sb-<code> ad-hoc
# e slots >3 prendiam *_sb_net depois do teardown.
# Uso: workvm_host_card_sandbox_ids_for_code <code>
workvm_host_card_sandbox_ids_for_code() {
    local code="$1"
    local root safe_code
    root="${WORKVM_SANDBOX_ROOT:-${XDG_DATA_HOME:-$HOME/.local/share}/workvm/sandboxes}"
    [ -d "$root" ] || return 0
    safe_code="$(printf '%s' "$code" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9._-' '_')"
    [ -n "$safe_code" ] || return 0
    python3 - "$root" "$safe_code" <<'PY'
import os, re, sys

root, code = sys.argv[1], sys.argv[2].lower()
compact = re.sub(r"[^a-z0-9]", "", code)
hyphen = re.compile(rf"(^|[^a-z0-9]){re.escape(code)}([^a-z0-9]|$)")

def compact_hit(name: str) -> bool:
    s = re.sub(r"[^a-z0-9]", "", name.lower())
    i = 0
    while True:
        j = s.find(compact, i)
        if j < 0:
            return False
        before_ok = j == 0 or not s[j - 1].isdigit()
        after = j + len(compact)
        after_ok = after == len(s) or not s[after].isdigit()
        if before_ok and after_ok:
            return True
        i = j + 1

for name in sorted(os.listdir(root)):
    path = os.path.join(root, name)
    if not os.path.isdir(path):
        continue
    low = name.lower()
    if low.startswith(f"mut-{code}-") or low.startswith(f"cov-{code}-"):
        print(name)
        continue
    if hyphen.search(low) or compact_hit(low):
        print(name)
PY
}

# Para prewarm em voo + destroy de mut/cov/ad-hoc do CODE (antes do rm -rf do card).
workvm_host_card_sandbox_prewarm_cancel() {
    local project="$1"
    local code="$2"
    local id dir pid_file pid safe_code sid SB_BIN meta_repo
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    pid_file="${dir}/sandbox-prewarm.pid"
    if [ -f "$pid_file" ]; then
        pid="$(tr -d '[:space:]' <"$pid_file" 2>/dev/null || true)"
        if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null; then
            workvm_host_card_log "prewarm: cancel pid=$pid"
            kill "$pid" 2>/dev/null || true
            # filhos create em paralelo
            pkill -P "$pid" 2>/dev/null || true
            sleep 0.2
            kill -9 "$pid" 2>/dev/null || true
        fi
        rm -f "$pid_file" 2>/dev/null || true
    fi
    # Pest-db prewarm (mesmo card dir; só cancela PID — DBs ficam até DROP do card).
    local pest_pid_file pest_pid
    pest_pid_file="${dir}/pest-db-prewarm.pid"
    if [ -f "$pest_pid_file" ]; then
        pest_pid="$(tr -d '[:space:]' <"$pest_pid_file" 2>/dev/null || true)"
        if [ -n "$pest_pid" ] && kill -0 "$pest_pid" 2>/dev/null; then
            workvm_host_card_log "pest-db-prewarm: cancel pid=$pest_pid"
            kill "$pest_pid" 2>/dev/null || true
            pkill -P "$pest_pid" 2>/dev/null || true
            sleep 0.2
            kill -9 "$pest_pid" 2>/dev/null || true
        fi
        rm -f "$pest_pid_file" 2>/dev/null || true
    fi

    meta_repo="$(workvm_host_card_meta_repo)"
    SB_BIN="${WORKVM_SANDBOX_BIN:-$meta_repo/bin/workvm-sandbox}"
    [ -x "$SB_BIN" ] || SB_BIN="$(command -v workvm-sandbox || true)"
    [ -x "${SB_BIN:-}" ] || SB_BIN="$HOME/git/bin/workvm-sandbox"
    [ -x "${SB_BIN:-}" ] || return 0

    safe_code="$(printf '%s' "$code" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9._-' '_')"
    while IFS= read -r sid; do
        [ -n "$sid" ] || continue
        workvm_host_card_log "sandbox → destroy ($sid)"
        "$SB_BIN" destroy "$sid" </dev/null >/dev/null 2>&1 || true
    done < <(workvm_host_card_sandbox_ids_for_code "$code")

    # Fallback: slots clássicos 0..3 mesmo se o dir já sumiu do find.
    if workvm_host_card_mutation_coverage_project_ok "$project"; then
        local prefix slot
        for prefix in cov mut; do
            for slot in 0 1 2 3; do
                sid="${prefix}-${safe_code}-${slot}"
                "$SB_BIN" destroy "$sid" </dev/null >/dev/null 2>&1 || true
            done
        done
    fi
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
                WORKVM_HC_API_MAIN="${git_root}/televisao/televisao-api"
            fi
            ;;
        opbed)
            WORKVM_HC_API_REPO="opbed-backend"
            if [ -d "${dir}/worktree/opbed-backend" ]; then
                WORKVM_HC_API_MAIN="${dir}/worktree/opbed-backend"
            else
                WORKVM_HC_API_MAIN="${git_root}/opbed/opbed-backend"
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

# Template .code-workspace do projeto. Preferir live ~/git/<project> —
# meta_repo segue BASH_SOURCE (card clone via prefer_meta); gravar o
# gerado sob o meta de outro card (ex. open TV a partir do DOP) deixa
# dest em …/olie-…/televisao/ e os clones shared (~/git/televisao-api)
# falham o exists → workspace só com e2e.
workvm_host_card_workspace_src() {
    local project="$1"
    local live meta
    live="$(workvm_host_card_git_root)/${project}/workspace.code-workspace"
    meta="$(workvm_host_card_meta_repo)/${project}/workspace.code-workspace"
    if [ -f "$live" ]; then
        printf '%s\n' "$live"
        return 0
    fi
    printf '%s\n' "$meta"
}

workvm_host_card_write_workspace() {
    local project="$1"
    local id="$2"
    local code="${3:-$id}"
    local src project_dir dest git_root
    src="$(workvm_host_card_workspace_src "$project")"
    if [ ! -f "$src" ]; then
        workvm_host_card_log "workspace fonte ausente: $src"
        return 1
    fi
    git_root="$(workvm_host_card_git_root)"
    # Destino sempre no live GIT_ROOT/<project>/ (mesmo se o template veio do
    # meta do card). Olie: stub no live; bind preenche com worktrees do card.
    project_dir="${git_root}/${project}"
    mkdir -p "$project_dir"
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
            "git.autoRepositoryDetection": True,
            "scm.alwaysShowRepositories": True,
            "scm.repositories.visible": 20,
        },
    }
    # git.path is filled on bind_workspace_worktree (card meta wrapper).
    dest.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
PY
        printf '%s\n' "$dest"
        return 0
    fi

    # Locav/Televisão: template lists product folders; bind points them at
    # the card clone under worktree/. Live bases must still exist to clone from.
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
# prompts ficam sob o meta worktree `git/<project>/prompts` no bind —
# não viram root separado (Explorer duplicava a pasta).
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

# Rule alwaysApply no meta front-tests do card: specs vão no clone do card, não
# em ~/git/olie/olie-front-tests (fora do workspace → pedido de permissão).
workvm_host_card_write_olie_e2e_path_rule() {
    local dir="$1"
    local meta_wt e2e_wt rule_rel rule_body dest parent exclude

    meta_wt="${dir}/worktree/git"
    e2e_wt="${meta_wt}/olie/olie-front-tests"
    if [ ! -d "$e2e_wt" ]; then
        e2e_wt="${meta_wt}/olie/olie-e2e"
    fi
    rule_rel=".cursor/rules/host-card-e2e-path.mdc"
    rule_body="$(cat <<'EOF'
---
description: Host-card — write private front tests under workspace olie-front-tests
alwaysApply: true
---

# Host-card: olie-front-tests path

This window is a **host-card** workspace. The private front test suite
(Playwright + Vitest) is the workspace folder **`olie-front-tests`** (this
card’s meta clone), not `~/git/olie/olie-front-tests`.

- Create/update specs only under that folder (`tests/features/…`, `unit/…`).
- Do **not** write to `~/git/olie/olie-front-tests` or legacy
  `~/git/olie/olie-e2e` outside the workspace — that triggers permission prompts.
- When a prompt says `~/git/olie/olie-e2e` or `olie-e2e`, resolve it to this
  workspace `olie-front-tests` folder (**Private E2E suites** /
  `workflow-policy/frontend-testing.md`).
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
    workvm_host_card_log "rule host-card-e2e-path → clone olie-front-tests/meta"
}

# Rule alwaysApply no meta Televisão: specs vão no clone do card, não em
# ~/git/televisao/televisao-*-e2e (fora do workspace → pedido de permissão).
workvm_host_card_write_televisao_e2e_path_rule() {
    local dir="$1"
    local meta_wt rule_rel rule_body dest parent exclude suite

    meta_wt="${dir}/worktree/git"
    rule_rel=".cursor/rules/host-card-e2e-path.mdc"
    rule_body="$(cat <<'EOF'
---
description: Host-card — write private front tests under workspace televisao-*-e2e
alwaysApply: true
---

# Host-card: televisao private front-tests path

This window is a **host-card** workspace. The private front test suites
(Playwright + Vitest) are the workspace folders **`televisao-front-e2e`** and
**`televisao-meet-front-e2e`** (this card’s clones of
`fabriciogferreira/televisao-front-tests` and
`fabriciogferreira/televisao-meet-front-tests`), not
`~/git/televisao/televisao-*-e2e`.

- Create/update specs only under those folders (`tests/…`, `unit/…`).
- Do **not** write to `~/git/televisao/televisao-front-e2e` or
  `~/git/televisao/televisao-meet-front-e2e` outside the workspace — that
  triggers permission prompts.
- Company `televisao-front` already has `bun test`; personal Vitest/Playwright
  stay in the private suites (**Private E2E suites** /
  `workflow-policy/frontend-testing.md`).
EOF
)"

    for suite in televisao-front-e2e televisao-meet-front-e2e; do
        parent="${meta_wt}/televisao/${suite}"
        [ -d "$parent" ] || continue
        dest="${parent}/${rule_rel}"
        mkdir -p "$(dirname "$dest")"
        if [ ! -f "$dest" ] || [ "$(cat "$dest")" != "$rule_body" ]; then
            printf '%s\n' "$rule_body" >"$dest"
        fi
        exclude="${parent}/.git/info/exclude"
        if [ -f "${parent}/.git" ]; then
            # worktree: .git is a file → info/exclude lives in the main repo.
            exclude="$(git -C "$parent" rev-parse --git-dir 2>/dev/null)/info/exclude"
        fi
        if [ -n "$exclude" ] && [ -d "$(dirname "$exclude")" ]; then
            mkdir -p "$(dirname "$exclude")"
            if [ ! -f "$exclude" ] || ! grep -qxF "$rule_rel" "$exclude" 2>/dev/null; then
                printf '%s\n' "$rule_rel" >>"$exclude"
            fi
        fi
    done

    dest="${meta_wt}/${rule_rel}"
    mkdir -p "$(dirname "$dest")"
    if [ ! -f "$dest" ] || [ "$(cat "$dest")" != "$rule_body" ]; then
        printf '%s\n' "$rule_body" >"$dest"
    fi
    exclude="${meta_wt}/.git/info/exclude"
    if [ -f "${meta_wt}/.git" ]; then
        exclude="$(git -C "$meta_wt" rev-parse --git-dir 2>/dev/null)/info/exclude"
    fi
    if [ -n "$exclude" ] && [ -d "$(dirname "$exclude")" ]; then
        mkdir -p "$(dirname "$exclude")"
        if [ ! -f "$exclude" ] || ! grep -qxF "$rule_rel" "$exclude" 2>/dev/null; then
            printf '%s\n' "$rule_rel" >>"$exclude"
        fi
    fi
    workvm_host_card_log "rule host-card-e2e-path → clone televisao-*-e2e/meta"
}

# .code-workspace do card: meta worktree `git` = worktree/git do card.
# Olie: só repos do repos.json (allowlist) + meta + e2e se olie-fronts no allowlist.
# Revisão produção: só meta `git` (sem product clones no Cursor).
# Locav/Televisão: product folders = card clones under worktree/<repo>.
# Fallback to live GIT_ROOT/<project> only when that card clone is missing.
# e2e privado prefere worktree/git/<project>/*-e2e do card quando existir.
workvm_host_card_bind_workspace_worktree() {
    local project="$1"
    local workspace="$2"
    local dir="$3"
    local wt_root project_dir git_root code_for_repos="" olie_repos="" ws_mode=""

    [ -f "$workspace" ] || return 0
    wt_root="${dir}/worktree"
    [ -d "${wt_root}/git" ] || return 0
    git_root="$(workvm_host_card_git_root)"
    project_dir="${git_root}/${project}"
    # Isolated product clones: keep meta alwaysApply (no ~/git parent-walk).
    workvm_host_card_silence_meta_clone_always_apply "$dir" "$project" || true

    if [ "$project" = "olie" ]; then
        code_for_repos="$(python3 -c "import json;print(json.load(open('${dir}/meta.json')).get('code') or '')" 2>/dev/null || true)"
        if [ -n "$code_for_repos" ]; then
            ws_mode="$(workvm_host_card_olie_workspace_mode "$dir" "$code_for_repos")"
            if [ "$ws_mode" = "meta-only" ]; then
                olie_repos="__meta_only__"
                workvm_host_card_log "workspace meta-only (Revisão produção) — só git"
            else
                olie_repos="$(workvm_host_card_olie_read_repos "$dir" "$code_for_repos")"
            fi
        fi
        [ -n "$olie_repos" ] || olie_repos="api-main"
    fi

    WORKVM_HC_WS="$workspace" WORKVM_HC_WT_ROOT="$wt_root" \
        WORKVM_HC_PROJECT="$project" WORKVM_HC_PROJECT_DIR="$project_dir" \
        WORKVM_HC_OLIE_REPOS="$olie_repos" \
        python3 <<'PY'
import json, os
from pathlib import Path
ws = Path(os.environ["WORKVM_HC_WS"])
root = Path(os.environ["WORKVM_HC_WT_ROOT"]).resolve()
project = os.environ["WORKVM_HC_PROJECT"]
project_dir = Path(os.environ["WORKVM_HC_PROJECT_DIR"]).resolve()
meta = root / "git"

folders = []
seen = set()

if project == "olie":
    # Allowlist from repos.json — do not auto-add leftover clones under worktree/.
    # __meta_only__: production review — Cursor mounts only meta `git`.
    order = [
        "api-main",
        "olie-fronts",
        "backoffice",
        "landing",
        "docker-workspace",
        "websocket",
        "docs",
    ]
    raw_allow = (os.environ.get("WORKVM_HC_OLIE_REPOS") or "api-main").split()
    meta_only = any(n.strip() == "__meta_only__" for n in raw_allow)
    allow = {n.strip() for n in raw_allow if n.strip() and n.strip() != "__meta_only__"}
    if meta_only:
        allow = set()
    elif "api-main" not in allow:
        allow.add("api-main")
    for name in order:
        if name not in allow:
            continue
        p = root / name
        if p.is_dir() and ((p / ".git").exists()):
            folders.append({"name": name, "path": str(p)})
            seen.add(name)
    # Private front-tests only when front is in scope (otherwise Rules/skills noise).
    if "olie-fronts" in allow:
        e2e = meta / "olie" / "olie-front-tests"
        if not e2e.is_dir():
            e2e = meta / "olie" / "olie-e2e"
        if e2e.is_dir():
            folders.append({"name": "olie-front-tests", "path": str(e2e)})
            seen.add("olie-front-tests")
else:
    # Product clones under worktree/<repo>; e2e → meta do card se houver.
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
        folder_name = name or Path(rel).name
        card_clone = root / folder_name
        card_e2e = meta / project / (Path(rel).name if not Path(rel).is_absolute() else folder_name)
        live_rel = Path(rel).name if Path(rel).is_absolute() else rel
        live = (project_dir / live_rel).resolve()
        if (folder_name.endswith("-e2e") or str(rel).endswith("-e2e")) and card_e2e.is_dir():
            target = card_e2e.resolve()
        elif card_clone.is_dir() and (card_clone / ".git").exists():
            target = card_clone.resolve()
        elif live.exists():
            target = live
        else:
            continue
        folders.append({"name": folder_name, "path": str(target)})
        seen.add(folder_name)

if meta.is_dir() and ((meta / ".git").exists()):
    folders.append({"name": "git", "path": str(meta)})

raw = {}
if ws.is_file():
    try:
        raw = json.loads(ws.read_text(encoding="utf-8"))
    except Exception:
        raw = {}
raw["folders"] = folders
settings = raw.setdefault("settings", {})
# Multi-root: mostrar a lista de repos no SCM (não só o "ativo").
settings["git.detectWorktrees"] = False
settings["git.autoRepositoryDetection"] = True
settings["scm.alwaysShowRepositories"] = True
settings["scm.repositories.visible"] = 20
settings["git.ignoredRepositories"] = []
settings.pop("git.repositoryScanIgnoredFolders", None)
# skip-worktree local (AGENTS stub, rate-limiters, CLAUDE.md host-card, …): SCM checkout via
# workvm-host-card-git (prepare → git → reapply). Prefer card meta bin.
git_wrap = meta / "bin" / "workvm-host-card-git"
live_wrap = Path.home() / "git" / "bin" / "workvm-host-card-git"
if git_wrap.is_file() and os.access(git_wrap, os.X_OK):
    settings["git.path"] = str(git_wrap)
elif live_wrap.is_file() and os.access(live_wrap, os.X_OK):
    settings["git.path"] = str(live_wrap)
else:
    settings.pop("git.path", None)
# PHPStan tmpDir (phpstan.app.dist → storage/phpstan): git ignore alone still
# leaves files in Explorer/open tabs; hide from the UI for this workspace.
fe = settings.setdefault("files.exclude", {})
if isinstance(fe, dict):
    fe["**/storage/phpstan"] = True
se = settings.setdefault("search.exclude", {})
if isinstance(se, dict):
    se["**/storage/phpstan"] = True
we = settings.setdefault("files.watcherExclude", {})
if isinstance(we, dict):
    we["**/storage/phpstan/**"] = True
# Terminal novo abre no meta worktree (onde roda o manager.sh), não na 1ª pasta
# do multi-root (api-main). Ao abrir a janela, uma tarefa já abre o manager
# nesse terminal (só a tarefa com este label é gerida; as outras ficam).
manager_label = "Project Card Manager"
has_meta = any(f["name"] == "git" for f in folders)
if has_meta:
    settings["terminal.integrated.cwd"] = "${workspaceFolder:git}"
else:
    settings.pop("terminal.integrated.cwd", None)
tasks = raw.get("tasks") if isinstance(raw.get("tasks"), dict) else {}
others = [t for t in tasks.get("tasks", []) if t.get("label") != manager_label]
if has_meta:
    others.append({
        "label": manager_label,
        "type": "shell",
        "command": "./manager.sh",
        "options": {"cwd": "${workspaceFolder:git}"},
        "runOptions": {"runOn": "folderOpen"},
        "presentation": {
            "reveal": "always",
            "panel": "dedicated",
            "focus": True,
            "showReuseMessage": False,
        },
        "problemMatcher": [],
    })
if others:
    tasks["version"] = tasks.get("version", "2.0.0")
    tasks["tasks"] = others
    raw["tasks"] = tasks
else:
    raw.pop("tasks", None)
text = json.dumps(raw, indent=2) + "\n"
old = ws.read_text(encoding="utf-8") if ws.is_file() else None
if old == text:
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
want_key = f"git:Git:file://{wt}" if wt else ""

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

def git_key(path: Path):
    p = path.resolve()
    if not ((p / ".git").exists() or (p / ".git").is_file()):
        return None
    return f"git:Git:file://{p}"

d = find_storage()
if d is None:
    sys.exit(0)
db = d / "state.vscdb"
if not db.is_file():
    sys.exit(0)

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

con = sqlite3.connect(str(db), timeout=5)
cur = con.cursor()
# Sem isto o WAL da sessão anterior (isHidden=true) sobrescreve o write no reopen.
try:
    cur.execute("PRAGMA wal_checkpoint(TRUNCATE)")
except Exception:
    pass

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
        f"workvm-host-card: SCM visible + views unhide → {len(all_repos)} repos ({d.name})",
        file=sys.stderr,
        flush=True,
    )
con.close()
PY
}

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
    # Preserve hook fields (stack_groups, compose_dir, dns, …) across resume.
    for k, v in old.items():
        if k not in meta:
            meta[k] = v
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
    # Prefer card meta clone so unpushed ensure/destroy fixes apply on reopen.
    # meta_worktree já é …/worktree/git — rel sem prefixo "git/" (senão nunca
    # acha o clone e o ensure copia compose stale do ~/git live).
    hook="$(workvm_host_card_prefer_meta_file "$project" "$id" \
        "${project}/sandbox/host-card-${phase}.sh" \
        "$(workvm_host_card_meta_repo)/${project}/sandbox/host-card-${phase}.sh")"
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

# Aponta Playwright MCP para o e2e do card (mesmo mcp.json compartilhado).
# Uso: workvm_host_card_set_e2e_container <id> [service]
# service default olie-e2e; Televisão: televisao-front-e2e.
workvm_host_card_set_e2e_container() {
    local id="$1"
    local service="${2:-olie-e2e}"
    local pointer="${XDG_CONFIG_HOME:-$HOME/.config}/workvm/host-card-e2e-container"
    mkdir -p "$(dirname "$pointer")"
    printf 'hc-%s-%s-1\n' "$id" "$service" >"$pointer"
}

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

    # Overlay reescreve .cursor/rules com olie-api-main. Patch depois da cópia.
    if [ "$project" = "olie" ]; then
        workvm_host_card_patch_olie_runtime_docs "$dir" || true
    fi
}

# CLAUDE.md + overlay Runtime → container do card + skip-worktree.
# Problema: o texto da empresa manda `docker exec olie-api-main`; no host-card
# esse container não existe. Overlay reaplicado em todo Open/Expand.
workvm_host_card_patch_olie_runtime_docs() {
    local dir="$1"
    local id api script
    id="$(basename "$dir")"
    api="${dir}/worktree/api-main"
    [ -d "$api" ] || return 0
    script="$(workvm_host_card_prefer_meta_file olie "$id" \
        olie/sandbox/host-card-patch-api-runtime-docs.py \
        "$(workvm_host_card_meta_repo)/olie/sandbox/host-card-patch-api-runtime-docs.py")"
    if [ -f "$script" ]; then
        workvm_host_card_log "patch api-main Runtime docs (host-card container)"
        python3 "$script" "$api" \
            || workvm_host_card_log "runtime-docs patch falhou (seguindo)"
    fi
}

# MCP no jarvis (igual ao project-start do login): olie-flow-ai + Boost +
# playwright, ou MCP=vercel (fabriciogferreira), etc.
# Problema: host-card não roda project-start — sem overlay/`mcp.json` + proxy
# o colleague review para e o Laravel Boost não aparece; sem merge genérico
# o Vercel só existia como plugin global (~2k tokens em todo chat).
workvm_host_card_ensure_olie_mcp() {
    local project="$1"
    local id="${2:-}"
    local meta_repo conf project_dir dest stack_groups want_e2e mcp_name
    meta_repo="$(workvm_host_card_meta_repo)"
    conf="${meta_repo}/${project}/project.conf"
    project_dir="${meta_repo}/${project}"
    dest="${HOME}/.cursor/mcp.json"

    if [ ! -f "$conf" ]; then
        return 0
    fi

    # shellcheck source=/dev/null
    source "${meta_repo}/lib/common.sh"
    # shellcheck source=/dev/null
    source "$conf"
    mcp_name="${MCP:-}"
    if [ -z "$mcp_name" ]; then
        return 0
    fi

    export GIT_ROOT="$(workvm_host_card_git_root)"

    # Soft-fail helper: sandbox may block ~/.cursor while servers already work.
    _workvm_hc_mcp_merge_or_keep() {
        local name="$1"
        if workvm_apply_mcp "$meta_repo" "$name" "$project_dir"; then
            return 0
        fi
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
            return 0
        fi
        return 1
    }

    # MCP ≠ olie (ex. vercel): só merge + permissions, sem overlay/proxy Olie.
    if [ "$mcp_name" != "olie" ]; then
        workvm_host_card_log "MCP → ~/.cursor/mcp.json ($mcp_name)"
        workvm_apply_cursor_permissions "$meta_repo" || true
        _workvm_hc_mcp_merge_or_keep "$mcp_name" || return 1
        return 0
    fi

    case "$project" in
        olie|locav|televisao) ;;
        *) return 0 ;;
    esac

    # Overlay traz api-main/.cursor/mcp.json (laravel-boost → olie-api-main).
    workvm_host_card_log "overlay → clones (MCP Boost/Playwright)"
    workvm_apply_files "$project_dir" "$project" || true

    # MCP npx (plugin shadcn, PrimeVue): ativa node no mise antes do Cursor subir.
    if [ -x "${meta_repo}/bin/workvm-ensure-mise-node.sh" ]; then
        "${meta_repo}/bin/workvm-ensure-mise-node.sh" || true
    fi

    workvm_host_card_log "MCP → ~/.cursor/mcp.json + proxy :47331"
    workvm_apply_cursor_permissions "$meta_repo" || true
    _workvm_hc_mcp_merge_or_keep "olie" || return 1
    if ! workvm_sync_olie_mcp_proxy "$meta_repo"; then
        if ss -ltn 2>/dev/null | grep -q ':47331'; then
            workvm_host_card_log "aviso: proxy MCP sync falhou; :47331 já escuta — seguindo"
        else
            return 1
        fi
    fi

    # Login stack: Boost/Playwright com nomes fixos. Host-card: wrappers + pointer.
    # Olie: Playwright só com front (olie-e2e). Televisão: sempre front-e2e do card.
    # PrimeVue → workvm-primevue-mcp.sh (npx absoluto + ensure mise).
    if [ -f "$dest" ] && { [ "$project" = "olie" ] || [ "$project" = "televisao" ]; }; then
        stack_groups=""
        want_e2e=0
        e2e_service="olie-e2e"
        if [ "$project" = "televisao" ]; then
            want_e2e=1
            e2e_service="televisao-front-e2e"
        elif [ -n "$id" ]; then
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
            WORKVM_HC_PROJECT="$project" \
            python3 <<'PY'
import json, os
from pathlib import Path
dest = Path(os.environ["WORKVM_HC_MCP_DEST"])
boost_w = os.environ["WORKVM_HC_BOOST_WRAPPER"]
pw_w = os.environ["WORKVM_HC_PW_WRAPPER"]
pv_w = os.environ["WORKVM_HC_PV_WRAPPER"]
want_e2e = os.environ.get("WORKVM_HC_WANT_E2E", "0") == "1"
project = os.environ.get("WORKVM_HC_PROJECT", "olie")
data = json.loads(dest.read_text(encoding="utf-8"))
servers = data.setdefault("mcpServers", {})
boost = servers.get("laravel-boost")
if isinstance(boost, dict):
    boost["command"] = boost_w
    boost["args"] = []
    servers["laravel-boost"] = boost
if project == "olie":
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
dest.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PY
        if [ -n "$id" ]; then
            if [ "$project" = "olie" ]; then
                workvm_host_card_set_boost_container "$id"
                workvm_host_card_log "laravel-boost → hc-${id}-app-1"
            elif [ "$project" = "televisao" ]; then
                # Boost TV aponta ao backend do card (overlay usa televisao-backend).
                printf 'hc-%s-backend-1\n' "$id" >"${XDG_CONFIG_HOME:-$HOME/.config}/workvm/host-card-boost-container"
                workvm_host_card_log "laravel-boost → hc-${id}-backend-1"
            fi
            if [ "$want_e2e" -eq 1 ]; then
                workvm_host_card_set_e2e_container "$id" "$e2e_service"
                workvm_host_card_log "playwright → hc-${id}-${e2e_service}-1"
            else
                workvm_host_card_log "playwright omitido (stack back-only; add --group front)"
            fi
            if [ "$project" = "olie" ]; then
                workvm_host_card_log "primevue → workvm-primevue-mcp.sh"
            fi
        fi
    fi
}

# Shared heal (card + sandbox). Prefer workvm_host_card_log when available.
# shellcheck source=docker-stale-network.sh
source "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/docker-stale-network.sh"
WORKVM_DOCKER_HEAL_LOG=workvm_host_card_log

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
    workvm_host_card_log "CLONE_REPOS ($project) — clone/pull como no project-setup"
    workvm_clone_project_repos "${CLONE_REPOS[@]}"
    workvm_host_card_heal_clone_trees "$project"
    # Cursor SCM / pull manual: .env.testing com skip-worktree (status limpo)
    # bloqueia merge quando preview mexe no arquivo. workvm_pull_repo já limpa;
    # aqui cobre clone atrás / pull pulado por branch e o próximo Sync do IDE.
    if declare -F workvm_mcp_prepare_repo_pull >/dev/null; then
        local entry dest rest
        for entry in "${CLONE_REPOS[@]}"; do
            rest="${entry#* }"
            dest="${rest%% *}"
            case "$dest" in
                /*) ;;
                *) dest="${GIT_ROOT}/${dest}" ;;
            esac
            workvm_mcp_prepare_repo_pull "$dest"
        done
    fi
}

# Expande clones/workspace do card Olie a partir de repos.json (+ --repo extras).
# Uso após o agente descobrir repos a mais; idempotente. Não sobe stack front
# sozinho — para UI use `add --group front` (inclui olie-fronts via force_front).
workvm_host_card_expand_repos() {
    local project="" code="" extras="" repo
    local -a extra_args=()
    while [ $# -gt 0 ]; do
        case "$1" in
            --project) project="$2"; shift 2 ;;
            --code) code="$2"; shift 2 ;;
            --repo) extra_args+=("$2"); shift 2 ;;
            *)
                workvm_host_card_log "uso: expand-repos --project olie --code <CODE> [--repo name]…"
                return 2
                ;;
        esac
    done
    if [ "$project" != "olie" ] || [ -z "$code" ]; then
        workvm_host_card_log "uso: expand-repos --project olie --code <CODE> [--repo name]…"
        return 2
    fi

    local id dir workspace selected want_front=0 meta_groups
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    if [ ! -f "$(workvm_host_card_meta_path "$project" "$id")" ]; then
        workvm_host_card_log "card sem meta — rode open/ensure antes: $id"
        return 1
    fi
    workspace="$(python3 -c "import json;print(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('workspace') or '')" 2>/dev/null || true)"

    workvm_host_card_ensure_meta_clone "$dir" || return 1
    workvm_host_card_refresh_card_spec "$project" "$code" "$dir" || true

    meta_groups="$(python3 -c "import json;print(' '.join(json.load(open('${dir}/meta.json')).get('stack_groups') or []))" 2>/dev/null || true)"
    case " $meta_groups " in
        *" front "*) want_front=1 ;;
    esac
    for repo in "${extra_args[@]}"; do
        [ -n "$repo" ] || continue
        extras="${extras} ${repo}"
        [ "$repo" = "olie-fronts" ] && want_front=1
    done

    selected="$(workvm_host_card_olie_resolve_repos "$dir" "$code" "$want_front" "$extras")" \
        || selected="api-main"
    [ -n "$selected" ] || selected="api-main"
    export WORKVM_HC_OLIE_REPOS="$selected"
    workvm_host_card_log "expand-repos → $selected"

    workvm_host_card_prepare_olie_isolation "$dir" "$code" || return 1
    workvm_host_card_apply_clone_git_excludes "$project" "$dir" || true
    workvm_host_card_apply_overlay_worktrees "$project" "$dir" || true
    if [ -n "$workspace" ] && [ -f "$workspace" ]; then
        workvm_host_card_bind_workspace_worktree "$project" "$workspace" "$dir" || return 1
        workvm_host_card_log "workspace atualizado: $workspace"
        workvm_host_card_log "se o Cursor já estiver aberto, recarregue a janela para ver as pastas novas"
    else
        workvm_host_card_log "aviso: workspace ausente — clones ok; rode open para bind"
    fi
    return 0
}

# open PROJECT CODE: discover → ensure (clone/compose) → abre Cursor.
# Olie: Card Spec + infer (+ LLM ambíguo) rodam no ensure hook ANTES de clonar
# produto; a janela só abre com o workspace já filtrado (repos.json).
workvm_host_card_open() {
    local project="" code="" groups=""
    while [ $# -gt 0 ]; do
        case "$1" in
            --project) project="$2"; shift 2 ;;
            --code) code="$2"; shift 2 ;;
            --groups) groups="$2"; shift 2 ;;
            *)
                workvm_host_card_log "uso: open --project <…> --code <CODE> [--groups back|front|back,front]"
                return 2
                ;;
        esac
    done
    [ -n "$project" ] && [ -n "$code" ] || {
        workvm_host_card_log "uso: open --project <…> --code <CODE> [--groups back|front|back,front]"
        return 2
    }
    # ensure sem Cursor: discover→clone→compose; Cursor só no fim (evita 2× --new-window).
    local -a ensure_args=(--project "$project" --code "$code")
    [ -n "$groups" ] && ensure_args+=(--groups "$groups")
    if [ "$project" = "olie" ]; then
        workvm_host_card_log "open: fase ensure (Spec→infer→LLM?→clones→compose) sem Cursor"
    fi
    WORKVM_HOST_CARD_OPEN_CURSOR=0 workvm_host_card_ensure "${ensure_args[@]}" || return $?
    local id workspace wt_api dir
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    # Belt: ensure/olie já synca via ensure_meta_clone; open em qualquer projeto com worktree/git.
    workvm_host_card_sync_meta_clone "$dir" || true
    # Card Spec fresco + expand sticky (PRs novos após o ensure).
    workvm_host_card_refresh_card_spec "$project" "$code" "$dir" || true
    # Dump fresco: branch do PR pode não conter o código (LCV-38 → LCV-39-…).
    workvm_host_card_align_shared_branches "$project" "$code" || true
    if [ "$project" = "olie" ]; then
        # Sem LLM de novo (já rodou no ensure); só merge script + clone faltante.
        WORKVM_HOST_CARD_LLM_REPOS=off workvm_host_card_expand_repos --project olie --code "$code" || true
    fi
    workspace="$(python3 -c "import json;print(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('workspace') or '')" 2>/dev/null || true)"
    wt_api="$(python3 -c "import json;print(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('api_worktree') or '')" 2>/dev/null || true)"
    local scm_api="" ws_mode="product"
    if [ "$project" = "olie" ]; then
        ws_mode="$(workvm_host_card_olie_workspace_mode "$dir" "$code")"
        if [ "$ws_mode" != "meta-only" ] && [ -n "$wt_api" ]; then
            scm_api="${wt_api}/api-main"
        fi
    elif [ "$project" = "locav" ] || [ "$project" = "televisao" ]; then
        if workvm_host_card_resolve_api_main "$project" "$id"; then
            scm_api="$WORKVM_HC_API_MAIN"
        fi
    elif [ -n "$wt_api" ]; then
        scm_api="${wt_api}/api-main"
    fi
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
        workvm_host_card_ensure_scm_repos_visible "$workspace" "$scm_api"
        if [ "$project" = "olie" ]; then
            workvm_host_card_set_boost_container "$id"
            workvm_host_card_set_e2e_container "$id" 2>/dev/null || true
            if [ "$ws_mode" = "meta-only" ]; then
                workvm_host_card_log "open: abrindo Cursor (workspace=meta-only git; sticky repos=$(workvm_host_card_olie_read_repos "$dir" "$code"))"
            else
                workvm_host_card_log "open: abrindo Cursor (repos=$(workvm_host_card_olie_read_repos "$dir" "$code"))"
            fi
        fi
        workvm_open_cursor "$workspace" --new-window || true
        # Startup do Cursor esconde workbench.scm.repositories; reaplicar ao vivo.
        workvm_host_card_reapply_scm_repos_visible "$workspace" "$scm_api"
        printf 'workspace=%s\n' "$workspace"
        printf 'api_worktree=%s\n' "${wt_api}"
        printf 'workspace_mode=%s\n' "$ws_mode"
    fi
    # Prewarm: disparado no fim do ensure (open sempre chama ensure).
}

# Serviço PHP do compose do host-card (Olie/Locav=`app`; Televisão=`backend`).
# Problema: Coverage/Pest/ensure hardcodavam `app` → TV falhava com
# `service "app" is not running` mesmo com `hc-…-backend-1` Up.
workvm_host_card_php_compose_service() {
    case "$1" in
        televisao|opbed) printf '%s\n' backend ;;
        *) printf '%s\n' app ;;
    esac
}

# Garante o PHP do card de pé antes de qualquer exec.
# Problema: o daemon Docker reiniciando (ou um stop) deixava app/backend Exited
# (restart: no) e o pest/coverage falhava com `service "…" is not running`.
# Por que o ensure: é idempotente (resume o stack e não recria o que está saudável).
workvm_host_card_ensure_stack_running() {
    local project="$1" code="$2" compose_dir="$3" pname="$4" svc running
    svc="$(workvm_host_card_php_compose_service "$project")"
    running="$(
        cd "$compose_dir" || exit 1
        set -a
        # shellcheck disable=SC1091
        source .env
        set +a
        COMPOSE_PROJECT_NAME="$pname" docker compose --profile slim ps -q --status running "$svc" 2>/dev/null
    )"
    if [ -n "$running" ]; then
        return 0
    fi
    workvm_host_card_log "stack $pname sem $svc rodando → ensure"
    WORKVM_HOST_CARD_OPEN_CURSOR=0 workvm_host_card_ensure --project "$project" --code "$code" >/dev/null
}

workvm_host_card_ensure() {
    local project="" code="" groups=""
    while [ $# -gt 0 ]; do
        case "$1" in
            --project) project="$2"; shift 2 ;;
            --code) code="$2"; shift 2 ;;
            --groups) groups="$2"; shift 2 ;;
            *)
                workvm_host_card_log "flag desconhecida: $1"
                return 2
                ;;
        esac
    done
    if [ -z "$project" ] || [ -z "$code" ]; then
        workvm_host_card_log "uso: ensure --project <olie|locav|televisao|opbed|boilerplate-laravel|boilerplate-next|use-url-query|fabriciogferreira> --code <CODE> [--groups back|front|back,front]"
        return 2
    fi
    if ! workvm_host_card_project_ok "$project"; then
        workvm_host_card_log "projeto inválido: $project"
        return 2
    fi

    local id dir port_base workspace compose_project resumed=0 api_base=""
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

    # Same clones as project-setup (olie-fronts, backoffice, …).
    # Clone/pull warnings are non-fatal for resume (agent sandbox often cannot FETCH_HEAD).
    if ! workvm_host_card_ensure_clones "$project"; then
        if [ "$resumed" = "1" ]; then
            workvm_host_card_log "aviso: CLONE_REPOS falhou no resume — seguindo com os clones do card"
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
    # Vendor base por composer.lock (olie/locav/televisão): install uma vez, reuso nos cards.
    case "$project" in
        olie|locav|televisao)
            api_base="$(workvm_host_card_project_api_base "$project")" || return 1
            workvm_host_card_ensure_base_vendor "$api_base" || return 1
            ;;
    esac
    # Clone product repos before the hook so Televisão compose mounts the card tree.
    case "$project" in
        locav|televisao)
            workvm_host_card_prepare_product_isolation "$project" "$dir" "$code" || return 1
            ;;
    esac
    if ! workvm_host_card_run_hook "$project" ensure "$id" "$dir"; then
        if [ ! -S /var/run/docker.sock ] && pgrep -x dockerd >/dev/null 2>&1; then
            workvm_host_card_log "WORKVM_AGENT_SANDBOX=1 docker.sock oculto (dockerd vivo) — use required_permissions all ou workvm-host-card-agent-ensure"
            return 75
        fi
        return 1
    fi

    # Hook persiste stack_groups (add --group front). Reaplica MCP para
    # registrar Playwright só depois do e2e existir no meta — o merge cedo
    # acima ainda via meta antigo (back-only) e omitia o server.
    if ! workvm_host_card_ensure_olie_mcp "$project" "$id"; then
        workvm_host_card_log "aviso: MCP pós-hook falhou — Playwright pode ficar omitido"
    fi

    # Re-read compose_project after hook (olie/televisao may rewrite it).
    if [ -f "$(workvm_host_card_meta_path "$project" "$id")" ]; then
        compose_project="$(python3 -c "import json;print(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('compose_project','$compose_project'))")"
    fi

    # Depois do worktree: api-main no .code-workspace = path do card (não o clone).
    if [ "$project" = "olie" ]; then
        workvm_host_card_write_olie_e2e_path_rule "$dir" || true
    fi
    if [ "$project" = "televisao" ]; then
        workvm_host_card_write_televisao_e2e_path_rule "$dir" || true
    fi
    # PHPStan (etc.) → .git/info/exclude na base e no clone do card (project.conf).
    workvm_host_card_apply_clone_git_excludes "$project" "$dir" || true
    # Rules/skills do overlay nos worktrees (depois do hook que os cria).
    workvm_host_card_apply_overlay_worktrees "$project" "$dir" || true
    # Sync de novo após o hook (Olie prepare pode ter recriado; outros só sync).
    workvm_host_card_ensure_meta_clone "$dir" || true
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
        local scm_api_ensure=""
        if [ "$project" = "olie" ]; then
            if [ "$(workvm_host_card_olie_workspace_mode "$dir" "$code")" != "meta-only" ]; then
                scm_api_ensure="${dir}/worktree/api-main"
            fi
        elif [ "$project" = "locav" ]; then
            scm_api_ensure="${dir}/worktree/LocavApi"
        elif [ "$project" = "televisao" ]; then
            scm_api_ensure="${dir}/worktree/televisao-api"
        else
            scm_api_ensure="${dir}/worktree/api-main"
        fi
        if workvm_cursor_workspace_open "$workspace" && [ "${_folders_n:-0}" -gt 0 ]; then
            workvm_focus_cursor_workspace "$workspace" || true
            workvm_host_card_log "Cursor já aberto para $(basename "$workspace") — focus (sem close)"
        else
            workvm_close_cursor_workspace "$workspace" || true
            workvm_host_card_ensure_scm_repos_visible "$workspace" "$scm_api_ensure"
            # --new-window: two cards share front clones; without -n Cursor reuses one window.
            workvm_open_cursor "$workspace" --new-window \
                || workvm_host_card_log "Cursor não abriu (sem sessão gráfica?); workspace=$workspace"
            workvm_host_card_reapply_scm_repos_visible "$workspace" "$scm_api_ensure"
        fi
    fi

    local dns_slug public_dns_slug api_dns front_dns
    dns_slug="$(python3 -c "import json;print(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('dns_slug') or '')" 2>/dev/null || true)"
    workvm_host_card_source_proxy_lib "$project" "$id"
    if [ -z "$dns_slug" ]; then
        dns_slug="$(workvm_host_card_dns_slug "$code")"
    fi
    public_dns_slug="$(workvm_host_card_public_dns_slug "$id" "$dns_slug")"
    api_dns="http://api.${public_dns_slug}.olie.localhost"
    front_dns="http://devframe.${public_dns_slug}.olie.localhost"

    local stack_groups_out
    stack_groups_out="$(python3 -c "import json;print(' '.join(json.load(open('$(workvm_host_card_meta_path "$project" "$id")')).get('stack_groups') or []))" 2>/dev/null || true)"

    printf 'id=%s\n' "$id"
    printf 'project=%s\n' "$project"
    printf 'code=%s\n' "$code"
    printf 'resumed=%s\n' "$resumed"
    printf 'port_base=%s\n' "$port_base"
    printf 'dns_slug=%s\n' "$dns_slug"
    printf 'public_dns_slug=%s\n' "$public_dns_slug"
    printf 'api_url=http://127.0.0.1:%s\n' "$port_base"
    printf 'front_url=http://127.0.0.1:%s\n' "$((port_base + 1))"
    printf 'api_dns=%s\n' "$api_dns"
    printf 'front_dns=%s\n' "$front_dns"
    printf 'workspace=%s\n' "$workspace"
    printf 'compose_project=%s\n' "$compose_project"
    printf 'stack_groups=%s\n' "${stack_groups_out:-}"
    printf 'state_dir=%s\n' "$dir"
    # Retoma/ensure sem open completo: mesmo prewarm (idempotente / flock).
    workvm_host_card_sandbox_prewarm_kick "$project" "$code" "${stack_groups_out:-}" || true
    # Workers Pest (_test_1..N): fora do caminho crítico do 1º Tests.
    workvm_host_card_pest_db_prewarm_kick "$project" "$code" || true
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
    # Prefer card meta clone (same as run_hook) so unpushed ensure fixes apply.
    # shellcheck source=/dev/null
    source "$(workvm_host_card_prefer_meta_file "$project" "$id" \
        "${project}/sandbox/host-card-ensure.sh" \
        "$(workvm_host_card_meta_repo)/${project}/sandbox/host-card-ensure.sh")"
    # shellcheck disable=SC2086
    merged="$(workvm_host_card_olie_normalize_stack_groups $existing $group)"
    workvm_host_card_log "add group=$group → stack_groups=$merged"
    WORKVM_HOST_CARD_OPEN_CURSOR=0 workvm_host_card_ensure --project "$project" --code "$code" --groups "$merged" || return $?
    # ensure may have used a stale card-meta hook; rebind via live allowlist.
    # front → force olie-fronts into repos.json + workspace (not the full CLONE_REPOS set).
    if [ "$group" = "front" ] || [ "$group" = "frontend" ]; then
        WORKVM_HOST_CARD_LLM_REPOS=off \
            workvm_host_card_expand_repos --project olie --code "$code" --repo olie-fronts || return $?
    else
        WORKVM_HOST_CARD_LLM_REPOS=off \
            workvm_host_card_expand_repos --project olie --code "$code" || true
    fi
}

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

# Finalize roda o bin do clone meta do card. Esse clone some no destroy;
# um source posterior de host-card-proxy.sh falha com ENOENT e aborta o
# script (set -e), deixando o Close sem meta.json.
workvm_host_card_load_proxy_helpers() {
    local candidate live
    if declare -F workvm_host_card_proxy_reload >/dev/null 2>&1; then
        return 0
    fi
    candidate="$(workvm_host_card_meta_repo)/lib/host-card-proxy.sh"
    live="$(workvm_host_card_git_root)/lib/host-card-proxy.sh"
    if [ -f "$candidate" ]; then
        # shellcheck source=/dev/null
        source "$candidate"
        return 0
    fi
    if [ -f "$live" ]; then
        # shellcheck source=/dev/null
        source "$live"
        return 0
    fi
    workvm_host_card_log "host-card-proxy.sh ausente — reload do proxy pulado"
    return 1
}

# rm do diretório do card, com segunda tentativa se um watcher recriar
# storage/framework enquanto a árvore some.
workvm_host_card_rm_card_dir() {
    local dir="$1"
    [ -e "$dir" ] || return 0
    workvm_host_card_rm_rf "$dir" || true
    if [ -e "$dir" ]; then
        sleep 1
        workvm_host_card_rm_rf "$dir" || true
    fi
    if [ -e "$dir" ]; then
        workvm_host_card_log "falha ao remover diretório do card: $dir"
        return 1
    fi
    return 0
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
    local id dir meta workspace compose_project compose_dir
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    meta="$(workvm_host_card_meta_path "$project" "$id")"
    if [ ! -f "$meta" ]; then
        # Mesmo sem meta: derruba mut/cov/ad-hoc órfãos do CODE (GC / re-run)
        # e o resto que um destroy parcial deixou (Close precisa disso limpo).
        workvm_host_card_log "meta ausente ($id) — só sandboxes/redes do código"
        workvm_host_card_sandbox_prewarm_cancel "$project" "$code" || true
        WORKVM_SANDBOX_NET_MIN_AGE_S=0 workvm_host_card_prune_docker_networks || true
        if [ -d "$dir" ]; then
            workvm_host_card_rm_card_dir "$dir" || return 1
        fi
        workvm_host_card_log "já ausente: $id"
        return 0
    fi
    workvm_host_card_load_proxy_helpers || true
    workspace="$(python3 -c "import json;print(json.load(open('$meta')).get('workspace',''))")"
    compose_project="$(python3 -c "import json;print(json.load(open('$meta')).get('compose_project',''))")"
    compose_dir="$(python3 -c "import json;print(json.load(open('$meta')).get('compose_dir') or '')")"
    [ -n "$compose_dir" ] || compose_dir="${dir}/compose"
    [ -n "$compose_project" ] || compose_project="hc-${id}"

    # Para create em voo + mut/cov/ad-hoc do CODE (não só slots 0..3).
    workvm_host_card_sandbox_prewarm_cancel "$project" "$code" || true

    workvm_host_card_run_hook "$project" destroy "$id" "$dir" || true

    # Hook pode não ter compose down (ex. Locav). Garante down -v + orphan cleanup.
    if [ -d "$compose_dir" ] && {
        [ -f "$compose_dir/compose.yaml" ] || [ -f "$compose_dir/compose.yml" ] \
            || [ -f "$compose_dir/docker-compose.yml" ] || [ -f "$compose_dir/compose.slim.yml" ]
    }; then
        workvm_host_card_log "compose down -v ($compose_project)"
        (
            cd "$compose_dir"
            set -a
            # shellcheck disable=SC1091
            [ -f .env ] && source .env
            set +a
            export COMPOSE_PROJECT_NAME="$compose_project"
            docker compose --profile "*" down -v --remove-orphans 2>/dev/null \
                || docker compose down -v --remove-orphans 2>/dev/null \
                || true
        ) || true
    elif [ -n "$compose_project" ] && command -v docker >/dev/null 2>&1; then
        docker compose -p "$compose_project" down -v --remove-orphans 2>/dev/null || true
    fi

    if [ -n "$compose_project" ] && command -v docker >/dev/null 2>&1; then
        # Best-effort: no Docker socket / empty project must not fail destroy.
        docker ps -aq --filter "label=com.docker.compose.project=${compose_project}" 2>/dev/null \
            | xargs -r docker rm -f >/dev/null 2>&1 || true
        docker network ls --format '{{.Name}}' 2>/dev/null \
            | grep -E "^${compose_project}" \
            | while read -r net; do docker network rm "$net" >/dev/null 2>&1 || true; done || true
    fi

    WORKVM_SANDBOX_NET_MIN_AGE_S=0 workvm_host_card_prune_docker_networks || true

    # Clone meta de qualquer projeto (Olie já remove no hook — idempotente).
    workvm_host_card_remove_meta_clone "$dir"

    if [ -n "$workspace" ] && [ -f "$workspace" ]; then
        rm -f "$workspace"
    fi
    if ! workvm_host_card_rm_card_dir "$dir"; then
        workvm_host_card_maybe_stop_shared_data "$project" "$id" >/dev/null || true
        workvm_host_card_maybe_stop_proxy "$id" >/dev/null || true
        return 1
    fi
    # Depois do rm do meta: exclude_id já não existe; conta só outros runtimes.
    workvm_host_card_maybe_stop_shared_data "$project" "$id" >/dev/null || true
    workvm_host_card_maybe_stop_proxy "$id" >/dev/null || true
    workvm_host_card_log "destroyed $id"

    # Pointers MCP não podem apontar para container já apagado.
    workvm_host_card_clear_mcp_pointers "$id"

    # Open Recent do Cursor ainda listava o .code-workspace apagado.
    if [ -n "$workspace" ]; then
        workvm_host_card_forget_cursor_workspace "$workspace" || true
    fi

    # Drop DNS routes for this card (meta already gone). Helpers were loaded
    # before the clone meta was removed; fallback reads the live checkout.
    if workvm_host_card_load_proxy_helpers; then
        workvm_host_card_proxy_reload || true
    fi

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

# Quantos host-cards (meta.json) existem neste projeto (estado no disco).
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

# Quantos runtimes ainda usam o shared data do projeto (stacks hc-* Up ou
# sandboxes mut/cov dos códigos). meta.json no disco NÃO conta — close preserva
# meta, então contar metas deixava MySQL/Redis/Pg ligados para sempre.
# Uso: workvm_host_card_count_running_project_runtimes <project> [exclude_id]
workvm_host_card_count_running_project_runtimes() {
    local project="$1"
    local exclude_id="${2:-}"
    local root meta id pname code safe_code sid slot prefix n=0
    root="$(workvm_host_card_root)/${project}"
    if [ ! -d "$root" ] || ! command -v docker >/dev/null 2>&1; then
        printf '0\n'
        return 0
    fi
    for meta in "$root"/*/meta.json; do
        [ -f "$meta" ] || continue
        id="$(basename "$(dirname "$meta")")"
        [ -n "$exclude_id" ] && [ "$id" = "$exclude_id" ] && continue
        pname="$(python3 -c "import json;print(json.load(open('$meta')).get('compose_project') or '')" 2>/dev/null || true)"
        [ -n "$pname" ] || pname="hc-${id}"
        if [ -n "$(docker ps -q --filter "label=com.docker.compose.project=${pname}" --filter status=running 2>/dev/null || true)" ]; then
            n=$((n + 1))
            continue
        fi
        # Warm pool mut/cov do código ainda Up → shared data ainda necessário.
        code="$(python3 -c "import json;print(json.load(open('$meta')).get('code') or '')" 2>/dev/null || true)"
        [ -n "$code" ] || continue
        safe_code="$(printf '%s' "$code" | tr '[:upper:]' '[:lower:]' | tr -c 'a-z0-9._-' '_')"
        for prefix in mut cov; do
            for slot in 0 1 2 3; do
                sid="${prefix}-${safe_code}-${slot}"
                if [ -n "$(docker ps -q --filter "label=com.docker.compose.project=sb-${sid}" --filter status=running 2>/dev/null || true)" ] \
                    || [ -n "$(docker ps -q --filter "name=sb-${sid}-" --filter status=running 2>/dev/null || true)" ]; then
                    n=$((n + 1))
                    break 2
                fi
            done
        done
    done
    printf '%s\n' "$n"
}

# Para hc-*-data quando nenhum card/sandbox do projeto precisa mais (volumes ficam).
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
    if [ ! -d "$data_dir" ] || { [ ! -f "$data_dir/compose.yaml" ] && [ ! -f "$data_dir/compose.yml" ]; }; then
        # Fallback: compose project ainda pode existir sem dir local.
        if command -v docker >/dev/null 2>&1; then
            workvm_host_card_log "shared data stop ($pname) — via project name"
            docker compose -p "$pname" stop 2>/dev/null || true
        fi
        return 0
    fi
    workvm_host_card_log "shared data stop ($pname) — último runtime do projeto"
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

# Limpa e2e de nome fixo do login (legado). O e2e do card vai no compose
# hc-<id> (close/stop já faz down). Só roda quando o projeto ficou sem runtime.
workvm_host_card_stop_project_e2e_composites() {
    local project="$1"
    local c
    [ "$project" = "televisao" ] || return 0
    for c in televisao-front-e2e televisao-meet-front-e2e; do
        if docker inspect "$c" >/dev/null 2>&1; then
            workvm_host_card_log "e2e legado ($c) → rm — último runtime do projeto"
            docker rm -f "$c" >/dev/null 2>&1 || true
        fi
    done
}

# Depois de stop/close/destroy deste card: se ninguém mais usa o shared, para.
# Uso: workvm_host_card_maybe_stop_shared_data <project> <exclude_id>
# Stdout: shared_stopped=0|1
workvm_host_card_maybe_stop_shared_data() {
    local project="$1"
    local exclude_id="$2"
    local n
    case "$project" in
        olie|locav|televisao|opbed|boilerplate-laravel) ;;
        *)
            printf 'shared_stopped=0\n'
            return 0
            ;;
    esac
    n="$(workvm_host_card_count_running_project_runtimes "$project" "$exclude_id")"
    if [ "${n:-0}" -eq 0 ]; then
        workvm_host_card_stop_shared_data "$project" || true
        workvm_host_card_stop_project_e2e_composites "$project" || true
        printf 'shared_stopped=1\n'
        return 0
    fi
    workvm_host_card_log "shared data mantido ($n runtime(s) ativo(s) em $project)"
    printf 'shared_stopped=0\n'
    return 0
}

# Soma runtimes Up em todos os projetos host-card (opcional exclude_id do card
# que acabou de parar). Proxy Caddy é global — só para com total 0.
workvm_host_card_count_all_running_runtimes() {
    local exclude_id="${1:-}"
    local root proj n=0 c
    root="$(workvm_host_card_root)"
    if [ ! -d "$root" ]; then
        printf '0\n'
        return 0
    fi
    for proj in "$root"/*/; do
        [ -d "$proj" ] || continue
        proj="$(basename "$proj")"
        c="$(workvm_host_card_count_running_project_runtimes "$proj" "$exclude_id")"
        n=$((n + ${c:-0}))
    done
    printf '%s\n' "$n"
}

# Para workvm-host-card-proxy se nenhum card/sandbox estiver Up.
# Uso: workvm_host_card_maybe_stop_proxy [exclude_id]
# Stdout: proxy_stopped=0|1
workvm_host_card_maybe_stop_proxy() {
    local exclude_id="${1:-}"
    local n meta_repo
    n="$(workvm_host_card_count_all_running_runtimes "$exclude_id")"
    if [ "${n:-0}" -eq 0 ]; then
        meta_repo="$(workvm_host_card_meta_repo)"
        # shellcheck source=host-card-proxy.sh
        source "${meta_repo}/lib/host-card-proxy.sh"
        workvm_host_card_proxy_stop || true
        printf 'proxy_stopped=1\n'
        return 0
    fi
    workvm_host_card_log "proxy mantido ($n runtime(s) host-card ativo(s))"
    printf 'proxy_stopped=0\n'
    return 0
}

# Libera subnets Docker antes do compose up do card (mesmo prune do sandbox).
workvm_host_card_prune_docker_networks() {
    workvm_docker_prune_unused_project_networks || true
}

# compose up com prune + um retry se o pool de address pools estiver esgotado.
# Uso: workvm_host_card_compose_up <compose_dir> <pname> <docker compose args…>
# Ex.: workvm_host_card_compose_up "$dir" "$pname" --profile slim up -d --remove-orphans app
workvm_host_card_compose_up() {
    local compose_dir="$1"
    local pname="$2"
    shift 2
    local up_out up_rc
    [ -n "$compose_dir" ] && [ -n "$pname" ] && [ $# -gt 0 ] || return 2
    workvm_host_card_prune_docker_networks
    set +e
    up_out="$(
        cd "$compose_dir" || exit 1
        set -a
        # shellcheck disable=SC1091
        [ -f .env ] && source .env
        set +a
        export COMPOSE_PROJECT_NAME="$pname"
        docker compose "$@" 2>&1
    )"
    up_rc=$?
    set -e
    if [ "$up_rc" -eq 0 ]; then
        printf '%s\n' "$up_out"
        return 0
    fi
    if printf '%s\n' "$up_out" | grep -qi 'address pools have been fully subnetted'; then
        workvm_host_card_log "subnet pool esgotado — prune exited + retry up ($pname)"
        WORKVM_SANDBOX_NET_MIN_AGE_S=0 workvm_host_card_prune_docker_networks
        set +e
        up_out="$(
            cd "$compose_dir" || exit 1
            set -a
            # shellcheck disable=SC1091
            [ -f .env ] && source .env
            set +a
            export COMPOSE_PROJECT_NAME="$pname"
            docker compose "$@" 2>&1
        )"
        up_rc=$?
        set -e
        if [ "$up_rc" -eq 0 ]; then
            printf '%s\n' "$up_out"
            return 0
        fi
        if printf '%s\n' "$up_out" | grep -qi 'address pools have been fully subnetted'; then
            # hc-olie-dop-1137 → dop-1137. Warm pools de outros cards prendem *_sb_net.
            local keep_code
            keep_code="$(printf '%s' "$pname" | sed -E 's/^hc-[a-z0-9]+-//')"
            workvm_host_card_reclaim_foreign_warm_pools "$keep_code" || true
            (
                cd "$compose_dir"
                set -a
                # shellcheck disable=SC1091
                [ -f .env ] && source .env
                set +a
                export COMPOSE_PROJECT_NAME="$pname"
                docker compose "$@"
            )
            return $?
        fi
        printf '%s\n' "$up_out" >&2
        return "$up_rc"
    fi
    printf '%s\n' "$up_out" >&2
    return "$up_rc"
}

# Destroy mut-/cov-* de outros códigos quando o address pool do Docker esgota.
# Uso: workvm_host_card_reclaim_foreign_warm_pools <keep_code>  # ex. dop-1137
workvm_host_card_reclaim_foreign_warm_pools() {
    local keep_code="$1"
    local max="${WORKVM_SANDBOX_RECLAIM_MAX:-8}"
    local sb_bin root id state updated destroyed=0 line
    local -a candidates=()
    case "$max" in
        ''|*[!0-9]*) max=8 ;;
    esac
    [ -n "$keep_code" ] || return 0
    sb_bin="$(workvm_host_card_meta_repo)/bin/workvm-sandbox"
    [ -x "$sb_bin" ] || sb_bin="${HOME}/git/bin/workvm-sandbox"
    [ -x "$sb_bin" ] || return 0
    root="${WORKVM_SANDBOX_ROOT:-${XDG_DATA_HOME:-$HOME/.local/share}/workvm/sandboxes}"
    [ -d "$root" ] || return 0

    while IFS= read -r id; do
        [ -n "$id" ] || continue
        case "$id" in
            mut-*|cov-*) ;;
            *) continue ;;
        esac
        case "$id" in
            "mut-${keep_code}-"*|"cov-${keep_code}-"*) continue ;;
        esac
        state="$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('state',''))" \
            "$root/$id/meta.json" 2>/dev/null || true)"
        case "$state" in
            running_job|creating|destroying) continue ;;
        esac
        updated="$(python3 -c "import json,sys;print(json.load(open(sys.argv[1])).get('updated_at',''))" \
            "$root/$id/meta.json" 2>/dev/null || true)"
        [ -n "$updated" ] || updated="1970-01-01T00:00:00Z"
        local live=1
        if docker ps --format '{{.Names}}' 2>/dev/null | grep -qE "^sb-${id}-"; then
            live=0
        fi
        candidates+=("${live}|${updated}|${id}")
    done < <(find "$root" -mindepth 1 -maxdepth 1 -type d -printf '%f\n' 2>/dev/null | sort)

    [ "${#candidates[@]}" -gt 0 ] || return 0
    # for + mapfile: destroy/docker consomem stdin se while read no feed.
    mapfile -t candidates < <(printf '%s\n' "${candidates[@]}" | LC_ALL=C sort)
    for line in "${candidates[@]}"; do
        [ -n "$line" ] || continue
        id="${line##*|}"
        [ -n "$id" ] || continue
        workvm_host_card_log "subnet reclaim: destroy foreign warm pool $id (keep=$keep_code)"
        "$sb_bin" destroy "$id" </dev/null >/dev/null 2>&1 || true
        destroyed=$((destroyed + 1))
        [ "$destroyed" -ge "$max" ] && break
    done

    workvm_host_card_log "subnet reclaim: destroyed $destroyed foreign mut/cov (max=$max keep=$keep_code)"
    WORKVM_SANDBOX_NET_MIN_AGE_S=0 workvm_host_card_prune_docker_networks || true
    return 0
}

# Para stack do card (down sem -v), destrói mut/cov do código, fecha Cursor;
# se for o único meta do projeto, para shared data. Não apaga worktree/meta
# (≠ destroy). Problema: close só dava compose stop → Exited + mut/cov Up
# prendiam *_sb_net/*_hc_net e o próximo open falhava com fully subnetted.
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
        # Um destroy anterior (purge do login) pode ter apagado o host-card.
        # Close depois disso precisa limpar resto e fechar a janela, em vez de falhar.
        workspace="$(workvm_host_card_git_root)/${project}/${id}.code-workspace"
        if [ -d "$dir" ]; then
            workvm_host_card_log "meta ausente ($id) — removendo resto do destroy"
            workvm_host_card_sandbox_prewarm_cancel "$project" "$code" || true
            workvm_host_card_rm_card_dir "$dir" || return 1
        else
            workvm_host_card_log "já destruído: $id"
        fi
        # shellcheck source=session.sh
        source "$(workvm_host_card_meta_repo)/lib/session.sh" 2>/dev/null \
            || source "$(workvm_host_card_git_root)/lib/session.sh"
        workvm_close_cursor_workspace "$workspace" || true
        workvm_host_card_log "closed $id"
        printf 'id=%s\n' "$id"
        return 0
    fi

    workspace="$(python3 -c "import json;print(json.load(open('$meta')).get('workspace') or '')")"
    compose_dir="$(python3 -c "import json;print(json.load(open('$meta')).get('compose_dir') or '')")"
    pname="$(python3 -c "import json;print(json.load(open('$meta')).get('compose_project') or '')")"
    [ -n "$compose_dir" ] || compose_dir="${dir}/compose"
    [ -n "$pname" ] || pname="hc-${id}"

    # down (sem -v): remove containers + bridge; volumes nomeados ficam p/ reopen.
    if [ -d "$compose_dir" ] && {
        [ -f "$compose_dir/compose.yaml" ] || [ -f "$compose_dir/compose.yml" ] \
            || [ -f "$compose_dir/docker-compose.yml" ] || [ -f "$compose_dir/compose.slim.yml" ]
    }; then
        workvm_host_card_log "compose down ($pname) — libera rede; volumes preservados"
        (
            cd "$compose_dir"
            set -a
            # shellcheck disable=SC1091
            [ -f .env ] && source .env
            set +a
            export COMPOSE_PROJECT_NAME="$pname"
            docker compose --profile "*" down --remove-orphans 2>/dev/null \
                || docker compose down --remove-orphans 2>/dev/null \
                || true
        ) || true
    elif [ -n "$pname" ] && command -v docker >/dev/null 2>&1; then
        workvm_host_card_log "compose down via project name ($pname)"
        docker compose -p "$pname" down --remove-orphans 2>/dev/null || true
    else
        workvm_host_card_log "sem compose do card — só Cursor / shared / sandbox"
    fi

    # Warm pool mut/cov do código: senão sb-*-*_sb_net fica Up após o close.
    workvm_host_card_log "sandbox mut/cov do card → destroy ($code)"
    workvm_host_card_sandbox_prewarm_cancel "$project" "$code" || true
    WORKVM_SANDBOX_NET_MIN_AGE_S=0 workvm_host_card_prune_docker_networks || true

    # meta.json permanece (≠ destroy); shared/proxy só param se ninguém mais Up.
    local shared_line shared_stopped=0 proxy_line proxy_stopped=0
    shared_line="$(workvm_host_card_maybe_stop_shared_data "$project" "$id" | tail -n1)"
    case "$shared_line" in
        shared_stopped=1) shared_stopped=1 ;;
    esac
    proxy_line="$(workvm_host_card_maybe_stop_proxy "$id" | tail -n1)"
    case "$proxy_line" in
        proxy_stopped=1) proxy_stopped=1 ;;
    esac

    if [ -n "$workspace" ]; then
        # shellcheck source=session.sh
        source "$(workvm_host_card_meta_repo)/lib/session.sh"
        workvm_close_cursor_workspace "$workspace" || true
    fi

    workvm_host_card_log "closed $id"
    printf 'id=%s\n' "$id"
    printf 'shared_stopped=%s\n' "$shared_stopped"
    printf 'proxy_stopped=%s\n' "$proxy_stopped"
    printf 'cursor_closed=%s\n' "$([ -n "$workspace" ] && echo 1 || echo 0)"
}

# Para o stack do card (compose stop). Se for o último runtime do projeto,
# para também hc-*-data (olie/locav/televisao). ≠ close (não fecha Cursor /
# não destroy mut/cov) e ≠ destroy (não apaga meta/worktree).
workvm_host_card_stop() {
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
        workvm_host_card_log "uso: stop --project <…> --code <CODE>"
        return 2
    fi
    if ! workvm_host_card_project_ok "$project"; then
        workvm_host_card_log "projeto inválido: $project"
        return 2
    fi

    local id dir meta compose_dir pname shared_line shared_stopped=0
    id="$(workvm_host_card_id "$project" "$code")"
    dir="$(workvm_host_card_dir "$project" "$id")"
    meta="$(workvm_host_card_meta_path "$project" "$id")"
    if [ ! -f "$meta" ]; then
        workvm_host_card_log "card ausente: $id"
        return 1
    fi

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
        workvm_host_card_log "sem compose do card"
        return 1
    fi

    local proxy_line proxy_stopped=0
    shared_line="$(workvm_host_card_maybe_stop_shared_data "$project" "$id" | tail -n1)"
    case "$shared_line" in
        shared_stopped=1) shared_stopped=1 ;;
    esac
    proxy_line="$(workvm_host_card_maybe_stop_proxy "$id" | tail -n1)"
    case "$proxy_line" in
        proxy_stopped=1) proxy_stopped=1 ;;
    esac

    workvm_host_card_log "stopped $id"
    printf 'id=%s\n' "$id"
    printf 'shared_stopped=%s\n' "$shared_stopped"
    printf 'proxy_stopped=%s\n' "$proxy_stopped"
}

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
