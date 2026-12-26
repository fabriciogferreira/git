# Orquestração de Sandboxes — Televisão (colleague review)

Problema: o stack de revisão de colegas era **sequencial e manual** — paste
`colleague-review` → paste `test-gap-analysis` → paste `mutation-testing` →
vários `next mutation`. Cada passo esperava o anterior.

Objetivo: manter os **gates** (veredito + gap + mutation + coverage + testes),
mas disparar tudo a partir de **um** paste (`colleague-review.md` = dispatcher)
e rodar o que for **exclusive** em sandboxes paralelos **dentro** da host
do Card (`televisao-{code}`), sem clonar outra VM.

CLI / estado: `~/git/bin/workvm-sandbox`, `~/git/televisao/sandbox/README.md`.

**Data compartilhada:** sandboxes e host-cards reusam `hc-televisao-data`
(`televisao-hc-pgsql` / `televisao-hc-redis`) com DB/prefixo por id
(`db_sb_<id>` / `db_<dns_slug>`). Exclusive continua (DBs distintos).
Opt-out sandbox: `WORKVM_SANDBOX_SHARED_DATA=0`.

**Testing DB cache:** em **create** (`after_up`), **após cada `sync`** e
**antes de cada job**, `testing-db-cache.sh` garante dump+import+patch
TestCase/phpunit: chave igual → reusa `pg_dump`; chave nova → rebuild (flock)
→ import. Reimporta se `applied/<db>.key` ≠ chave (hash on-disk de
migrations/seeders). Falha aborta create/sync/job. Cache:
`~/.local/share/workvm/cache/televisao-testing-db/`. Opt-out:
`WORKVM_TELEVISAO_TESTING_DB_CACHE=0`.

Prompts: `colleague-review.md` (disparador) → paralelo
`colleague-review-core.md` + `test-gap-analysis.md` + `mutation-testing.md` +
`coverage-testing.md` (quando há backend). Scoreboard + **Colleague review
outcome** no fim do dispatcher.

---

## Dois tipos de prompt / job

### Compatible (podem coexistir)

Não brigam por worktree / DB / Redis / cobertura. Rodam na **própria host-card**
ou no **mesmo** sandbox.

Exemplos:

- Miolo `colleague-review-core.md` (card, PRs, mídia, contraste, veredito)
- `test-gap-analysis.md` (leitura de requisitos × testes; escreve no card)
- Análise de front + análise de back (só leitura de código)
- Escrita de specs/unit nas suítes privadas (`televisao-*-e2e`) sem destruir o DB do app

### Exclusive (não podem compartilhar o mesmo ambiente mutável)

Se dois jobs escrevem no mesmo código, DB, Redis ou cobertura, usam
**Sandboxes distintos** (ou fila no mesmo).

Exemplos:

- `mutation-testing` × `php artisan test` no mesmo sandbox
- Dois mutations no **mesmo** arquivo / mesma árvore suja
- E2E que muda dados × suite que assume DB limpo **no mesmo** DB
- Migrate/seed destrutivo × qualquer leitor do mesmo banco

Regra prática: **escreve** no mesmo recurso mutável → exclusive; **read-only**
(ou artefato próprio, ex. `cards/{CODE}/{MEDIA}.md`) → compatible.

---

## Hoje (dispatcher) vs alvo (sandboxes)

### Hoje — um paste, gates em paralelo

```text
paste colleague-review.md          # dispatcher
  bootstrap (card, branches, backend?)
  ├── Task: colleague-review-core.md
  ├── Task: test-gap-analysis.md   # se backend
  ├── Task: mutation-testing.md    # se backend; drena todos os *Test.php
  └── Task: coverage-testing.md    # se backend; drena todos os app/**/*.php
  wait → scoreboard → Colleague review outcome
```

Mutation/coverage em modo dispatcher processam **todos** os arquivos
restantes do change-set nesta corrida. Own-card develop handoff: default
também é **`correct mutations`** / **`correct coverages`** (dreno paralelo);
`next mutation` / `next coverage` = opt-in um arquivo. Mutation × coverage
no **mesmo** sandbox **não**.

### Alvo — fan-out de sandboxes no mesmo host-card

