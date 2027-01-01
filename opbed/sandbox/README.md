# Sandboxes — Opbed

Ambientes isolados para Pest/mutation sem gravar no Postgres do host-card
(`opbed_local`). CLI: `~/git/bin/workvm-sandbox`.

Opbed não tem cards. Cada sandbox sobe o próprio PostgreSQL. Redis não entra:
cache, sessão e fila do produto usam `database` / `array`.

## Uso

```bash
~/git/bin/workvm-sandbox create --name mut-a --project opbed --profile mutation --from-commit <tip>
~/git/bin/workvm-sandbox job run mut-a --service backend -- php artisan test --compact path/to/Test.php
~/git/bin/workvm-sandbox destroy mut-a
```

CLI default: **sem teto** (`WORKVM_SANDBOX_MAX=0`). A contagem do teto é global; um max positivo com sandboxes de outros cards impede criar `cov-opbed-*` / `mut-opbed-*`. Cap explícito: `WORKVM_SANDBOX_MAX=N`.

Service default do job: `backend` (meta `default_service`). Prefira
`--service backend` nos prompts.

## O que isola

| Recurso | Como |
| --- | --- |
| Código | worktree sob `~/git/opbed/.sandboxes/<id>/` |
| DB | PostgreSQL do próprio sandbox; `db_sb_<id>` / `db_sb_<id>_test` |
| Rede | bridge `sb-<id>_sb_net` |

**Testing DB cache:** no create, `testing-db-cache.sh` importa `pg_dump` (schema+seed) e patcha o TestCase do worktree. Opt-out: `WORKVM_OPBED_TESTING_DB_CACHE=0`.

**Proibido** para mutation/coverage: `docker exec hc-opbed-…-backend-1` — use o sandbox.

## Arquivos

- `compose.slim.yml` — sandbox com PostgreSQL próprio
- `testing-db-cache.sh` — dump/import Postgres
- `project.sh` — hooks do Manager
- `ORCHESTRATION.md` — exclusive vs compatible + warm pool
- `host-card-ensure.sh` / `host-card-destroy.sh` — host-card
