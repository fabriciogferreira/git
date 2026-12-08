# Timings — Olie sandbox / manager gates

Problema: o wall-clock do Coverage/Mutation/Pest some no chat; benches
dispersos no `HISTORICO.md` não mostram a fração bootstrap vs Pest. Este
arquivo é o log append-only de medições com breakdown, para não redescobrir
o gargalo a cada card.

Como medir: mtimes do artefato XDG (`plan.json` → `pest/batch-*.log` →
`latest.json`) + `Duration:` nos `batch-N.log` + narrativa do terminal do
manager. Não inventar segundos sem fonte.

Formato de cada entrada: card, gate, data, tip, wall, tabela de fases,
notas. Entradas novas **no topo** (depois deste cabeçalho).

---

## 2026-12-08 — e2e w8: http NÃO satura (skip multi-container)

- **card:** DOP-1139; subset Playwright w8 (dop-1158 + os-561 + dop-1262 + step-forms) + burst `get-auth-user`×24
- **idle ×48 auth:** p50 **0,21 s** / p95 **0,39 s**
- **under e2e:** FPM pool max **17/32**; CPU pico **~288%** (teto 800%); auth p50 **0,12 s** / p95 **0,25 s** / max **0,32 s**
- **subset:** **21/21** em **~1,3 min**
- **conclusão:** headroom FPM/CPU sobra; **não** vale N×`http` atrás do Caddy. Wall do full suite (~5,8m) é flake/retry, não fila PHP.

## 2026-12-07 — http combo barato (cpus 8 + debug off + optimize)

- **mudança:** `compose.host-card-shared-data.yml` — `cpus: 8.0`, `APP_DEBUG=false`,
  `AUTORUN_ENABLED=true` + migrate off → `php artisan optimize` no boot
- **verify:** Debug OFF; Config/Routes/Events/Views CACHED; NanoCpus=8e9
- **bench idle** `get-auth-user` ×48: avg **~0,30 s** / max **~0,52 s**
  (próximo passo: re-medir sob e2e w12/w16)

## 2026-12-07 — e2e full suite pós-OPcache (DOP-1139)

- **gate:** manager **Tests** → Playwright full no `hc-olie-dop-1139-olie-e2e-1`
- **resultado:** **219/219** em **~3 min 40 s** (`E2E_WORKERS=8`, http nginx+FPM+OPcache)
- **antes (mesma sessão):** ~50/218 em ~5 min com timeout-fails; depois FPM sem
  OPcache ainda ~1,3 s avg em burst de API; agora wall útil ≈ suite verde

## 2026-12-07 — e2e http OPcache + FPM pool (DOP-1139)

- **gate:** bench manual `get-auth-user` ×48 paralelo + smoke subset w8
- **antes (OPcache off, max_children=20, http 4cpu/2g):** 48× auth-user
  min **0,30 s** / avg **1,30 s** / max **2,31 s**
- **depois (OPcache on + validate_timestamps, max_children=32 start=8,
  http 6cpu/3g):** min **0,07 s** / avg **0,33 s** / max **0,60 s** (~**4×**)
- **mudança (meta only):** `compose.slim.yml` + `compose.host-card-shared-data.yml`
  `PHP_OPCACHE_ENABLE=1`; host-card pool/cpus/mem maiores

## 2026-12-07 — e2e wall baseline + otimizações (DOP-1139)

- **gate:** Playwright full suite no `hc-olie-dop-1139-olie-e2e-1` (corrida manual / mid-run)
- **obs:** ~**50/218 em ~5 min** com muitos fails de **15–30 s** (`waitForResponse`, modal mask);
  `E2E_AUTH_TOKEN` **set**; `E2E_WORKERS=8`; isolated specs falhando `EAI_AGAIN olie-mailhog`
- **classificação (amostra mid-run):** timeout-fail >> UI wait > auth (token path) > isolated provision
- **mudanças aplicadas (meta):** `E2E_WORKERS` default **6**; MailHog `olie-hc-mailhog` +
  `E2E_MAIL_INTERNAL=http://127.0.0.1:8025`; `QUEUE_CONNECTION=sync` + `BROADCAST_CONNECTION=log`;
  Caddy `*.{slug}.olie.localhost`; storageState (`test-results/.auth/user.json`); fixture
  isolated worker-scoped; serial auth.smoke / dop-1145 / dop-1154-action / dop-1239;
  `E2E_SUITE` default **full** no Tests (`smoke` sob demanda);
  depois: `http` → **nginx+php-fpm** (meta); 6 browsers search ~10 s (antes ~25 s no `php -S`);
  smoke w6 **~1.1 min** (dop-1233 open ok; fails residuais = date picker / logout)
