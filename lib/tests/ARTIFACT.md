# Tests artifact (manager → agent)

Problema: o gate era só o Pest do `api-main`. Card que mexia em `olie-fronts`,
`backoffice`, `landing`, `websocket` ou nos specs e2e passava sem teste/lint desses
repos, e o agente gravava o handoff como verde. O manager **Tests** roda o runner
de cada repo alterado e grava um artefato único; o agente só lê.

## Onde vive

```
${XDG_DATA_HOME:-~/.local/share}/project-card-manager/tests/<project>/<code-lower>/
  latest.json   # modo full (fecha o gate)
  latest.md
  changed.json  # modo Test Changed (smoke — NUNCA fecha o gate)
  changed.md
  <timestamp>/  # cópia + um .log por repo
```

## O que roda

Só repos que o card **alterou** (commits vs base + staged + unstaged + untracked).

### Olie

| Repo | Runner (full) | Test Changed |
| --- | --- | --- |
| `api-main` | Pest suite completa (`workvm-host-card-pest`) + ledger XDG quando verde | só os `*Test.php` alterados |
| `olie-fronts` | `yarn lint` (+ `lint-cockpit` se cockpit/ui) + `node --test` dos `*.test.mjs` | igual (ts-check é do projeto todo) |
| `backoffice` | `pnpm typecheck` + `pnpm lint` | typecheck + eslint nos arquivos alterados |
| `landing` | `pnpm typecheck` + `lint` + `test:unit` (vitest unit+nuxt) | typecheck + eslint + `vitest related` |
| `websocket` | `npm run lint` | eslint nos arquivos alterados |
| `olie-front-tests` (ex-`olie-e2e`) | **Vitest** (`unit/`) + **Playwright** (default full; `E2E_SUITE=essential`/`ux`/`smoke`/`off`). Vitest: Docker `node:22` + npm (`OLIE_FRONTS_ROOT=/fronts`). Agente: `workvm-host-card-front-unit` | Vitest se `unit/` (ou fronts) mudou; Playwright se `*.spec.ts` mudou |

### Locav

| Repo | Runner (full) | Test Changed |
| --- | --- | --- |
| `LocavApi` | Pest no container host-card `app` se existir; senão Pest no sandbox `tests-<code>-0` (sem fallback `locav-backend`) | só `*Test.php` alterados |
| `locav-front` | `bun install --frozen-lockfile` e depois `bun run lint` | igual |

Cypress (`test-ui`) **não** entra neste gate — permanece no autor / gap.

### Televisão

| Repo | Runner (full) | Test Changed |
| --- | --- | --- |
| `televisao-api` | Pest no `hc-<id>-backend-1` (`/srv`) | só `*Test.php` alterados |
| `televisao-front` / `televisao-meet-front` | `bunx biome check .` | igual |
| `televisao-meet-core` | `bun test` | igual |
| `televisao-*-e2e` | **Vitest** (`unit/`) + **Playwright** quando o front correspondente ou a suíte mudou. Vitest: Docker `node:22` + npm (`TELEVISAO_FRONT_ROOT` / `TELEVISAO_MEET_FRONT_ROOT=/fronts`). Agente: `workvm-host-card-front-unit --project televisao` | Vitest se `unit/` (ou front) mudou; Playwright se `*.spec.ts` mudou |

### Opbed

| Repo | Runner (full) | Test Changed |
| --- | --- | --- |
| `opbed-backend` | Pest no `hc-<id>-backend-1` (`/srv`); full suite passa `--ci` **antes** de `--parallel` (artisan rejeita `--ci` depois de `--parallel`); **não** injeta `APP_ENV` / `CACHE_STORE` / `DB_DATABASE` / `PEST_TIA_LOCALLY` (`locally()` em `Pest.php` ignora `=0`; `--ci` desliga TIA) | só `*Test.php` alterados |
| `opbed-frontend` | `bun run lint` + `bun run test --run` + `bunx playwright install chromium` + Playwright no `hc-<id>-frontend-1`; `PLAYWRIGHT_BROWSERS_PATH=/ms-playwright` (imagem builda como root, compose roda como `HOST_UID`) | eslint / vitest related / specs alterados |

