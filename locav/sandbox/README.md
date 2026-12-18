# Sandboxes — Locav

Ambientes isolados para Pest/mutation sem brigar pelo Sail do clone.
CLI: `~/git/bin/workvm-sandbox`.

## Uso

```bash
~/git/bin/workvm-sandbox create --name mut-a --project locav --profile mutation --from-commit <tip>
~/git/bin/workvm-sandbox sync mut-a --from ~/git/locav/LocavApi --repo LocavApi
~/git/bin/workvm-sandbox job run mut-a -- php artisan test --compact path/to/Test.php
~/git/bin/workvm-sandbox destroy mut-a
```

Own-card: manager **Mutation** / **Coverage** (`--jobs auto`, N≤2) cria o pool
`mut-<code>-i` / `cov-<code>-i` com `--project locav` e sync `--repo LocavApi`.
**Tests** usa `tests-<code>-0` quando o host-card não tem container de app.
`working_dir` do app = `/work/LocavApi`.

CLI default: **sem teto** (`WORKVM_SANDBOX_MAX=0`). A contagem do teto é global; um max positivo com sandboxes de outros cards impede criar `cov-lcv-*` / `mut-lcv-*`. Cap explícito: `WORKVM_SANDBOX_MAX=N`.

## O que isola

| Recurso | Como |
| --- | --- |
| Código | worktree sob `~/git/locav/.sandboxes/<id>/` |
| DB / Redis | stack compartilhado `hc-locav-data` (`locav-hc-pgsql` / `locav-hc-redis`); por sandbox: `db_sb_<id>` / `db_sb_<id>_test` + `REDIS_PREFIX`. Opt-out: `WORKVM_SANDBOX_SHARED_DATA=0` |
| Rede | bridge `sb-<id>_sb_net` + externa `hc-locav-data` |

**Auth:** LocavApi usa **Sanctum**. `project.sh` / `start.hook.sh` **não**
chamam `passport:keys` nem geram `storage/oauth-*.key` (Passport saiu do
composer). Hooks antigos quebravam `before_job` com `chmod` em chaves
ausentes e `There are no commands defined in the "passport" namespace`.

**Pest TMPDIR:** Coverage/Mutation passam `TMPDIR=/tmp/pest-hc`. `project.sh`
cria `/tmp/pest-hc` no container em `ensure_writable_dirs` e `before_job`
(igual Olie/Televisão). Sem isso o ParaTest falha no `touch()` do worker e o
Coverage sai `error` sem Clover.

**Sync e uploads:** o rsync do manager exclui `storage/app/public` e
`storage/app/private` (além de logs/framework). Uploads de Pest nascem como
nobody no container; sem o exclude, `--delete` falha com Permission denied e o
gate Tests sai `error`. `ensure_writable_dirs` ainda limpa leftovers no
container entre jobs.

**Testing DB cache:** em **create** (`after_up`), **após cada `sync`** e
**antes de cada job**, `testing-db-cache.sh` garante dump+import+patch TestCase:
chave **on-disk** (hash de migrations/seeders — não `git rev-parse`) → reusa
`pg_dump`; chave nova → rebuild (flock) → import. Reimporta se
`applied/<db>.key` ≠ chave. Falha aborta create/sync/job. Cache:
`~/.local/share/workvm/cache/locav-testing-db/`. Opt-out:
`WORKVM_LOCAV_TESTING_DB_CACHE=0`. Shared-data ensure usa `flock` (warm pool).
Contrato de fan-out: `ORCHESTRATION.md`.

## Arquivos

- `compose.host-data.yml` — shared pgsql+redis
- `host-card-shared-data.sh` — ensure/provision/drop
- `Dockerfile.app` — `locav/api-sandbox:latest` (PHP 8.3 + pdo_pgsql + PCOV + GD + Composer); build no `create` quando a imagem falta ou o Dockerfile muda
- `compose.slim.yml` + `compose.sandbox-shared-data.yml` — sandbox
- `testing-db-cache.sh` — dump/import Postgres (estilo vendor)
- `project.sh` — hooks do Manager
- `host-card-ensure.sh` / `host-card-destroy.sh` — shared data no ensure do card (app compose namespaced ainda TBD)