- **re-medida (pós-change, mesmo card):**
  - smoke pack-ish (auth + dop-1242 + content-widget + company-settings): **~77 s**,
    storageState `user.json` ok; fails residuais = UI/copy (não identify 429)
  - `dop-1158-company-settings` só (isolated fixture): **~33 s**, `isolated-w*.json` gravados,
    provision 1×/worker (2 pass / 1 fail de copy do card)

## 2026-12-07 — e2e host-card parallelismo (DOP-1139)

- **gate:** Playwright no `hc-olie-dop-1139-olie-e2e-1` (benchmark manual, não o manager)
- **host:** jarvis 24 vCPU / 31 GiB (mut+cov do mesmo card ainda up)
- **setup:** após matar Tests mid-run; compose e2e 6 vCPU / 6 GiB no bench

Subset fixo (~28 testes: auth.smoke + dop-1242 + dop-1251 + dop-1233 + os-548):

| Config | Wall | Nota |
| --- | ---: | --- |
| w4 + `trace=on` | ~**126 s** | baseline “dor” |
| w8 + `on-first-retry` | ~**65 s** | ~2×; mais flake |
| w12 + `on-first-retry` | ~**55 s** | retorno decrescente |
| w8 + `trace=off` | ~**71 s** | ruído/flake |

auth.smoke só management (5 testes):

| Config | Wall |
| --- | ---: |
| w2 + `trace=on` | ~**32 s** |
| w4 + `trace=on` | ~**13 s** |
| w4 + `on-first-retry` | ~**11 s** |
| w8 + `on-first-retry` | ~**24 s** (4 failed — login contend) |
| w8 + `trace=off` | ~**11 s** |

**Default escolhido:** `E2E_WORKERS=6`, 4 vCPU / 4 GiB, `trace: on-first-retry`, reporter `line`.

---

## 2026-12-06 — Mutation DOP-1302 (Via hygiene ok; 1× FunnelController ainda ~3 min)

- **gate:** manager Mutation (`workvm-host-card-mutation`, jobs=2, pool frio recreate)
- **host:** jarvis host-card `olie-dop-1302`
- **tip:** `fba4a29e` (dirty sync; card Via só `ProjectFunnelTemplateProjectsTest` + MCP tools)
- **artefato:** `~/.local/share/project-card-manager/mutation/olie/dop-1302/20261206-163840`
  (`plan.json` 16:38:40 → `latest.json` 16:45:16)
- **wall:** ~**396 s** (~6,6 min)
- **score:** `needs_work` (2 fail / 7 in-scope survivors) — fora do escopo deste log

| Fase | Tempo (aprox.) | Fonte |
| --- | ---: | --- |
| Bootstrap pool `mut-dop-1302-{0,1}` (recreate + DB + sync) | ~**3,2 min** (16:38:40→16:41:53) | mtime plan → baseline done |
| Baselines (2 testes em paralelo) | incluso no acima | `baseline/*.log` |
| MCP slot: ManagementServer + Get/Replace tools + ToolProvider | ~**24 s** | `_by_class` logs 16:41:53→16:42:16 |
| **`FunnelController` mutate ×1** (**664** mutantes; 143 tested / 521 untested) | **163,47 s** (~2,7 min) | `App_Http_Controllers_FunnelController.log` |
| FunnelTemplateProjectResource | **0,61 s** | `_by_class` log |
| Score / JSON | ~5 s | Funnel log end → `latest.json` |

### O que as melhorias **evitaram** (vs DOP-1301 ~22 min)

- Via hygiene: **não** sujamos Create/Save/Patch/Reorder → **1** job `FunnelController`, não ×6.
- Dedupe `_by_class` + flock: mesma FQCN não remutada por Via paralelo.
- Wall ~**3× menor** que DOP-1301 (~1326 s → ~396 s).

