# Mutation artifact (manager → agent)

Problema: o prompt `mutation-testing.md` media e implementava no mesmo chat
(sandbox, `pest --mutate`, ledger, drain paralelo) e gastava tokens em
orquestração. O manager mede; o agente só lê o artefato e, se precisar,
aperta asserts (ou documenta `equivalent`).

## Onde vive

```
${XDG_DATA_HOME:-~/.local/share}/project-card-manager/mutation/<project>/<code>/
  latest.json
  latest.md
  <timestamp>/   # plan + logs pest/mutate
```

## `latest.json` (version 1)

| Campo | Significado |
| --- | --- |
| `version` | `1` |
| `project` / `code` | Card |
| `measured_at` | ISO local |
| `api_main` | Worktree medido |
| `tip` | `git rev-parse HEAD` (short) |
| `status` | `pass` \| `needs_work` \| `empty` \| `error` |
| `summary` | `passed` / `failed` / `skipped_sha` / `blocked` |
| `files[]` | Um por `*Test.php` do change-set (após skip `sha:`) |
| `logs.mutate_dir` | Diretório do run (`mutate/packed.log` + fan-out) |

### Cada `files[]`

| Campo | Significado |
| --- | --- |
| `file` | `tests/.../*Test.php` |
| `status` | `pass` \| `fail` \| `skip_sha` \| `blocked` |
| `result` | `100%` \| `equivalent` \| `—` (ledger Result) |
| `classes` | `--class` FQCNs + path + hunks |
| `in_scope_untested` | Lista `{id, line, mutator, path, fqcn}` ainda vivos no hunk |
| `pest_raw_score` | Score Pest da última corrida (pode ser &lt;100 com OOS) |
| `sha` | `sha:` test + production paths do `--class` |
| `agent_action` | Instrução se `fail`/`blocked`; senão `null` |
| `notes` | Texto livre |

Gates: só mutações **in-scope** (hunks do diff). Zero in-scope ou todas mortas → `100%`. Sobreviventes behavior-preserving → agente marca `equivalent` (com ids) no próximo ciclo / ledger — o medidor **não** inventa equivalent sozinho. OOS untested não falha o gate.

## Filtro de linhas do change-set

No gate normal o Pest continua com `--covered-only`, e o plugin intersecta essas linhas com o JSON do card (`lib/mutation/changed_lines.py` → `mutate/changed-lines.json`). Só entram mutantes em linhas executáveis que o diff alterou. Linha coberta e intacta fica de fora.

O comando grava o JSON, valida com `--check` e passa `WORKVM_MUTATION_CHANGED_LINES` no packed, no `PACK=0` e no `HOST_SERIAL`. JSON ausente ou inválido aborta a medição. Sem fallback para mutar o arquivo inteiro.

Antes do mutate, `lib/mutation/patch_mutate_plugin.py` reaplica o helper no `vendor` que o Pest carrega. `composer install` devolve o plugin de fábrica; a Mutation recoloca o patch. O patcher cobre `pest-plugin-mutate` v5 (`$this->coveredLines($coverageData)`) e v4 (`lineCoverage()` + `calculateTimeout` no `Container`). Estrutura desconhecida do `MutationTestRunner` também aborta.

O timeout de cada mutante é `max(estoque, ceil(serial × 1,5))`. Estoque continua `suite_paralela + max(5s, 20%)`. Serial é a soma das durações seriais dos arquivos de teste que cobrem aquele mutante, medidas de novo sem `--parallel` depois da suíte inicial. Filho de mutante corre esses testes em série; o wall paralelo da suíte não serve de teto. Falha nessa medida aborta a Mutation.

Timeout de mutante aborta o Pest (`stopExecution`, exit 1) e o score marca `blocked`. Timeout não conta como kill e não vira `needs_work` por untested. O log traz `timeout no mutante …; abortando mutation.`

`--all` / `WORKVM_MEASURE_ALL=1` é o escape hatch da árvore coberta: o comando **não** gera o JSON e **não** passa o env, então o Pest volta ao `--covered-only` stock. Não use `--all` no gate do card.

## Fluxo

O sync para o sandbox só é pulado quando o porcelain do worktree está vazio,
inclusive untracked (`*Test.php` novo precisa existir no sandbox).

1. Usuário: manager → **Mutation**. Replay sem skip: `bin/workvm-host-card-mutation --project … --code … --ignore-ledger` (ou `WORKVM_IGNORE_LEDGER=1` / `manager.sh --ignore-ledger`). Ignora `skip_sha` e muta o change-set como na primeira vez; pass ainda atualiza o ledger. `--all` continua sendo a árvore coberta, sem o filtro de linhas do card.
2. Script: change-set → dump/check do JSON de linhas → patch do plugin mutate → **mutate packed** (default): suite efêmera `workvm-mutation` + `mutates(FQCN)` só no sandbox + um `pest --mutate --covered-only --parallel` (`min(nproc-1, 22)`; sandbox mem **15g**; `lib/mutation/phpunit_temp.py`, `mutates_inject.py`). O `<source>` estreito une os `app/*.php` do lote com os arquivos das classes em `covers()` das Vias — senão o PHPUnit marca warning e o pack aborta antes de mutar. O plugin restringe os mutantes a `covered ∩ linhas do diff`. Sem baseline separado: o Pest já roda a suíte inicial e não muta se o exit for ≠ 0. O score lê `mutate/packed.log` (ou os logs `--class` se PACK=0 / HOST_SERIAL). Suíte inicial vermelha, infra, log vazio ou suíte verde sem `Mutations`/`Score` → `blocked`, nunca `pass` 100%. Inject `mutates()` em **cada** via Pest da suíte (`it`/`describe`/…; Pest `--mutate` sem `--path`/`--class` só corre `__pest_mutate_only`). Via PHPUnit não hospeda `mutates()`: inject=0 ou FQCN órfã aborta o pack (`blocked`). Pack com exit ≠ 0 também aborta: o score lê `packed.log` e não cede a logs `--class`. Sem fallback automático — o usuário corrige o erro e re-roda Mutation. Opt-in explícito `WORKVM_MUTATION_PACK=0` / `HOST_SERIAL=1` continua 1 `--class` por run. “No tests found” → `empty` no score. Fan-out do log para `mutate/<via>/<FQCN>.log`. Opt-out: `WORKVM_MUTATION_PACK=0` → 1 `--class` por run com dedupe `_by_class` + `flock`. → `latest.json` + upsert **pass** em `${XDG_DATA_HOME:-~/.local/share}/project-card-manager/ledgers/<project>/mutation-ledger.md` (`olie`|`locav`|`televisao`|`opbed`).
3. Agente: se `needs_work`, trata **todo** o `in_scope_untested` no mesmo turno
   (kills killable no hunk + `equivalent` verdadeiro via
   `workvm-host-card agent-host … ledger-upsert`). O `agent-host` tenta o
   `ledger-upsert` do clone que o invocou; se esse write falhar, cai no bridge.
   O bridge prefere o `worktree/git` do card quando esse bin existe, para um
   `~/git` atrasado não recusar `--project opbed`. Não pingar um mutante por
   remedir nem perseguir o `%` packed. `--covered-only` é por mutante: vizinho
   UNTESTED na linha já exercitada → classificar/upsert, sem outro teste
   parecido. **Não** sobe sandbox nem roda mutate; **não** `@` / `Path.write`
   o ledger XDG pelo Shell sandboxed.
4. Usuário re-roda Mutation até `pass`.
