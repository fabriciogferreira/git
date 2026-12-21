# Prompt — rebenchmark Mutation DOP-1291 no i9-13700K

Copie o bloco abaixo inteiro para um agente novo (Cursor CLI), depois da troca de CPU.

---

Você está no Cursor CLI, sem o Cursor IDE aberto. Card DOP-1291 (olie). Não implemente testes, não corrija survivors, não faça commit, não mexa em produto. Só meça e reporte.

## Cenário novo

O bench de referência abaixo rodou neste mesmo host depois de um upgrade pendente: CPU atual era **13th Gen Intel Core i7-13700K** (`nproc=24`, 16 núcleos / 24 threads). O host agora deve estar com **Intel Core i9-13700K**.

Antes de qualquer mutation:

1. `lscpu` — confirme `Nome do modelo` contendo `i9-13700K`. Se ainda for i7-13700K, pare e reporte.
2. `nproc` — no i9-13700K o valor esperado é **32** (24 núcleos / 32 threads). Anote o valor real. Não reutilize `24` nem `WORKVM_MUTATION_PROCESSES=23` do bench i7.
3. Sem teto de processos: exporte `WORKVM_MUTATION_PROCESSES=$((nproc-1))`. No i9-13700K isso deve ser **31** se `nproc=32`. Confirme no log da mutation a linha `processes=<nproc-1>`. Se aparecer `processes=18` ou `processes=23`, aborte: o teto ou o valor antigo ainda está ativo.
4. RAM: anote o total de `free -h`. O bench i7 tinha **31Gi**. Se a RAM mudou, reporte; o protocolo de amostragem continua o mesmo.

Objetivo: rebenchmark da Mutation do manager como primeira corrida (`--ignore-ledger`), sem teto de processos, com tabela de tempo por etapa e pico de RAM, comparando com o baseline i7-13700K abaixo.

## Paths (obrigatório)

- Meta do card: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1291/worktree/git`
- NÃO use `~/git/manager.sh` nem `~/git/bin/workvm-host-card-mutation` (checkout vivo ainda não tem `--ignore-ledger`).
- Bin: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1291/worktree/git/bin/workvm-host-card-mutation`
- Artefato: `~/.local/share/project-card-manager/mutation/olie/dop-1291/latest.json`
- Ledger: `~/.local/share/project-card-manager/ledgers/olie/mutation-ledger.md`
- Timing append-only: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1291/worktree/git/olie/sandbox/TIMINGS.md`
- Este prompt: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1291/worktree/git/olie/sandbox/PROMPT-mutation-rebench-dop-1291-i9.md`

## Baseline i7-13700K (2026-12-19, primeira corrida uncapped)

Host: `fabricio-msi-ms7d25`, CPU i7-13700K, `nproc=24`, RAM 31Gi.
Cursor IDE ausente (`pgrep -a cursor` / `Cursor` vazios; só o agent CLI).
Idle: `free -h` usada 9,2Gi / disponível 21Gi (`used` 9928781824 B). Swap idle 2,1Gi.
Pool: `mut-dop-1291-0` já `ready`; testing-db-cache hit, skip import.

Comando usado:

```bash
cd /home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1291/worktree/git
START=$(date '+%Y-%m-%dT%H:%M:%S.%3N%z')
WORKVM_MUTATION_PROCESSES=23 \
  ./bin/workvm-host-card-mutation --project olie --code DOP-1291 --ignore-ledger \
  > /tmp/dop-1291-mutation-uncapped.log 2>&1
```

- START `2026-12-19T17:30:26.779-0300` → END `2026-12-19T17:37:51.929-0300` (**445,15 s**), exit 1 (`needs_work`)
- run dir `20261219-173026`, `measured_at` 2026-12-19T17:37:48-03:00, tip `74db51df79fa`
- plan: 19 `*Test.php`, `remaining=19`, `skipped_sha=0`, 37 app files
- pack: 11 vias, 35 apps; inject `mutates()` em 5 vias (CoverageTest recebeu 30 FQCNs)
- Pest suite: **248 passed / Duration 7.79s / 23 processes**
- mutate: **2624** mutantes / 35 files; **1293 untested, 4 timeout, 1327 tested**; Score class-wide **50.72%**; **Duration 332.94s / 23 processes**
- score: `needs_work` (13 pass / 6 fail / 0 skip_sha / 0 blocked)

| Fase | Tempo | % wall | Fonte |
| --- | ---: | ---: | --- |
| Plan + change-set | ~1,3 s | <1% | START 17:30:26.779 → `plan.json` 17:30:28.111 |
| Sync api-main + testing-db-cache skip | ~0,9 s | <1% | `plan.json` 17:30:28 → 1º job baseline `started_at` 17:30:29 |
**| 19 baselines seriais (`php artisan test --compact`) | ~74 s | ~17% | 17:30:29 → último baseline 17:31:43; jobs 63 s |**
| 2º sync + pack inject `mutates()` | ~1 s | <1% | último baseline 17:31:43 → job packed `started_at` 17:31:44 |
| Job packed `pest --mutate --covered-only --parallel` | **364 s** | **~82%** | `meta.json` `duration_seconds=364` (17:31:44→17:37:48) |
| Pest mutate `Duration` | 332,94 s | — | `packed.log`; `Parallel: 23 processes` |
| Score + `latest.json` | ~4 s | <1% | `measured_at` 17:37:48 → END 17:37:51.929 |