### Por que **ainda** demorou

1. **Pool frio** (~metade do wall): slots `missing — recreate` + import DB.
2. **Ratchet de Coverage → smoke gordo no card test:** para subir `FunnelController` raw 59%→75% (≥65,6%), o Via do card passou a cobrir Create/Patch/restrições/etc. Pest `--covered-only` muta **todas** as linhas cobertas da classe (~664), não só os hunks in-scope do card (R7). ~0,25 s/mutante × 664 ≈ 163 s — isso sozinho é ~41% do wall.
3. Hunks reais do card em `FunnelController` são poucos (L44, L217–221); o score in-scope filtra depois — o tempo de mutate **não**.

### Conclusão

Hygiene + dedupe funcionaram (1× fat class). O custo residual é **Coverage ratchet em monolito** × **`--covered-only` sem filtro de linha**: quanto mais o card test “compra” coverage barato no `FunnelController`, mais a Mutation paga mutantes out-of-scope. Mitigação futura real = filtro por linha no Pest (upstream) ou não empurrar raw % de classes gordas via smoke no Via do card.

---

## 2026-12-06 — Tests DOP-1302 (prewarm ok, Tests ainda clonou 21 workers)

- **gate:** manager Tests; prewarm ensure `16:13`→`16:17` done; Tests `17:03`
- **sintoma:** `gunzip cache → 21 workers` sem `checksum drift` / `reset+import` na base (~190 s antes do Pest)
- **causa:** reuse lia só `storage/app/migration-checksum_*.txt` (efêmero); stamps do prewarm sumiram
- **fix:** stamps em `<card_dir>/pest-db-stamps/` + dual-write FastRefresh (`host-card-pest-db.sh`); ver HISTORICO

---

## 2026-12-05 — Tests DOP-1301 (demora antes do Pest: pest-db dump → 22 workers)

- **gate:** manager Tests (`workvm-host-card-pest`, `--parallel --processes=22`)
- **host:** jarvis host-card `olie-dop-1301`
- **tip:** `fba4a29e` (dirty)
- **artefato:** `~/.local/share/project-card-manager/tests/olie/dop-1301/20261205-170232`
  (`measured_at` 2026-12-05T17:09:37-03:00; `api-main` `duration_s` **424.4**)
- **score:** `needs_work` (1 fail flaky/fora do card em `FrameConfigurationObserverTest`) — fora do escopo deste log

| Fase | Tempo (aprox.) | % wall | Fonte |
| --- | ---: | ---: | --- |
| Drop orphans `testing_dop_1301_test_{23..32}` | ~segundos | ~0 | `api-main.log` L4–13 |
| **`pest-db: dump testing_dop_1301 → 22 workers`** (mysqldump + mysql import ×22) | **~293 s** (~4 min 53 s) | **~69%** | wall 424.4 − Pest Duration 131.51; terminal `ainda rodando` 0m32s→4m42s só com warning de senha mysql |
| Pest paralelo (13738 passed + 1 fail) | **131.51 s** | ~31% | `Duration:` no log |
| Score / JSON | ~1 s | ~0 | mtime log → `latest.json` |

### Por que demorou a “começar” (antes dos dots)

Não estava travado: o manager só ecoava `mysql: [Warning] Using a password…` enquanto `host-card-pest-db.sh` clonava a base saudável para **cada** worker (`testing_dop_1301_test_1..22`). Um `mysqldump` da `testing_dop_1301` + **22 imports** no MySQL compartilhado do card; mensagem final `warmed … (no recreate)` = base ok, mas workers precisavam (re)clone. Cap de processos no jarvis é 22 (evitar SIGSEGV ≥23) — dump escala com N.

### O que *não* foi o gargalo

- Suite em si (~2 min) vs ~5 min de DB clone.
- `migrate:fresh` × N (evitado pelo warm/`no recreate`).
- Fronts / e2e (skipped).

### Conclusão

~7/10 do wall do Tests neste run = **clone MySQL dos 22 workers**, não o Pest. Re-run com workers já alinhados ao stamp deve pular o dump e cair perto dos ~132 s do Pest.

---

## 2026-12-05 — Mutation DOP-1301 (pool frio → mutate FunnelController ×6)

