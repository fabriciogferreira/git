# Orquestração de Sandboxes — Locav (colleague review)

Problema: o stack de revisão de colegas era **sequencial e manual** — paste
`colleague-review` → gap → mutation → coverage. Cada passo esperava o anterior.

Objetivo: manter os **gates** (veredito + gap + mutation + coverage + Tests),
mas disparar a partir de **um** paste (`colleague-review.md` = coordinator)
e rodar o que for **exclusive** em sandboxes paralelos **dentro** da host
do Card (`locav-{code}`), sem clonar outra VM.

CLI / estado: `~/git/bin/workvm-sandbox`, `~/git/locav/sandbox/README.md`.

**Data compartilhada:** sandboxes e host-cards reusam `hc-locav-data`
(`locav-hc-pgsql` / `locav-hc-redis`) com DB/prefixo por id
(`db_sb_<id>` / `db_<dns_slug>`). Exclusive continua (DBs distintos).
Opt-out sandbox: `WORKVM_SANDBOX_SHARED_DATA=0`.

**Testing DB cache:** em **create** (`after_up`), **após cada `sync`** e
**antes de cada job**, `testing-db-cache.sh` garante dump+import+patch
TestCase: chave **on-disk** (hash de migrations/seeders) → reusa `pg_dump`;
chave nova → rebuild (flock) → import. Reimporta se `applied/<db>.key` ≠ chave.
Falha aborta create/sync/job. Cache:
`~/.local/share/workvm/cache/locav-testing-db/`. Opt-out:
`WORKVM_LOCAV_TESTING_DB_CACHE=0`.

**Shared-data ensure:** `host-card-shared-data.sh` usa `flock` no compose up
(warm pool / N cards em paralelo).

Prompts: `colleague-review.md` (coordinator) → `colleague-review-core.md` +
manager Gap/Coverage/Mutation/Tests/Typecheck. Scoreboard + **Colleague review
outcome**; `finalize.md` aplica o move.

---

## Dois tipos de prompt / job

### Compatible (podem coexistir)

Não brigam por worktree / DB / Redis / cobertura. Rodam na **própria host-card**
ou no **mesmo** sandbox.

Exemplos:

- Miolo `colleague-review-core.md` (card, PRs, mídia, veredito)
- `test-gap-analysis.md` (leitura de requisitos × testes)
- Análise de front + análise de back (só leitura)

### Exclusive (não podem compartilhar o mesmo ambiente mutável)

Se dois jobs escrevem no mesmo código, DB, Redis ou cobertura, usam
**Sandboxes distintos** (ou fila no mesmo).

Exemplos:

- `mutation-testing` × `php artisan test` no mesmo sandbox
- Dois mutations no **mesmo** arquivo / mesma árvore suja
- Migrate/seed destrutivo × qualquer leitor do mesmo banco

Regra prática: **escreve** no mesmo recurso mutável → exclusive; **read-only**
→ compatible.

---

## Manager gates (fora do Cursor)

Coverage / Mutation / Tests / Typecheck / Finalize rodam no menu
(`~/git/manager.sh`). O agente **não** mede no paste de review — só lê
`latest.json` e corrige gaps.