RAM i7 durante mutate: pico `free -h` usada **13Gi** / disponível 17Gi (17:32:40). `sb-mut-dop-1291-0-app-1` pico docker **2.643GiB** (17:33:01); um `docker stats` avulso no mesmo intervalo mostrou **2.691GiB**. RSS php sandbox **3630564 kB** (n=24). mysqld host-card pico **2390712 kB**. Swap 2,1Gi → pico **3,8Gi** (17:35:31). Sem OOM/oomd. Depois: usada 10Gi, pool KEEP=1 vivo (`sb-mut` ~9.6MiB).

Histórico anterior no mesmo card (ledger ligado, teto 18, pool quente, i7): wall ~552 s, packed job 499 s, Pest Duration 418.17s / 18 processes, remaining=10, skip_sha=9. Esse número é contexto; o baseline desta comparação de CPU é a corrida i7 uncapped acima (skip_sha=0, processes=23).

TIMINGS já tem a entrada `2026-12-19 — Mutation DOP-1291 (primeira corrida, ignore-ledger, processes=23)`.

## Antes de rodar (i9)

1. Confirme que o Cursor IDE não está no processo (`pgrep -a cursor` / `Cursor`). Anote RAM idle: `free -h` e os 10 maiores RSS.
2. Confirme CPU i9-13700K, `nproc`, e `WORKVM_MUTATION_PROCESSES=$((nproc-1))`. Confirme no log `processes=<esse valor>`. Se aparecer `processes=18` ou `processes=23`, abortar.
3. Ignore ledger: `--ignore-ledger`. O plan deve sair com `skipped_sha=0` e `remaining` = todos os `*Test.php` do change-set. No baseline i7: 19 tests, remaining=19, skipped_sha=0. Se `skipped_sha > 0`, a flag não pegou.
4. Não use `--all`. Não use `WORKVM_MUTATION_PACK=0`. Não mude `WORKVM_MUTATION_JOBS` (default 1 sandbox `mut-dop-1291-0`).

## Comando (rode em background, log em arquivo, e fique observando)

```bash
cd /home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1291/worktree/git
START=$(date '+%Y-%m-%dT%H:%M:%S.%3N%z')
WORKVM_MUTATION_PROCESSES=$(( $(nproc) - 1 )) \
  ./bin/workvm-host-card-mutation --project olie --code DOP-1291 --ignore-ledger \
  > /tmp/dop-1291-mutation-i9-uncapped.log 2>&1
```

Enquanto roda, a cada ~15–30 s amostre:

- `free -h` (used / available)
- RSS total e pico de: php, pest, mysql dos sandboxes `sb-mut-*`, container `mut-dop-1291-0`
- `docker stats --no-stream` nos containers do pool mutation

Guarde o pico de Mem used do host e o pico RSS/docker de cada grupo. Não invente MiB. No locale pt_BR, `free` imprime `Mem.:` (não `Mem:`).

Etapas a cronometrar (fonte: timestamps do log + mtimes do run dir `YYYYMMDD-HHMMSS` + `meta.json` `duration_seconds` do job packed + `Duration` do `packed.log`):

1. Plan + change-set (START → `plan.json`)
2. Sync api-main + testing-db
3. Baselines `php artisan test` por `*Test.php` remaining
4. 2º sync + pack inject `mutates()`
5. Job packed `pest --mutate --covered-only --parallel`
6. Duration do Pest (`packed.log`) — não confundir com wall do job
7. Score + `latest.json`
8. Wall total START → END

Exit 1 do bin = `needs_work`, não crash. Leia `latest.json` (status, summary, skipped_sha, remaining/files). Confirme processes no `packed.log`.

## Entrega (pt-BR), nesta ordem

A) Tabela markdown:

| Fase | Tempo | % wall | Fonte |
| --- | ---: | ---: | --- |

B) Wall total, tip, measured_at, plan (tests/remaining/skipped_sha), processes usados, score (pass/fail/skip_sha/blocked). Inclua CPU (`lscpu`), `nproc` e RAM total.

C) Memória:

- idle antes
- pico durante mutate
- depois (pool KEEP=1 pode ficar vivo)
- quem mais usou RAM

D) Comparar com o baseline i7-13700K uncapped: wall 445,15 s, packed job 364 s, Pest Duration 332.94s / 23 processes, remaining=19, skip_sha=0, pico RAM usada 13Gi, docker sandbox pico 2.643GiB. Esta corrida no i9 deve ter skip_sha=0 e processes=`nproc-1` (esperado 31). Diga o delta de wall, packed job, Pest Duration e pico de RAM.

E) Append no topo de `TIMINGS.md` (depois do cabeçalho), mesmo formato das entradas 2026-12-19 Mutation DOP-1291. Só segundos com fonte. Identifique o host como i9-13700K e os processes usados.

Se OOM / oomd / sandbox cair: pare, reporte pico de RAM e etapa, não relance com teto 18 a menos que o usuário peça.

Quando terminar, pare. Não abra remediação de mutation.