- **gate:** manager Mutation (`workvm-host-card-mutation`, jobs auto / 4 slots)
- **host:** jarvis host-card `olie-dop-1301`
- **tip:** `fba4a29e` (dirty sync; Coverage havia sujado Create/Save/Patch/Reorder/StepChange com `use FunnelController`)
- **artefato:** `~/.local/share/project-card-manager/mutation/olie/dop-1301/20261205-162603`
- **wall:** ~**1326 s** (~22 min; `plan.json` 16:26:03 → `latest.json` 16:48:09)
- **score:** `needs_work` (2 pass / 7 fail) — fora do escopo deste log

| Fase | Tempo (aprox.) | Fonte |
| --- | ---: | --- |
| Bootstrap pool `mut-dop-1301-{0..3}` (create/DB/sync) | ~poucos min | terminal recreate |
| Baselines (ondas) | ~poucos min | `baseline/*.log` ~16:30 / 16:36 |
| **`FunnelController` mutate ×6** (~390–460 mutantes/run) | **~15–18 min** | logs ~2 MB; `ainda rodando` 150–360 s |
| MCP tools / services / resource | ~1–2 min | logs pequenos |

### Conclusão

Warm pool / 1 `--class` / `--covered-only` **não** eram o gargalo. Coverage Via artificial → N dirty tests × mesma classe gorda; Pest ainda avalia todos os covered da class (R7). Mitigação: Via hygiene no Coverage + **dedupe mutate por FQCN** (`mutate/_by_class` + flock) em `workvm-host-card-mutation`.

---

## 2026-12-04 — Coverage DOP-1300 (pool frio, 2 jobs)

- **gate:** manager Coverage (`workvm-host-card-coverage`)
- **host:** jarvis host-card `olie-dop-1300`
- **tip:** `fba4a29e` (detached; working tree dirty sync’d)
- **artefato:** `~/.local/share/project-card-manager/coverage/olie/dop-1300/`
  (`20261204-211311`, `measured_at` 2026-12-04T21:14:43-03:00)
- **plan:** 14 app files, `batches=2`, warm pool Via-batch
- **jobs:**
  - batch-0 `cov-dop-1300-0`: MCP + CRUD Via → Pest **16 passed / 2.44 s**
  - batch-1 `cov-dop-1300-1`: MCP Via only → Pest **8 passed / 1.24 s**
- **wall:** ~**92 s** (`plan.json` 21:13:12 → `latest.json` 21:14:44)

| Fase | Tempo (aprox.) | % wall | Fonte |
| --- | ---: | ---: | --- |
| Bootstrap 2 sandboxes (worktree, compose, MySQL provision, testing-db-cache import ×4 schemas, syncs) | ~84 s | ~91% | gap plan→job start ~21:14:36 |
| `pest --coverage` (paralelo; Duration max) | ~2.5 s | ~3% | `batch-0.log` / `batch-1.log` |
| Score + gravar JSON/MD | ~1 s | ~1% | mtime logs → `latest.json` |

### O que engordou o bootstrap

1. Pool **frio** `cov-dop-1300-{0,1}` (create + compose `profile=mutation`).
2. Primeiro **import** do `testing-db-cache` nos 4 DBs novos (hit no `.sql.gz`,
   ainda paga mysql import; re-ensure depois já skip).
3. **Sync** host-card → sandbox repetido várias vezes por slot.
4. Via MCP **rodada 2×** (batch-0 e batch-1) — wall paralelo, custo CPU/DB extra.
5. Tentativa de worktree `olie-fronts` no tip do api-main →
   `fatal: invalid reference` + `ln node_modules` falhou (ruído, não usado pelo Pest).

### O que *não* foi o gargalo

- Pest filtrado quente (~1–2 s).
- MySQL shared `hc-olie-data` já Running.
- Compose start do app (~0.7 s/container).
- Dump da tabela PCOV (~180 KB de log, Total 1.3–1.7%) — I/O de log, não Duration.

### Conclusão desta medição

~9/10 do wall = **sandbox + DB + sync**, não cobertura de código. Re-run com
slots already ready + cache skip deve cair para dezenas de segundos; o
primeiro Coverage do card paga o create completo.

Score do run: `needs_work` (8 pass / 6 fail) — fora do escopo deste log.