Clones: prefere `worktree/<repo>` do card; se ausente (host-card TV/Opbed monta live),
usa `$GIT_ROOT/televisao/<repo>` — o mesmo fallback do `resolve_api_main`. Sem isso
o gate fecha `empty` com `clone ausente no card` em segundos. Locav idem
(`$GIT_ROOT/locav/<repo>`). E2E TV: cópia no meta do card quando existe; senão
`$GIT_ROOT/televisao/televisao-*-e2e`.

- Lint e typecheck contam como teste nos repos sem suíte.
- `landing` `test:e2e` fica de fora (precisa do site no ar).
- Node/Bun rodam no host ou em container efêmero; cache em `~/.cache/workvm-tests/`. Antes do install yarn/pnpm/npm, `ensure_node_modules_writable` entrega `node_modules` (raiz e `packages/*/node_modules`) ao uid do host quando o diretório não é gravável.
- **e2e** Olie precisa do grupo `front` (`hc-<id>-olie-e2e-1`). Antes do Playwright, `ensure_olie_e2e_config_bind` compara o inode de `playwright.config.ts` host×container e force-recrea o serviço se o file bind estiver stale (pós-checkout). Sem `E2E_AUTH_TOKEN` no container, o runner recrea o e2e se o compose `.env` tiver o token; se os dois estiverem vazios, o repo sai `error` (não falha 100+ specs no `/auth`). Televisão: `hc-<id>-televisao-front-e2e-1` / `…-meet-front-e2e-1` no compose do card (`compose.e2e-host.yml`); ensure/Tests usam **DNS do card** (`front_dns`/`api_dns`); se o DB do card estiver sem users, rodam `php artisan db:seed`; a suite vai via `./run.sh` (`E2E_COMPOSE_PROJECT=hc-<id>`, `E2E_API_CONTAINER=hc-<id>-backend-1`, `E2E_SKIP_COMPOSE=1`). O meet-front do card escuta em `port_base+2`; Tests sobe o serviço `meet-front` se essa URL ainda não responder. `docker exec` do host-card não usa `-T`. Login ainda pode ter `televisao-front-e2e` fixo (`E2E_COMPOSE_DIRS`). **Workers:** default `E2E_WORKERS=12` no Olie e na Televisão (menu Tests incluso).

## `latest.json` (version 2)

| Campo | Significado |
| --- | --- |
| `version` | `2` |
| `project` / `code` / `mode` | Card; `full` \| `changed` |
| `measured_at` | ISO local |
| `status` | `pass` \| `needs_work` \| `error` \| `empty` |
| `tip` | tip do `api-main` (compat com o Pre-QA) |
| `repos[]` | `name`, `status` (`pass` `fail` `error` `skipped`), `runner`, `reason`, `changed_count`, `tip`, `dirty`, `exit_code`, `duration_s`, `log`, `summary`/`failures` (Pest), `tail` (se vermelho) |
| `failures` | Lista achatada `repo: teste/arquivo` |
| `agent_action` | Instrução se vermelho/erro; senão `null` |
| `log_dir` | Pasta da corrida |

`status`: `needs_work` se algum repo falhou; `error` se algum não pôde rodar (ambiente);
`pass` se todos os que rodaram passaram; `empty` se nenhum repo alterado precisava rodar.

## Gate

O agente só grava `pre-qa-docs.json` com `latest.json` em `pass` (ou `empty`) e **todos**
os repos alterados verdes. `error` não é verde: avisar o usuário, não gravar.

## Fluxo

1. Usuário: manager → **Tests** (ou **Test Changed** para smoke).
2. Script grava o artefato; Pest verde faz upsert no ledger XDG (`sha:` tip).
3. Re-run de **Tests** (modo full, todos os projetos com runner Pest: olie, locav, televisao, opbed): se o repo Pest da corrida full anterior já está `pass` e a árvore da API não mudou (tip + fingerprint do worktree), o Pest **não** roda de novo. O `repos[]` reaproveita `pass` com `reason` `já passou nesta árvore; Pest não reexecutado`. Os outros repos alterados continuam rodando. Se o Pest rodar de novo, o log diz o motivo. Force: `WORKVM_TESTS_FORCE_PEST=1`. **Test Changed** não reaproveita.
4. Agente: `pass` → docs + Pre-QA; `needs_work` → corrige `failures`/log; `error` → avisa o usuário (ambiente).
