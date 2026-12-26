# Sandboxes — Olie

Ambientes isolados **dentro** da WorkVM do Card (`olie-{code}`), sem clonar
VM por tarefa. Mesma CLI da Televisão: `~/git/bin/workvm-sandbox`.

Orquestração (colleague review, exclusive vs compatible, shard de
mutation): **[ORCHESTRATION.md](./ORCHESTRATION.md)**.

## Uso

```bash
# Na guest do Card (project-setup olie já rodou; imagem olie/api-main existe)
~/git/bin/workvm-sandbox create --name mut-envelope --project olie --profile mutation
~/git/bin/workvm-sandbox create --name tests-a --project olie --profile tests
~/git/bin/workvm-sandbox create --name e2e-c --project olie --profile e2e

# Pest / mutation — NÃO usar docker exec olie-api-main (DB da host-card)
~/git/bin/workvm-sandbox job run mut-envelope -- \
  php artisan test --compact tests/Feature/AI/AiAgentContextResponseEnvelopeTest.php

~/git/bin/workvm-sandbox destroy mut-envelope
```

CLI default: **sem teto** (`WORKVM_SANDBOX_MAX=0`). No dreno de mutation/coverage
o prompt manda **warm pool** `N = min(arquivos, 4)` (ou `2` se RAM apertada) e
reuso de slot — ver ORCHESTRATION. Cap explícito: `WORKVM_SANDBOX_MAX=N`.

Host-card **open/ensure** (com API) dispara em background:
`bin/workvm-host-card-sandbox-prewarm` (`cov-<code>-0` **e**
`mut-<code>-0`, sem sync; sandbox sem caps de cpus/mem) e
`bin/workvm-host-card-pest-db-prewarm` (DBs `testing_*_test_1..N` do Pest).
Opt-out: `WORKVM_HOST_CARD_PREWARM=0` / `WORKVM_HOST_CARD_PEST_DB_PREWARM=0`.
Detalhe: ORCHESTRATION.

Primeiro `create` / `host-card ensure` faz build de `olie/api-main-sandbox:latest`
(PCOV + `git`). Rebuild automático se `Dockerfile.app` mudou (label
`workvm.dockerfile.sha`) ou a imagem não tem o binário. Se
`olie/api-main:latest` ainda não existir, builda a base via
`docker compose build web` em `~/git/olie` (não exige host-card já no ar). Precisa
de acesso real a `/var/run/docker.sock` (grupo `docker` + re-login).

`SB_API_GIT` monta `~/git/olie/api-main/.git` no **mesmo path absoluto** dentro
do container — worktrees usam `gitdir:` absoluto; sem isso `git`/`pint --dirty`
falham mesmo com o binário na imagem.

## Concorrência (resumo)

| Tipo | Onde | Exemplo |
| --- | --- | --- |
| **Compatible** | host-card ou mesmo sandbox | gap analysis (só leitura) + miolo colleague-review-core |
| **Exclusive** | Sandbox dedicado (ou fila) | mutation × `php artisan test`; 1 arquivo mutate por sandbox |

## O que isola

| Recurso | Como |
| --- | --- |
| Código | worktree sob `~/git/olie/.sandboxes/<id>/` (`api-main`, `olie-fronts`); `vendor` bind-mount do vendor do card (`SB_API_VENDOR` em `mut-<code>-*` / `cov-<code>-*`; fora da host-card, clone base) |
| DB / Redis / Mongo | stack compartilhado `hc-olie-data` (mesmo dos host-cards); por sandbox: `api_sb_<id>` / `testing_sb_<id>`(+`_test_*`) + `REDIS_PREFIX`; `phpunit.xml` do worktree aponta para o testing próprio. Opt-out: `WORKVM_SANDBOX_SHARED_DATA=0` (volta instância slim por sandbox) |
| Rede | bridge `sb-<id>_sb_net` + externa `hc-olie-data` (e2e **sem** `network_mode: host`) |
| Portas host | só após `gui attach` (`compose.gui.yml`) |

## Arquivos

- `ORCHESTRATION.md` — fan-out do colleague review
- `TIMINGS.md` — log append-only de wall-clock (bootstrap vs Pest) dos gates no sandbox
- `compose.slim.yml` — stack slim (mysql + redis + mongo + app + http + e2e)
- `compose.gui.yml` — publish da porta API
- `Dockerfile.app` — `olie/api-main` + PCOV + `git`
- `mysql-init/` — cria `testing` + `api_main`
- `project.sh` — hooks do Manager
- `compose.e2e-host.yml` — `olie-e2e` no ensure do jarvis (`network_mode: host`, DNS do card)
- `host-card-ensure.sh` / `host-card-destroy.sh` — stack slim + front + e2e do **card no host** (`workvm-host-card`; clones em `~/git/olie`, sem worktree detach)
  - Suite: `docker exec -u pwuser hc-olie-<id>-olie-e2e-1 npx playwright test --project=chromium`
  - MCP Playwright: pointer `~/.config/workvm/host-card-e2e-container` → mesmo container
- `card-db-cache.sh` — no ensure, banco `api_*` vazio: calcula hash on-disk (caminhos relativos ao api-main) de `database/{migrations,seeders,factories,schema}`; se existir dump com essa chave, importa (~80s); senão `migrate --seed` (~390s) e grava em `~/.local/share/workvm/cache/olie-card-db/`. Card já seedado (`db_seeded` + tabelas) **não** recalcula dump — só `migrate --force`. Opt-out: `WORKVM_OLIE_CARD_DB_CACHE=0`. Antes de regenerar o dump: corrigir `BusinessAreaFactory` (não usar `unique()` numa lista curta com `uniqid()` fora — ver HISTORICO).
