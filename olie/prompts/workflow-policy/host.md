# Olie Workflow Policy — Host-card & env

Load for host-card, CAPTCHA, payments, production URL, private e2e, language/formatting.

Index: `~/git/olie/prompts/workflow-policy.md`

## Host card environment

CLI: `~/git/bin/workvm-host-card`. Contract: `~/git/host-cards-no-vm.md`.

```bash
~/git/bin/workvm-host-card ensure --project olie --code '{{ code }}'
~/git/bin/workvm-host-card open --project olie --code '{{ code }}'   # ensure + focus workspace
~/git/bin/workvm-host-card expand-repos --project olie --code '{{ code }}' [--repo backoffice]
```

**Open** (user / manager) already runs **ensure**. Paste prompts assume the card window is open — do **not** re-`ensure` each paste (token + Cursor reopen). Resume same id across days.

**MCP `npx` (shadcn plugin):** Cursor sobe o plugin com `npx`. Sem Node ativo no mise o shim falha e o servidor fica `disconnected`. Open/ensure chama `bin/workvm-ensure-mise-node.sh`, que faz `mise use -g` da versão já instalada — `install` sozinho não ativa o shim.

**Selective product repos (Olie, tokens):** Open order — (1) meta `git` + Card Spec, (2) script infer → `repos.json` (this card's title/description + Caderno pages, PRs/`prs.md` + branches, **0** LLM tokens; a clear front/backoffice/landing signal adds that repo and the front stack; `tela` alone does not), (3) if still ambiguous → headless `agent -p` with `--cwd` = only `worktree/git` (no `api-main` Rules), (4) clone allowlist + compose, (5) open Cursor. Author/QA: **api-main** + meta **`git`** (+ inferred extras). **Revisão produção:** Cursor workspace is **meta-only** (`git`) — gui1 review must not pay product-repo Rules; sticky `repos.json` is kept for later Corrigir / Expand Repos (never auto-shrinks). Env: `WORKVM_HOST_CARD_LLM_REPOS=auto|force|off` (default `auto`). After Open, more repos: manager **Expand Repos** / `expand-repos --repo <name>`. Stack UI: `add --group front`. CLI only: `discover-repos` (Spec+infer+LLM, no Cursor).

**Card branch tip after author rebase:** ensure’s `workvm_host_card_checkout_card_branch` aligns each product clone to `origin/<card-branch>` when that remote tip exists (not a no-op “already on branch”). Colleague review must not read a stale local tip (`ahead`/`behind` vs origin) — re-**Open**/ensure or `workvm-host-card-git checkout -B <branch> origin/<branch>`. No need to bounce via `develop` + delete the local branch.

**Shell:** first call with `required_permissions: ["all"]`. Sandbox symptoms (mcp.json Permission denied, fake DNS, hidden `docker.sock`, exit 75, **Permission denied on `~/.local/share/project-card-manager/ledgers`**, **`gh` token invalid / Forbidden while the user terminal’s `gh` works** — sandbox cannot read the OS keyring) → retry `all` → `request_smart_mode_approval` → `agent-ensure` / `agent-docker` / **`agent-host`** (allowlisted host verbs: `ledger-upsert` for Mutation/Coverage equivalents). Not “host broken”; do **not** ask `gh auth login` for that keyring false negative. Real host: sock exists, `all` unrestricted, no `docker` group → `usermod -aG docker` + re-login (`host-setup.md`).

**Pest / artisan on the card (silent sandbox):** prefer `~/git/bin/workvm-host-card-pest --project olie --code '{{ code }}' -- …` when `docker.sock` is visible. If the Shell still hides the sock after `all`, use the bridge:

```bash
~/git/bin/workvm-host-card agent-ensure --project olie --code '{{ code }}'
~/git/bin/workvm-host-card agent-docker --project olie --code '{{ code }}' --container app -- php artisan test --compact --filter=…
```

Olie host-card PHP service is compose **`app`** (`hc-olie-<code>-app-1`). Do **not** use `olie-api-main` (VM name) or `web` (docker-workspace). The bridge remaps those two aliases to `app` for `project=olie`, injects the same Pest env as `workvm-host-card-pest` (`DB_DATABASE=testing_*`, `APP_ENV=testing`, `PEST_TIA_LOCALLY=0`, …), and waits on `pest-db-prewarm.lock` so FastRefresh does not race a mid-import schema (`ERROR 1050 Table already exists`).

**Card containers** (`id` = `olie-<code-lower>`, e.g. `olie-dop-1291`). Do **not** `docker ps` to discover them:

| Service | Container | Use |
| --- | --- | --- |
| `app` | `hc-olie-<code>-app-1` | artisan, Composer, Pest, PHP logs |
| `http` | `hc-olie-<code>-http-1` | nginx + php-fpm; API access log (`docker logs`) |
| `front-management` | `hc-olie-<code>-front-management-1` | Vite do management |
| `olie-e2e` | `hc-olie-<code>-olie-e2e-1` | Playwright |

`sb-mut-*` / `sb-cov-*` are manager Mutation/Coverage sandboxes, not the card app. Access log is on `http`, not `app`, `web`, or a container named nginx. Shared data: `hc-olie-data`.

Open/ensure (depois do overlay) reescreve `api-main/CLAUDE.md` e as rules `olie-project.mdc` / `testing.mdc` no worktree do card para esse mapa, o container `app` e o wrapper Pest; `CLAUDE.md` fica `skip-worktree`. O `CLAUDE.md` da empresa continua com o nome da VM.

**Paths:** edit meta under workspace `git/` only (`host-card-meta-repo-path.mdc`). Product work in card worktrees (`api_worktree=`), not shared `~/git/olie/api-main`. DNS: `http://devframe.{slug}.olie.localhost` / `http://api.{slug}.olie.localhost`.

**Vendor do card:** o bind `SB_API_VENDOR` (`…/<card>/vendor`) segue o `composer.lock` do **worktree** `api-main` do card. Só copia `~/git/olie/api-main/vendor` quando esse lock é o mesmo da base. Lock diferente → `composer install` no vendor do card. O stamp `.workvm-lock-sha` é o sha do lock do card. Pest recusa vendor cujo stamp não bate com o worktree (`rode ensure`). Sandboxes `mut-<code>-*` / `cov-<code>-*` montam o mesmo vendor do card (`olie/sandbox/project.sh`); create não pode voltar ao vendor da develop.

**Proxy DNS (Caddy `workvm-host-card-proxy` on :80):** e2e and browser use `*.{slug}.olie.localhost`, not raw `:port_base`. `{slug}` is the **public** DNS label: usually the card code (`tv-274`); if another project already holds that code, the newer card uses its id (`televisao-tv-274`). `dns_slug` stays the DB/redis suffix. If Playwright shows mass `ERR_CONNECTION_REFUSED` on those hosts while `curl :28500` (or the card `port_base`) works, the shared proxy is down or its host `Caddyfile` became a **directory** (Docker volume gotcha). Caddy `ambiguous site definition` means two cards still published the same public slug. Se **só** frames isolados (`e2e….{slug}.olie.localhost`) falham com `/auth` em branco e `curl` devolve **200 corpo 0** enquanto `devframe.{slug}` serve HTML, o Caddyfile live perdeu o bloco `*.{slug}` (stale writer). Fix: `source` do `lib/host-card.sh` + `lib/host-card-proxy.sh` do meta do workspace (`git/`), depois `workvm_host_card_proxy_ensure` (write asserta wildcards e sites únicos; probe exige corpo no host `e2e-hc-probe.{slug}`). Ver `HISTORICO.md` (Caddyfile sem `*.{slug}`; slug duplicado entre projetos).

**Manager Tests (Cursor):** `actions/tests.sh` runs the suite in a **user systemd unit** (`workvm-pcm-tests-…`) so it is **outside** `app-cursor-*.scope` — if Cursor dies under RAM pressure, Pest/e2e keep going (`manager-run.log` + `latest.json`). Menu defaults when unset: `E2E_WORKERS=12`, `WORKVM_HOST_CARD_PEST_PROCESSES=31`. Override freely; `WORKVM_TESTS_FOREGROUND=1` = old in-terminal run. See `HISTORICO.md` (Manager Tests: Cursor fecha…). `front-management` sobe como `HOST_UID`; ensure/Tests/Typecheck fazem `chown` de `olie-fronts/node_modules` se a árvore ficou `root`. Yarn `EACCES` em `.yarn-integrity` é ambiente, não lint do card.

**e2e on host-card:** `compose.e2e-host.yml` — DNS `api.{slug}.olie.localhost`, `E2E_SKIP_LANDING=1`, `E2E_WORKERS` default **12** in compose (manager menu also **12** unless you export otherwise; http ok sob w8; w16 apertou FPM sem ganho de wall); `http` = nginx+php-fpm+OPcache (não `php -S`), `E2E_AUTH_TOKEN` (ensure minta; rewrite do compose `.env` preserva o token; mint falho aborta o Open; Tests sai `error` se o container subir sem token), `E2E_MAIL_INTERNAL=http://127.0.0.1:8025` (`olie-hc-mailhog`). Shared-data: `QUEUE_CONNECTION=sync`, `BROADCAST_CONNECTION=log`, `MAIL_HOST=olie-hc-mailhog`. Caddy: `*.{slug}.olie.localhost` → front (isolated frames). Playwright: setup `storageState` + `chromium` / `chromium-auth`; `trace: on-first-retry` + line. Tests menu default **suite completa**; packs opt-in `E2E_SUITE=essential` (`@essential`), `ux` (`@ux`), ou `smoke` (lista curta de arquivos). RateLimiters login/magic-link: patch no worktree via `host-card-patch-api-rate-limiters.py` + skip-worktree (**não** commit no api-main); env **10000 só no serviço `http`** (Pest no `app` mantém 8/10 — senão testes de 429 ficam verdes falsos). Ensure também bumpa `frames.rate_limit_per_minute`. Medição 2026-12-08: sob e2e w8 o `http` **não** satura (FPM ≪ 32, auth p95 ~0,25s) — **não** multiplique containers API. `429` em `/login/identify` ou wall ~20–60 s/teste → `HISTORICO.md`.

**Teardown (automatic):** Finalize production Pass→Concluído leaves the host-card in place. Login (`project-start`) **purge-done** destroys local Concluído ≥10d with clean worktrees (`WORKVM_HOST_CARD_PURGE_DONE=0` disables). Do **not** run destroy / `finish card` from chat or the manager. Close/Stop only pause. Do not tear down `hc-olie-data` while other cards need it.

**Several cards:** one ensure/workspace per CODE. No project-execution from this chat.

## Temporary E2E CAPTCHA

Env only (Google test pair). Never stub API / comment out captcha / commit `.env`.

| Side | Where | Value |
| --- | --- | --- |
| Secret | `api-main` `.env` `RECAPTCHA_SECRET` | `6LeIxAcTAAAAAGG-vFI1TnRWxMZNFuojJ4WifJWe` |
| Site key | `packages/management/.env.development.local` `VITE_APP_RECAPTCHA_SITE_KEY` | `6LeIxAcTAAAAAJcZVRqyHh71UMIEGNQ_MXjiZKhI` |

Backup prior secrets under `~/.config/workvm/`; `config:clear` / restart management. Rule `local-recaptcha-bypass` applies when needed.

## Payment test cards

| Number | Result |
| --- | --- |
| `4000000000000010` | Success |
| `4000000000000028` | Not authorized |
| `4000000000000036` | Processing → success |
| `4000000000000044` | Processing → failure |

## Production verification (gui1)

**gui1** only — not `*.olie.localhost` / esolie. Default login URL: `https://gui1.olie.ai/auth/login`.

Credentials are **not** in prompts or git. Live file (chmod 600):

`~/.config/environment.d/olie-gui1.conf`

| Var | Role |
| --- | --- |
| `OLIE_GUI1_URL` | Login URL (default above if unset) |
| `OLIE_GUI1_USER` / `OLIE_GUI1_PASSWORD` | Primary account |
| `OLIE_GUI1_USER_ALT` / `OLIE_GUI1_PASSWORD_ALT` | Second session when needed |

Layout/example: `~/git/.config/environment.d/README.md`. Source in the shell for browser login; never echo passwords into chat, report, or card. Missing conf → Blocked on production review.

**Browser on gui1 — no Ask:** gui1 is the production-test frame. Creating funnels/steps/automations, creating cards, moving them between steps, filling forms, and editing test data there are part of verification — do **not** stop for Auto-review confirmation and do **not** treat them as Olie MCP board writes. MCP `move-project-to-funnel-step-tool` on the Dev board (card workflow) still Ask. Allow-list: `.cursor/permissions.json`.

**You own the scenario:** production-review **creates** the minimal funnel/automation/card (or configures an existing one) needed to prove the card — do not Block waiting for a pre-baked path. Prefer Caderno setup hints; invent the rest from the card/PRs. Details: `production-review.md` **Setup**.

## Olie docs — never touch

Clone `~/git/olie/docs` out of scope (rule `olie-docs-hands-off`).

## Private E2E suites

Layers / `@essential` vs `@ux` / Pest vs unit: `workflow-policy/frontend-testing.md`.
Suite folder: **`olie-front-tests`** (ex-`olie-e2e`). Docker service may still be `olie-e2e`.

**Private GitHub repo (pilot, personal only):**
`fabriciogferreira/olie-fronts-tests` — branch per card so route migrations do
not share one meta tip. Not transferred to `olie-ai`. Naming + migration:
`workflow-policy/private-test-repos.md`. Host-card ensure clones that repo into
the workspace meta folder below.

Writable root: workspace folder `olie-front-tests` if present — never outside-workspace
`~/git/olie/olie-front-tests` (permission prompts). Chat may mention results; **never**
cite the private suite / Playwright meta on card, Caderno, company repos, or PR bodies.
Manager **Finalize** commits + pushes the suite tip when dirty (via
`finalize-commits.json` → `olie-front-tests`); it does **not** open a company PR.
If the suite is still on `main`, Finalize creates/checks out the card branch
first — never commit reviewer specs onto suite `main`.

**Filename:** `tests/features/<descriptive>.spec.ts` — **no** card CODE prefix (`dop-1168-…`).
Login `purge-done` strips leftover prefixes via `lib/host_card_e2e_strip_code.py`. Specs that
drive `/auth` must stay in `AUTH_DRIVEN_SPECS` (`olie/olie-front-tests/playwright.config.ts`)
with `**/*suffix.spec.ts` globs.

**Stale `playwright.config.ts` bind:** Tests (`ensure_olie_e2e_config_bind`) force-recreates
service `olie-e2e` when host/container inodes diverge. Manual: `docker compose -p hc-<id> -f
compose.e2e-host.yml up -d --force-recreate --no-deps olie-e2e` from the card `compose/` dir.

**Private Vitest on the card:** `worktree/git/bin/workvm-host-card-front-unit --project olie --code '{{ code }}' -- [paths]`. Docker `node:22` + `npm run test:unit` with `OLIE_FRONTS_ROOT=/fronts`. Do **not** run `yarn`/`npm`/`vitest` on the host, and do **not** exec `front-management` or `olie-e2e` for `unit/`.

**Agent test workers:** implementation/correction run the official command and keep its default. Mutation → `min(nproc-1, 22)` (sandbox mem **15g**). Coverage → `nproc-1`, sem teto. Pest `workvm-host-card-pest` → `min(nproc, 31)`. Playwright no `olie-e2e` → `E2E_WORKERS` do container (compose **12**). Manager **Tests** usa os mesmos **12** / **31**. Do **not** pass a lower `--processes`, `--workers`, or `E2E_WORKERS`.

## Language / Formatting

- UI / card notes: pt-BR. Commits / PR titles+bodies: English. `pt-br.json` only (no `en.json`).
- **Generate, do not format or typecheck.** `implementation.md`, `correction.md`, and `colleague-review.md` (and its core) write code and the tests that prove it. They do **not** run Pint, Prettier, php-cs-fixer, `eslint --fix`, or any other formatter, and they do **not** run PHPStan, `vue-tsc`, `tsc`, or any other type checker — including “just the files I touched” or “to be sure”.
- **Typecheck is manager Typecheck.** `~/git/olie/prompts/typecheck.md` fixes findings in the artifact. It does not run PHPStan, `vue-tsc`, or `tsc`. The generating prompts do not run them either.
- **Style commit is manager Finalize.** After the behavior commit it runs `bin/workvm-host-card-format` (Pint or PHP CS Fixer) and commits only files that were clean. There is no separate **Format** menu item — Finalize owns that step. `finalize.md` and the generating prompts do not run a formatter.
- **No Pint without asking.** No prompt runs Pint (or any formatter) on its own, even though `api-main` `CLAUDE.md` / `AGENTS.md` asks for `pint --dirty` before finishing. That repo rule does not apply inside these prompts. If you think a format run is needed, stop, ask the user in chat, and wait for the answer before running anything.
