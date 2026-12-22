# Hook Olie: compose slim + front Vite + DNS por card (sem WorkVM).
# Problema: ensure precisava de API isolada e browser em
# devframe.{slug}.olie.localhost sem colidir entre cards.
# Sourced by lib/host-card.sh — define workvm_host_card_ensure_hook.
# Shared data: olie/sandbox/host-card-shared-data.sh
# Card DB cache (migrate --seed → dump/import): olie/sandbox/card-db-cache.sh
#
# Stack groups (RAM): back=app; front=http+front-management+olie-e2e.
# Primeira abertura infere e grava meta.stack_groups; reopen reusa.
# Override: WORKVM_HOST_CARD_GROUPS=back|front|back,front ou --groups.

# Para olie-e2e que ficou Up com o stack do card morto (app não running).
# Problema: restart unless-stopped / reboot do Docker deixava só o e2e vivo.
workvm_host_card_olie_stop_orphan_e2e() {
    local root id meta app_st e2e_st
    root="$(workvm_host_card_root)/olie"
    [ -d "$root" ] || return 0
    command -v docker >/dev/null 2>&1 || return 0

    for meta in "$root"/*/meta.json; do
        [ -f "$meta" ] || continue
        id="$(basename "$(dirname "$meta")")"
        app_st="$(docker inspect "hc-${id}-app-1" --format '{{.State.Running}}' 2>/dev/null || printf 'false')"
        e2e_st="$(docker inspect "hc-${id}-olie-e2e-1" --format '{{.State.Running}}' 2>/dev/null || printf 'false')"
        if [ "$e2e_st" = "true" ] && [ "$app_st" != "true" ]; then
            workvm_host_card_log "e2e órfão (app down) → stop hc-${id}-olie-e2e-1"
            docker stop "hc-${id}-olie-e2e-1" >/dev/null 2>&1 || true
        fi
    done
}

# Normaliza lista → sempre inclui back; front implica back.
# Args: tokens back/front. Stdout: "back" ou "back front".
workvm_host_card_olie_normalize_stack_groups() {
    local has_back=0 has_front=0 g
    for g in "$@"; do
        case "$g" in
            back|api) has_back=1 ;;
            front|frontend) has_front=1 ;;
        esac
    done
    [ "$has_front" = 1 ] && has_back=1
    [ "$has_back" = 1 ] || has_back=1
    if [ "$has_front" = 1 ]; then
        printf 'back front\n'
    else
        printf 'back\n'
    fi
}

workvm_host_card_olie_stack_has_front() {
    local g
    for g in "$@"; do
        [ "$g" = "front" ] && return 0
    done
    return 1
}

# yarn do front-management (mesmo como uid do host) não grava em árvore 0:0.
workvm_host_card_olie_chown_front_modules() {
    local fronts="$1"
    [ -d "$fronts" ] || return 0
    workvm_host_card_log "chown olie-fronts node_modules → $(id -u):$(id -g)"
    docker run --rm \
        -v "${fronts}:/app" \
        alpine:3.20 \
        sh -c 'for d in /app/node_modules /app/packages/*/node_modules; do
            [ -e "$d" ] || continue
            chown -R '"$(id -u):$(id -g)"' "$d"
            chmod -R u+rwX "$d"
        done'
}

# Infere back vs front: branch do CODE no olie-fronts, ou Card Spec claro de front.
# Default: só back (mais barato) quando não há sinal de front.
workvm_host_card_olie_infer_stack_groups() {
    local code="$1"
    local dir="${2:-}"
    local git_root fronts want_front=0 cards_root spec_repos
    git_root="$(workvm_host_card_git_root)"
    fronts="${git_root}/olie/olie-fronts"
    if [ -d "${fronts}/.git" ] || [ -f "${fronts}/.git" ]; then
        if git -C "$fronts" branch -a --list "*${code}*" 2>/dev/null | grep -q .; then
            want_front=1
        fi
    fi
    if [ "$want_front" != 1 ] && [ -n "$dir" ]; then
        cards_root="$(workvm_host_card_olie_cards_root "$dir" 2>/dev/null || true)"
        if [ -n "$cards_root" ]; then
            spec_repos="$(
                python3 "$(workvm_host_card_olie_repos_py "$dir")" \
                    --cards-dir "$cards_root" \
                    --code "$code" \
                    --git-root "$git_root" \
                    --dry-run \
                    --print spec 2>/dev/null || true
            )"
            case " $spec_repos " in
                *" olie-fronts "*) want_front=1 ;;
            esac
        fi
    fi
    if [ "$want_front" = 1 ]; then
        workvm_host_card_olie_normalize_stack_groups back front
    else
        workvm_host_card_olie_normalize_stack_groups back
    fi
}