```text
televisao-{code}                         # host do Card
│
├── (na VM — compatible; disparados pelo colleague-review.md)
│   ├── colleague-review-core
│   └── test-gap-analysis
│
├── mutation-testing (exclusive; 1 arquivo → 1 sandbox)
│   ├── sb-mut-<file1>
│   ├── sb-mut-<file2>
│   └── sb-mut-<fileN>                   # fila se N > WORKVM_SANDBOX_MAX
│
└── verificação em paralelo (cada um exclusive no próprio sandbox)
    ├── sb-backend-tests                 # php artisan test (-p se suportado)
    ├── sb-front-e2e                     # Playwright meta-repo
    └── sb-front-unit                    # unit do front, se o card tocar front
```

Gates do funil (**Colleague review outcome** em `workflow-policy.md`)
continuam válidos: não marcar 'Revisado' / merge enquanto gap+mutation+
coverage aplicáveis não terminarem. O que muda é **como** mutation/
coverage/testes correm (paralelo em sandboxes), não a regra de outcome.

---

## Mutation / Coverage: warm pool (manager)

O manager (`workvm-host-card-mutation` / `workvm-host-card-coverage`, default
`--jobs auto`) espelha o padrão Olie no projeto `televisao`:

- Mutation: um sandbox `mut-<code>-0`, fila de `*Test.php`, `KEEP_POOL=1`,
  `N = min(restantes, WORKVM_MUTATION_JOBS|1)`, Pest `--mutate --parallel` =
  min(nproc-1, 22); sandbox `mut-*` com mem **15g**. Packed inject grava `mutates()` em
  **cada** via Pest da suíte (`lib/mutation/mutates_inject.py`). Pack com
  inject=0 / FQCN órfã / exit ≠ 0 aborta (`blocked`); sem fallback `--class`.
- Coverage: um sandbox `cov-<code>-0` (profile `mutation`/PCOV), Via packs=1,
  `N = min(lotes, WORKVM_COVERAGE_JOBS|1)`, Pest `--parallel` = nproc-1, sem teto.
- Sync: `--project televisao --repo televisao-api` a partir do clone/card API.
- Escape: `--jobs 1` = serial no compose do host-card (quando existir).

Colleague review ainda pode citar sandboxes no chat; a medição own-card é do
manager (agente só lê `latest.json`).

**Flake / deadlock:** 1 retry do mesmo comando no mesmo slot antes de Blocked (`mutation-testing.md`).

**Watchdog de shard:** mutate **> 45 min** sem exit (ou stdout parado > 10 min) → Blocked (timeout), libera o slot. Opcional: `timeout 2700` em volta do `job run`.

Mutation × `artisan test` no **mesmo** sandbox **não**.

---

## Verificação paralela (além da mutation)

Enquanto gap roda na VM (ou após o veredito), sandboxes separados podem:

| Sandbox | Job | Quando |
| --- | --- | --- |
| `sb-backend-tests` | suite API (`artisan test` / Pest) | change-set tocou `televisao-api` |
| `sb-front-e2e` | Playwright em `televisao-*-e2e` | tocou o front correspondente |
| `sb-front-unit` | Vitest privado (`unit/`) + bun test da empresa | houver suite e o card tocou front |

Esses três são exclusive **entre si só se compartilharem DB/stack**; com
sandbox próprio (rede/DB próprios) rodam em paralelo uns com os outros e
com shards de mutation (desde que o teto de sandboxes comporte — senão fila).

---

## Onde vive o quê

| Camada | Papel |
| --- | --- |
| Host-card | Uma domain `televisao-{code}` por Card |
| host-card | Compatible + orquestração (`colleague-review.md`) + desktop/agente |
| Sandbox (Docker na guest) | Exclusive: mutation shard, pest, e2e, … |

Sandboxes **não** são VMs novas.

---

## Medição de economia

Antes: tempo de wall-clock do stack sequencial (colleague + gap + N× mutation paste).

Depois: um paste dispatcher + fan-out; comparar wall-clock e pico de RAM guest
(`free`, `docker stats`, RSS do QEMU no host).

Piloto CLI já exercitado em `televisao-tv-190` (ver `HISTORICO.md`).
O paste `colleague-review.md` já é o disparador; ligar shards
`workvm-sandbox` automaticamente a partir dele é o próximo passo de infra.