# Resolve e persiste meta.stack_groups. Override: WORKVM_HOST_CARD_GROUPS.
workvm_host_card_olie_resolve_stack_groups() {
    local dir="$1"
    local code="$2"
    local meta groups_raw groups
    meta="${dir}/meta.json"

    groups_raw="$(python3 -c "import json;print(' '.join(json.load(open('$meta')).get('stack_groups') or []))" 2>/dev/null || true)"
    if [ -n "${WORKVM_HOST_CARD_GROUPS:-}" ]; then
        # shellcheck disable=SC2086
        groups="$(workvm_host_card_olie_normalize_stack_groups $(printf '%s' "$WORKVM_HOST_CARD_GROUPS" | tr ',+' ' '))"
        workvm_host_card_log "stack_groups override (env): $groups"
    elif [ -n "$groups_raw" ]; then
        # shellcheck disable=SC2086
        groups="$(workvm_host_card_olie_normalize_stack_groups $groups_raw)"
        workvm_host_card_log "stack_groups (meta): $groups"
    else
        groups="$(workvm_host_card_olie_infer_stack_groups "$code" "$dir")"
        workvm_host_card_log "stack_groups (inferido): $groups"
    fi

    WORKVM_HC_GROUPS="$groups" python3 - "$meta" <<'PY'
import json, os, sys
path = sys.argv[1]
groups = os.environ.get("WORKVM_HC_GROUPS", "back").split()
with open(path, encoding="utf-8") as f:
    meta = json.load(f)
meta["stack_groups"] = groups
with open(path, "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2)
    f.write("\n")
PY
    printf '%s\n' "$groups"
}

workvm_host_card_ensure_hook() {
    local id="$1"
    local dir="$2"
    local meta_repo git_root compose_dir port_base wt api_vendor
    local code dns_slug public_dns_slug front_env fronts
    local stack_groups want_front=0 selected_repos=""

    meta_repo="$(workvm_host_card_meta_repo)"
    git_root="$(workvm_host_card_git_root)"
    # shellcheck source=/dev/null
    source "${meta_repo}/lib/sandbox/common.sh"
    # shellcheck source=/dev/null
    source "${meta_repo}/olie/sandbox/project.sh"
    # shellcheck source=/dev/null
    workvm_host_card_source_proxy_lib olie "$id"
    # shellcheck source=/dev/null
    source "${meta_repo}/olie/sandbox/host-card-shared-data.sh"
    # shellcheck source=/dev/null
    source "${meta_repo}/lib/private_test_repos.sh"

    compose_dir="${dir}/compose"
    # Base = clones em ~/git/olie; runtime = worktrees do card (+ vendor/nm).
    local clone_root card_wt fronts_base
    clone_root="${git_root}/olie"
    fronts_base="${clone_root}/olie-fronts"
    card_wt="${dir}/worktree"
    port_base="$(python3 -c "import json;print(json.load(open('${dir}/meta.json'))['port_base'])")"
    code="$(python3 -c "import json;print(json.load(open('${dir}/meta.json')).get('code') or '')")"
    stack_groups="$(workvm_host_card_olie_resolve_stack_groups "$dir" "$code")"
    # shellcheck disable=SC2086
    workvm_host_card_olie_stack_has_front $stack_groups && want_front=1
    dns_slug="$(workvm_host_card_dns_slug "$code")"
    public_dns_slug="$(workvm_host_card_public_dns_slug "$id" "$dns_slug")"

    if [ ! -d "${clone_root}/api-main" ]; then
        workvm_host_card_log "clone ausente: ${clone_root}/api-main (rode project-setup olie no host)"
        return 1
    fi

    # Discover: meta + Card Spec + infer (+ LLM se ambíguo) → repos.json
    # antes de clonar produto / subir compose (cwd do LLM = só worktree/git).
    selected_repos="$(workvm_host_card_olie_discover_repos "$dir" "$code" "$want_front")" \
        || selected_repos="api-main"
    [ -n "$selected_repos" ] || selected_repos="api-main"
    export WORKVM_HC_OLIE_REPOS="$selected_repos"
    workvm_host_card_log "repos.json → $selected_repos"

    # Spec/LLM may add olie-fronts after the first stack guess (and meta may
    # still say back from an earlier open). Front repo ⇒ stack front.
    case " $selected_repos " in
        *" olie-fronts "*)
            if [ "$want_front" != 1 ]; then
                want_front=1
                stack_groups="$(workvm_host_card_olie_normalize_stack_groups $stack_groups front)"
                WORKVM_HC_GROUPS="$stack_groups" python3 - "$dir/meta.json" <<'PY'
import json, os, sys
path = sys.argv[1]
groups = os.environ.get("WORKVM_HC_GROUPS", "back front").split()
with open(path, encoding="utf-8") as f:
    meta = json.load(f)
meta["stack_groups"] = groups
with open(path, "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2)
    f.write("\n")
PY
                workvm_host_card_log "stack_groups (repos olie-fronts): $stack_groups"
            fi
            ;;
    esac
    if [ "$want_front" = 1 ] && [ ! -d "$fronts_base" ]; then
        workvm_host_card_log "clone ausente: ${fronts_base} (stack front)"
        return 1
    fi

    # Worktrees allowlist + meta; vendor/nm a partir da base.
    workvm_host_card_prepare_olie_isolation "$dir" "$code" || return 1
    wt="$card_wt"
    fronts="${card_wt}/olie-fronts"
    # Back-only sem clone de fronts: env/template e SB_FRONTS usam a base.
    if [ ! -d "$fronts" ]; then
        fronts="$fronts_base"
    fi
    api_vendor="${dir}/vendor"
    if [ "$want_front" = 1 ] && [ ! -d "${card_wt}/olie-fronts" ]; then
        workvm_host_card_log "olie-fronts worktree ausente (stack front): ${card_wt}/olie-fronts"
        return 1
    fi
    if [ ! -f "${api_vendor}/autoload.php" ]; then
        workvm_host_card_log "vendor do card ausente: ${api_vendor}"
        return 1
    fi

    workvm_sandbox_olie_ensure_sandbox_image || return 1
    workvm_host_card_olie_ensure_shared_data || return 1
    workvm_host_card_olie_provision_card_databases "$dns_slug" || return 1

    # Per-card Vite env (urls DNS); template from worktree (tracked) or base.
    front_env="${dir}/front.env.development.local"
    WORKVM_HC_SRC="${card_wt}/olie-fronts/packages/management/.env.development" \
        WORKVM_HC_SRC_FALLBACK="${fronts_base}/packages/management/.env.development" \
        WORKVM_HC_DEST="$front_env" WORKVM_HC_SLUG="$public_dns_slug" python3 <<'PY'
import os
from pathlib import Path
src = Path(os.environ["WORKVM_HC_SRC"])
if not src.is_file():
    src = Path(os.environ.get("WORKVM_HC_SRC_FALLBACK") or "")
dest = Path(os.environ["WORKVM_HC_DEST"])
slug = os.environ["WORKVM_HC_SLUG"]
lines = src.read_text(encoding="utf-8").splitlines() if src.is_file() else []
overrides = {
    "VITE_APP_API_URL": f"http://api.{slug}.olie.localhost",
    "VITE_APP_DEFAULT_DOMAIN": f"{slug}.olie.localhost",
    "VITE_APP_DEVELOPMENT_SUBDOMAIN": "devframe",
    "VITE_APP_LANDING_PAGE_URL": f"http://landing-page.{slug}.olie.localhost",
    "VITE_APP_ERP_PAGE_URL": f"http://erp.{slug}.olie.localhost",
    "VITE_REVERB_HOST": f"reverb.{slug}.olie.localhost",
    # Google test site key (pares com RECAPTCHA_SECRET de teste no API)
    "VITE_APP_RECAPTCHA_SITE_KEY": "6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI",
}
seen = set()
out = []
for line in lines:
    if not line or line.startswith("#") or "=" not in line:
        out.append(line)
        continue
    k, _, _ = line.partition("=")
    if k in overrides:
        out.append(f"{k}={overrides[k]}")
        seen.add(k)
    else:
        out.append(line)
for k, v in overrides.items():
    if k not in seen:
        out.append(f"{k}={v}")
dest.write_text("\n".join(out) + "\n", encoding="utf-8")
PY

    # Prefer APP_KEY from clone .env (já copiado para o worktree do card)
    local app_key=""
    if [ -f "${wt}/api-main/.env" ]; then
        app_key="$(grep -E '^APP_KEY=' "${wt}/api-main/.env" | head -1 | cut -d= -f2- || true)"
    fi
    if [ -z "$app_key" ]; then
        app_key="base64:AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA="
    fi

    # Front-tests no worktree do meta-repo do card (não o ~/git ao vivo).
    # A suíte saiu do meta: clone pessoal fabriciogferreira/olie-fronts-tests.
    local e2e_dir suite_branch=""
    if [ -d "${card_wt}/olie-fronts/.git" ] || [ -f "${card_wt}/olie-fronts/.git" ]; then
        suite_branch="$(git -C "${card_wt}/olie-fronts" branch --show-current 2>/dev/null || true)"
    fi
    if [ -z "$suite_branch" ]; then
        suite_branch="$(workvm_private_test_card_branch olie "$code" || true)"
    fi
    workvm_ensure_project_private_test_clones olie "${card_wt}/git/olie" "$suite_branch" || return 1
    workvm_ensure_project_private_test_clones olie "$clone_root" "" || true
    e2e_dir="${card_wt}/git/olie/olie-front-tests"
    if [ ! -d "$e2e_dir" ]; then
        e2e_dir="${card_wt}/git/olie/olie-e2e"
    fi
    if [ ! -f "${e2e_dir}/playwright.config.ts" ] || [ ! -d "${e2e_dir}/tests" ]; then
        workvm_host_card_log "olie-front-tests incompleto no meta worktree: ${e2e_dir} (clone fabriciogferreira/olie-fronts-tests)"
        return 1
    fi
    # O container grava relatório com outro uid (igual project-start e2e).
    mkdir -p "$e2e_dir/test-results" "$e2e_dir/playwright-report"
    # Artefatos de e2e antigo (0:0 → nobody) — chmod não apaga; chown via Docker.
    if find "$e2e_dir/test-results" "$e2e_dir/playwright-report" \
        -not -user "$(id -u)" -print -quit 2>/dev/null | grep -q .; then
        workvm_host_card_log "chown e2e leftovers → $(id -u):$(id -g)"
        docker run --rm \
            -v "${e2e_dir}:/e2e" \
            alpine:3.20 \
            chown -R "$(id -u):$(id -g)" /e2e/test-results /e2e/playwright-report \
            2>/dev/null || true
    fi
    chmod -R a+rwX "$e2e_dir/test-results" "$e2e_dir/playwright-report" 2>/dev/null || true

    mkdir -p "$compose_dir/artifacts"
    # Prefer card meta clone (worktree/git) over bare ~/git — otherwise a dirty
    # compose fix in the card is wiped on the next ensure before meta push.
    local compose_slim compose_gui compose_front compose_shared compose_e2e
    # meta_worktree já é …/worktree/git — rel SEM prefixo "git/" (senão
    # prefer_meta nunca acha o clone e copia slim/php -S stale do ~/git).
    compose_slim="$(workvm_host_card_prefer_meta_file olie "$id" \
        olie/sandbox/compose.slim.yml "${meta_repo}/olie/sandbox/compose.slim.yml")"
    compose_gui="$(workvm_host_card_prefer_meta_file olie "$id" \
        olie/sandbox/compose.gui.yml "${meta_repo}/olie/sandbox/compose.gui.yml")"
    compose_front="$(workvm_host_card_prefer_meta_file olie "$id" \
        olie/sandbox/compose.front.yml "${meta_repo}/olie/sandbox/compose.front.yml")"
    compose_shared="$(workvm_host_card_prefer_meta_file olie "$id" \
        olie/sandbox/compose.host-card-shared-data.yml \
        "${meta_repo}/olie/sandbox/compose.host-card-shared-data.yml")"
    compose_e2e="$(workvm_host_card_prefer_meta_file olie "$id" \
        olie/sandbox/compose.e2e-host.yml "${meta_repo}/olie/sandbox/compose.e2e-host.yml")"
    workvm_host_card_log "compose slim←$compose_slim"
    cp -f "$compose_slim" "$compose_dir/compose.yaml"
    cp -f "$compose_gui" "$compose_dir/compose.gui.yml"
    cp -f "$compose_front" "$compose_dir/compose.front.yml"
    # Shared MySQL/Redis/Mongo (compose.host-data) — sem mysql por card.
    cp -f "$compose_shared" "$compose_dir/compose.host-card-shared-data.yml"
    # Playwright MCP + suite — mesmo image olie/e2e da WorkVM
    cp -f "$compose_e2e" "$compose_dir/compose.e2e-host.yml"

    # RateLimiter login/magic-link no worktree (skip-worktree) — meta only, não PR.
    local patch_rl
    patch_rl="$(workvm_host_card_prefer_meta_file olie "$id" \
        olie/sandbox/host-card-patch-api-rate-limiters.py \
        "${meta_repo}/olie/sandbox/host-card-patch-api-rate-limiters.py")"
    if [ -f "$patch_rl" ]; then
        workvm_host_card_log "patch api-main RateLimiters (host-card e2e)"
        python3 "$patch_rl" "${card_wt}/api-main" \
            || workvm_host_card_log "rate-limiter patch falhou (seguindo)"
    fi

    local pname="hc-${id}"
    local db_suffix api_db testing_db redis_prefix
    local prev_e2e_token="" prev_e2e_uid=""
    db_suffix="$(workvm_host_card_olie_db_suffix "$dns_slug")"
    api_db="api_${db_suffix}"
    testing_db="testing_${db_suffix}"
    redis_prefix="hc_${db_suffix}_"
    # Reescrever .env apagava o token; o compose up seguinte subia o e2e vazio.
    if [ -f "$compose_dir/.env" ]; then
        prev_e2e_token="$(grep -E '^E2E_AUTH_TOKEN=' "$compose_dir/.env" | tail -1 || true)"
        prev_e2e_uid="$(grep -E '^E2E_USER_ID=' "$compose_dir/.env" | tail -1 || true)"
    fi
    {
        printf 'COMPOSE_PROJECT_NAME=%s\n' "$pname"
        printf 'SB_WORKTREE=%s\n' "$wt"
        printf 'SB_API_VENDOR=%s\n' "$api_vendor"
        # Clone .git no mesmo path absoluto dentro do container (worktree gitdir).
        printf 'SB_API_GIT=%s\n' "${clone_root}/api-main/.git"
        printf 'SB_FRONTS=%s\n' "$fronts"
        printf 'SB_FRONT_ENV=%s\n' "$front_env"
        printf 'SB_E2E=%s\n' "$e2e_dir"
        printf 'SB_DNS_SLUG=%s\n' "$public_dns_slug"
        printf 'SB_DB_DATABASE=%s\n' "$api_db"
        printf 'SB_MONGO_DATABASE=%s\n' "$api_db"
        printf 'SB_REDIS_PREFIX=%s\n' "$redis_prefix"
        printf 'SB_TESTING_DATABASE=%s\n' "$testing_db"
        # Placeholder: slim ainda interpola SB_MYSQL_INIT no serviço mysql
        # (profile unused); path vazio quebra o compose validate.
        printf 'SB_MYSQL_INIT=%s\n' "${meta_repo}/olie/sandbox/host-data-init"
        workvm_host_card_write_resource_env
        printf 'SB_PORT_API=%s\n' "$port_base"
        printf 'SB_PORT_FRONT=%s\n' "$((port_base + 1))"
        printf 'HOST_UID=%s\n' "$(id -u)"
        printf 'HOST_GID=%s\n' "$(id -g)"
        # GID do grupo dono de /var/run/docker.sock — olie-e2e group_add para
        # runApiTinker (fixtures DOP-1218/1179) sem EACCES no sock.
        printf 'DOCKER_GID=%s\n' "$(stat -c '%g' /var/run/docker.sock 2>/dev/null || echo 966)"
        printf 'APP_KEY=%s\n' "$app_key"
        printf 'COMPOSE_FILE=compose.yaml:compose.gui.yml:compose.front.yml:compose.host-card-shared-data.yml:compose.e2e-host.yml\n'
    } >"$compose_dir/.env"
    if [ -n "$prev_e2e_token" ] && [ -n "$prev_e2e_uid" ]; then
        printf '%s\n%s\n' "$prev_e2e_token" "$prev_e2e_uid" >>"$compose_dir/.env"
        workvm_host_card_log "E2E_AUTH_TOKEN preservado no rewrite do compose .env"
    fi

    workvm_host_card_apply_compose_limits "$compose_dir"

    # api-main sem .env (host sem post-clone): FrameSeeder usa
    # env('DEVELOPMENT_FRAME') → subdomain vazio → login
    # "Frame not found for subdomain" com Origin …/devframe.…
    if [ ! -f "${wt}/api-main/.env" ] && [ -f "${wt}/api-main/.env.example" ]; then
        workvm_host_card_log "api-main/.env ausente — copiando de .env.example"
        cp -n "${wt}/api-main/.env.example" "${wt}/api-main/.env" || true
    fi
    if [ -f "${wt}/api-main/.env" ]; then
        if grep -q '^DEVELOPMENT_FRAME=' "${wt}/api-main/.env"; then
            sed -i 's|^DEVELOPMENT_FRAME=.*|DEVELOPMENT_FRAME=devframe|' "${wt}/api-main/.env"
        else
            printf 'DEVELOPMENT_FRAME=devframe\n' >>"${wt}/api-main/.env"
        fi
        if grep -q '^APP_KEY=' "${wt}/api-main/.env"; then
            sed -i "s|^APP_KEY=.*|APP_KEY=${app_key}|" "${wt}/api-main/.env"
        else
            printf 'APP_KEY=%s\n' "$app_key" >>"${wt}/api-main/.env"
        fi
        # Google test secret — pares com site key do front.env (bypass local)
        if grep -q '^RECAPTCHA_SECRET=' "${wt}/api-main/.env"; then
            sed -i 's|^RECAPTCHA_SECRET=.*|RECAPTCHA_SECRET=6LeIxAcTAAAAAGG-vFI1TnRWxMZNFuojJ4WifJWe|' "${wt}/api-main/.env"
        else
            printf 'RECAPTCHA_SECRET=6LeIxAcTAAAAAGG-vFI1TnRWxMZNFuojJ4WifJWe\n' >>"${wt}/api-main/.env"
        fi
    fi

    # Site key de teste no Vite (senão o Google desafia no browser)
    if grep -q '^VITE_APP_RECAPTCHA_SITE_KEY=' "$front_env"; then
        sed -i 's|^VITE_APP_RECAPTCHA_SITE_KEY=.*|VITE_APP_RECAPTCHA_SITE_KEY=6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI|' "$front_env"
    else
        printf 'VITE_APP_RECAPTCHA_SITE_KEY=6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI\n' >>"$front_env"
    fi

    # APP_KEY + DEVELOPMENT_FRAME + RECAPTCHA no processo (mesmo sem .env montado)
    cat >"$compose_dir/compose.appkey.yml" <<EOF
services:
  app:
    environment:
      APP_KEY: \${APP_KEY}
      DEVELOPMENT_FRAME: devframe
      MANAGEMENT_URL: http://{subdomain}.${public_dns_slug}.olie.localhost
      RECAPTCHA_SECRET: 6LeIxAcTAAAAAGG-vFI1TnRWxMZNFuojJ4WifJWe
  http:
    environment:
      APP_KEY: \${APP_KEY}
      DEVELOPMENT_FRAME: devframe
      MANAGEMENT_URL: http://{subdomain}.${public_dns_slug}.olie.localhost
      RECAPTCHA_SECRET: 6LeIxAcTAAAAAGG-vFI1TnRWxMZNFuojJ4WifJWe
EOF
    # shellcheck disable=SC2016
    sed -i 's|^COMPOSE_FILE=.*|COMPOSE_FILE=compose.yaml:compose.gui.yml:compose.front.yml:compose.host-card-shared-data.yml:compose.e2e-host.yml:compose.appkey.yml|' \
        "$compose_dir/.env"

    local stack_label="olie-slim+shared-data"
    [ "$want_front" = 1 ] && stack_label="olie-slim+front+shared-data"
    python3 - "$dir/meta.json" "$pname" "$compose_dir" "$dns_slug" "$public_dns_slug" "$port_base" "$wt" "$api_vendor" \
        "$api_db" "$testing_db" "$redis_prefix" "$stack_label" <<'PY'
import json, sys
path, pname, compose_dir, slug, public_slug, port_base, wt, vendor, api_db, testing_db, redis_prefix, stack = sys.argv[1:13]
port_base = int(port_base)
with open(path, encoding="utf-8") as f:
    meta = json.load(f)
meta["compose_project"] = pname
meta["compose_dir"] = compose_dir
meta["stack"] = stack
meta["dns_slug"] = slug
meta["public_dns_slug"] = public_slug
meta["api_dns"] = f"http://api.{public_slug}.olie.localhost"
meta["front_dns"] = f"http://devframe.{public_slug}.olie.localhost"
meta["api_url"] = f"http://127.0.0.1:{port_base}"
meta["front_url"] = f"http://127.0.0.1:{port_base + 1}"
meta["api_worktree"] = wt
meta["api_vendor"] = vendor
meta["db_database"] = api_db
meta["testing_database"] = testing_db
meta["redis_prefix"] = redis_prefix
meta["shared_data"] = "hc-olie-data"
with open(path, "w", encoding="utf-8") as f:
    json.dump(meta, f, indent=2)
    f.write("\n")
PY

    # Outros cards: e2e não pode ficar Up se o app deles morreu.
    workvm_host_card_olie_stop_orphan_e2e || true

    # App/http/front com NetworkID de sb_net/hc-olie-data já recriada →
    # "network … not found" no up (mesmo heal do shared-data; DOP-1138).
    workvm_host_card_heal_card_stack_networks "$pname" hc-olie-data || true

    # back=app; front=+http+front-management+olie-e2e (front implica back).
    local -a up_services=(app)
    if [ "$want_front" = 1 ]; then
        up_services+=(http front-management olie-e2e)
        workvm_host_card_olie_chown_front_modules "${card_wt}/olie-fronts" || return 1
        workvm_host_card_log "compose up ($pname profile=slim groups=$stack_groups → ${up_services[*]})"
    else
        workvm_host_card_log "compose up ($pname profile=slim groups=$stack_groups → app; para front)"
    fi
    # Sem --build: Compose V2 constrói olie/e2e só se a image não existir.
    # prune + retry: close antigo / mut-cov deixavam address pools esgotados.
    workvm_host_card_compose_up "$compose_dir" "$pname" \
        --profile slim up -d --remove-orphans "${up_services[@]}" || return 1

    # Só back: não deixar front/e2e de um ensure antigo comendo RAM.
    if [ "$want_front" != 1 ]; then
        (
            cd "$compose_dir"
            set -a
            # shellcheck disable=SC1091
            source .env
            set +a
            export COMPOSE_PROJECT_NAME="$pname"
            docker compose --profile slim stop http front-management olie-e2e 2>/dev/null || true
        ) || true
    fi

    # Container antigo pode ainda ter unless-stopped — recreate só nesse caso.
    if [ "$want_front" = 1 ]; then
        local e2e_pol
        e2e_pol="$(docker inspect "hc-${id}-olie-e2e-1" --format '{{.HostConfig.RestartPolicy.Name}}' 2>/dev/null || true)"
        if [ "$e2e_pol" = "unless-stopped" ]; then
            workvm_host_card_log "olie-e2e ainda unless-stopped → recreate (restart: no)"
            (
                cd "$compose_dir"
                set -a
                # shellcheck disable=SC1091
                source .env
                set +a
                export COMPOSE_PROJECT_NAME="$pname"
                docker compose --profile slim up -d --force-recreate --no-deps olie-e2e
            ) || true
        fi
    fi

    # MySQL do slim nasce vazio — login no front falha sem migrate/seed
    # (mesma ideia do post-clone.sh da WorkVM).
    workvm_host_card_olie_migrate_seed "$compose_dir" "$pname" "$dir" || return 1

    # Token / RateLimiter patch mudam env do e2e e PHP do http — recreate front.
    if [ "$want_front" = 1 ]; then
        (
            cd "$compose_dir"
            set -a
            # shellcheck disable=SC1091
            source .env
            set +a
            export COMPOSE_PROJECT_NAME="$pname"
            docker compose --profile slim up -d --force-recreate --no-deps http olie-e2e front-management
        ) || {
            workvm_host_card_log "recreate http/e2e/front após token falhou"
            return 1
        }
        local e2e_token_len
        e2e_token_len="$(docker inspect "hc-${id}-olie-e2e-1" --format '{{range .Config.Env}}{{println .}}{{end}}' \
            | awk -F= '/^E2E_AUTH_TOKEN=/{print length($2)}')"
        if [ -z "$e2e_token_len" ] || [ "$e2e_token_len" = 0 ]; then
            workvm_host_card_log "olie-e2e subiu sem E2E_AUTH_TOKEN"
            return 1
        fi
    fi

    # Proxy DNS é obrigatório para e2e (E2E_* → *.{slug}.olie.localhost → :80).
    # Falha silenciosa → mass ERR_CONNECTION_REFUSED no Playwright (HISTORICO proxy).
    if ! workvm_host_card_proxy_ensure; then
        workvm_host_card_log "proxy DNS falhou no 1º ensure — retry após fix Caddyfile"
        workvm_host_card_proxy_fix_caddyfile_path 2>/dev/null || true
        workvm_host_card_proxy_ensure \
            || workvm_host_card_log "ERROR proxy DNS down — e2e em *.olie.localhost vai recusar conexão; portas :${port_base}/:$((port_base + 1)) ainda OK"
    elif ! workvm_host_card_proxy_probe "$public_dns_slug"; then
        workvm_host_card_log "WARNING proxy Up mas probe falhou em devframe.${public_dns_slug}.olie.localhost — confira Caddyfile / portas"
    fi

    workvm_host_card_log "API  http://api.${public_dns_slug}.olie.localhost  (→ :${port_base})"
    if [ "$want_front" = 1 ]; then
        # Playwright MCP aponta para o e2e deste card
        workvm_host_card_set_e2e_container "$id"
        workvm_host_card_log "Front http://devframe.${public_dns_slug}.olie.localhost  (→ :$((port_base + 1)))"
        workvm_host_card_log "e2e  hc-${id}-olie-e2e-1  (E2E_* → ${public_dns_slug}.olie.localhost)"
    else
        workvm_host_card_log "Front/e2e off (stack_groups=back) — use: workvm-host-card add --project olie --code ${code} --group front"
    fi
}

# Espera MySQL e aplica migrate (+ seed na primeira vez).
# Com card-db-cache: banco vazio tenta import (~80s); miss → migrate --seed
# (~390s) e grava dump para o próximo card no mesmo tip de migrations/seeders/factories.
workvm_host_card_olie_migrate_seed() {
    local compose_dir="$1"
    local pname="$2"
    local dir="$3"
    local _card_db_cache

    _card_db_cache="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/card-db-cache.sh"
    # shellcheck source=olie/sandbox/card-db-cache.sh
    source "$_card_db_cache"

    # Subshell so cd/.env do compose não vaza para o caller.
    (
        set -euo pipefail
        local i seeded=0 api_main cache_key
        cd "$compose_dir"
        set -a
        # shellcheck disable=SC1091
        source .env
        set +a
        export COMPOSE_PROJECT_NAME="$pname"

        workvm_host_card_log "aguardando MySQL compartilhado (olie-hc-mysql)…"
        for i in $(seq 1 60); do
            if docker exec olie-hc-mysql mysqladmin ping -h 127.0.0.1 -psandbox --silent 2>/dev/null; then
                break
            fi
            sleep 2
            if [ "$i" -eq 60 ]; then
                workvm_host_card_log "olie-hc-mysql não ficou healthy a tempo"
                exit 1
            fi
        done

        # Shared DB novo pode estar vazio mesmo com meta db_seeded=1 (migração do modelo antigo).
        db_name="${SB_DB_DATABASE:-api_main}"
        api_main="${dir}/worktree/api-main"
        tables="$(docker exec olie-hc-mysql mysql -uroot -psandbox -N -e \
            "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema='${db_name}'" 2>/dev/null || echo 0)"
        seeded="$(python3 -c "import json;print(json.load(open('${dir}/meta.json')).get('db_seeded') or 0)" 2>/dev/null || echo 0)"
        if [ "$seeded" = "1" ] && [ "${tables:-0}" -gt 0 ] 2>/dev/null; then
            workvm_host_card_log "migrate (banco já seedado: $db_name)"
            docker compose --profile slim exec -T app php artisan migrate --force
        else
            if workvm_olie_card_db_cache_try_import "$api_main" "$db_name"; then
                # Dump alinhado à chave; migrate --force só aplica delta se houver.
                workvm_host_card_log "migrate após card-db-cache import ($db_name)"
                docker compose --profile slim exec -T app php artisan migrate --force
            else
                workvm_host_card_log "migrate --seed (banco vazio: $db_name; memory_limit=1G)"
                docker compose --profile slim exec -T app \
                    php -d memory_limit=1G artisan migrate --seed --force
                if cache_key="$(workvm_olie_card_db_cache_key "$api_main" 2>/dev/null)"; then
                    workvm_olie_card_db_cache_store "$db_name" "$cache_key" \
                        || workvm_host_card_log "card-db-cache: store falhou (seguindo)"
                fi
            fi
            python3 - "$dir/meta.json" <<'PY'
import json, sys
p = sys.argv[1]
m = json.load(open(p, encoding="utf-8"))
m["db_seeded"] = 1
json.dump(m, open(p, "w", encoding="utf-8"), indent=2)
open(p, "a", encoding="utf-8").write("\n")
PY
        fi
        # Seed sem DEVELOPMENT_FRAME cria work frame com subdomain ""
        # (já com FrameRelationship + Property). Origin pede "devframe".
        # Só promove o frame com vínculos — nunca cria órfão novo.
        workvm_host_card_log "garantindo frame subdomain=devframe (rename, sem órfão)"
        docker compose --profile slim exec -T -e DEVELOPMENT_FRAME=devframe app php -r '
require "vendor/autoload.php";
$app = require "bootstrap/app.php";
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use App\Models\Frame;
use App\Enums\Marketplace\FrameTypeEnum;
$empty = Frame::where("subdomain", "")->where("type", FrameTypeEnum::WORK->value)->first();
$dev = Frame::where("subdomain", "devframe")->first();
if ($empty && $dev && $empty->id !== $dev->id) {
    $dev->subdomain = "devframe-orphan-" . substr($dev->id, -8);
    $dev->save();
    $empty->subdomain = "devframe";
    $empty->save();
    echo "promoted {$empty->id}\n";
} elseif ($empty && ! $dev) {
    $empty->subdomain = "devframe";
    $empty->save();
    echo "renamed {$empty->id}\n";
} else {
    echo "ok subdomain=" . ($dev?->subdomain ?? "none") . "\n";
}
' || true
        # Suite e2e completa no host compartilha IP → throttle:api (default 160/min)
        # estoura mid-run (429 too_many_requests). Teto alto só neste seed local.
        workvm_host_card_log "frames.rate_limit_per_minute=10000 (e2e host-card)"
        docker compose --profile slim exec -T app php -r '
require "vendor/autoload.php";
$app = require "bootstrap/app.php";
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use App\Models\Frame;
$n = Frame::query()->update(["rate_limit_per_minute" => 10000]);
echo "updated {$n}\n";
' || workvm_host_card_log "rate_limit bump falhou (seguindo)"
        docker compose --profile slim exec -T app php artisan config:clear || true

        # Framed Sanctum token → E2E_AUTH_TOKEN (loginAsE2EUser pula /auth+identify).
        workvm_host_card_log "mint E2E_AUTH_TOKEN (tester@olie.ai / devframe)"
        local mint_out token_line uid_line mint_err mint_ok=0 mint_try
        mint_err="$(mktemp)"
        for mint_try in 1 2 3 4 5; do
            mint_out="$(docker compose --profile slim exec -T -e DEVELOPMENT_FRAME=devframe app php -r "$(cat <<'PHPEOF'
require "vendor/autoload.php";
$app = require "bootstrap/app.php";
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
use App\Models\User;
use App\Models\Frame;
$email = getenv("E2E_USER") ?: "tester@olie.ai";
$user = User::where("email", $email)->first();
$frame = Frame::where("subdomain", "devframe")->first();
if (! $user || ! $frame) { fwrite(STDERR, "missing user/frame\n"); exit(1); }
$plain = $user->createToken("e2e-host-card", ["management:access"], null, $frame->id)->plainTextToken;
echo "E2E_AUTH_TOKEN=" . $plain . "\n";
echo "E2E_USER_ID=" . $user->id . "\n";
PHPEOF
)" 2>"$mint_err")" || mint_out=""
            token_line="$(printf '%s\n' "$mint_out" | grep '^E2E_AUTH_TOKEN=' | tail -1 || true)"
            uid_line="$(printf '%s\n' "$mint_out" | grep '^E2E_USER_ID=' | tail -1 || true)"
            if [ -n "$token_line" ] && [ -n "$uid_line" ]; then
                mint_ok=1
                break
            fi
            workvm_host_card_log "mint E2E_AUTH_TOKEN tentativa ${mint_try}/5 falhou"
            sleep 2
        done
        if [ "$mint_ok" != 1 ]; then
            workvm_host_card_log "mint E2E_AUTH_TOKEN falhou: $(tr '\n' ' ' <"$mint_err" | cut -c1-240)"
            rm -f "$mint_err"
            exit 1
        fi
        rm -f "$mint_err"
        # Upsert into compose .env (olie-e2e interpolates ${E2E_AUTH_TOKEN}).
        # Sanctum plainTextToken is `id|hash` — must be single-quoted: pest
        # (`workvm-host-card-pest`) does `source .env` and bare `|` is a pipe.
        local token_val uid_val
        token_val="${token_line#E2E_AUTH_TOKEN=}"
        uid_val="${uid_line#E2E_USER_ID=}"
        token_val="${token_val#\'}"
        token_val="${token_val%\'}"
        uid_val="${uid_val#\'}"
        uid_val="${uid_val%\'}"
        grep -v '^E2E_AUTH_TOKEN=' .env | grep -v '^E2E_USER_ID=' >.env.hostcard.tmp || true
        mv .env.hostcard.tmp .env
        printf "E2E_AUTH_TOKEN='%s'\nE2E_USER_ID='%s'\n" "$token_val" "$uid_val" >>.env
        workvm_host_card_log "E2E_AUTH_TOKEN gravado no compose .env (quoted)"
    ) || return 1
}
