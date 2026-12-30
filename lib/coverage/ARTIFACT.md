# Coverage artifact (manager → agent)

Problema: o prompt `coverage-testing.md` media e implementava no mesmo chat (sandbox,
Pest, ledger, ratchet) e gastava tokens em orquestração. O manager mede; o agente
só lê o artefato e, se precisar, implementa testes.

## Onde vive

```
${XDG_DATA_HOME:-~/.local/share}/project-card-manager/coverage/<project>/<code>/
  latest.json    # contrato abaixo (sempre a última medição)
  latest.md      # resumo humano
  <timestamp>/   # cópia imutável daquela corrida (json + pest logs)
```

O agent abre `latest.json` do card (ou o path que o usuário colar).

## `latest.json` (version 1)

| Campo | Significado |
| --- | --- |
| `version` | `1` |
| `project` / `code` | Card |
| `measured_at` | ISO local |
| `api_main` | Worktree `api-main` medido |
| `tip` | `git rev-parse HEAD` |
| `dirty` | Lista de paths alterados vs `HEAD` (staged ou não) + não rastreados. `[]` = worktree limpo. As linhas in-scope usam merge-base vs worktree, então incluem o não commitado. |
| `status` | `pass` \| `needs_work` \| `empty` \| `error` |
| `summary` | Contagens (`passed`, `failed`, `skipped_sha`, `blocked`, `no_related_test`) |
| `files[]` | Uma entrada por `app/**/*.php` do change-set (após skip `sha:`) |
| `logs.pest_dir` | Diretório com stdout do Pest por Via |
| `error` | Texto quando `status=error`; `null` nos outros casos. `error` quer dizer que pelo menos um batch com Via não tem a linha `# exit=` no log, ou seja, o Pest nunca rodou (sandbox não subiu, `job run` sem id, cópia do log falhou). Nesse caso `files[].agent_action` vai `null`, o ledger não é atualizado e a medição precisa ser refeita. |

### Cada `files[]`

| Campo | Significado |
| --- | --- |
| `file` | Path repo-relative (`app/...`) |
| `fqcn` | PSR-4 |
| `status` | `pass` \| `fail` \| `skip_sha` \| `blocked` \| `no_related_test` |
| `band` | `new` \| `small` \| `large` |
| `in_scope_pct` | % das linhas executáveis do hunk cobertas |
| `in_scope_uncovered` | Lista de linhas / ranges ainda vermelhas no hunk |
| `file_raw_pct` | % Pest do arquivo inteiro |
| `prev_file_raw_pct` | Baseline do ledger (ou `null`) |
| `ratchet_target_pct` | `min(100, prev+1)` quando Large + prev existe |
| `via_tests` | `*Test.php` usados na medição |
| `sha` | `sha:<fp>` atual (`workvm-ledger-sha.sh`) |
| `agent_action` | Instrução curta se `fail` / `blocked` / `no_related_test`; senão `null` |
| `notes` | Texto livre (hunks, ratchet, PCOV) |

Gates = os de `coverage-testing.md` / ledger (in-scope 100%; Small/New → File raw 100%; Large → +1pp vs prev).

Pest `--coverage` (PCOV) imprime paths relativos sob `App\` (`Exceptions/…/Foo`, `Mcp/Tools/Bar`) e linhas descobertas como `54 / 93.3%` ou `51..59, 50..60 / 60.7%`. Arquivos com **100%** somem da tabela texto. O scorer normaliza aliases; ao juntar batches, só usa vias relacionadas ao arquivo e trata ausência no batch relacionado como 100% (um `0%` de batch alheio não clobber). MCP tools não fuzzy-matcham `*CrudTest`.

## Medição (manager)

`bin/workvm-host-card-coverage --project olie|locav|televisao|opbed --code CODE [--jobs N|auto] [--all] [--ignore-ledger]`.

`--ignore-ledger` / `WORKVM_IGNORE_LEDGER=1`: ignora `skip_sha` e o ratchet (`prev`); mede o change-set como na primeira vez. Pass ainda atualiza o ledger. Não confundir com `--all` (árvore inteira).

Default `--jobs auto`: um sandbox `cov-<code>-0` (profile `mutation`),
`WORKVM_COVERAGE_JOBS|1`, `WORKVM_COVERAGE_KEEP_POOL=1`. Locav/Televisão
também usam o pool (PCOV na imagem `:sandbox`). Escape serial no host-card:
`WORKVM_COVERAGE_HOST_SERIAL=1`. Contrato de logs (`pest/batch-N.log` +
`.vias`) não muda — só o wall clock. O sync para o sandbox só é pulado quando
o porcelain do worktree está vazio, inclusive untracked (`*Test.php` novo
entra no lote Via e precisa existir no sandbox).

`WORKVM_COVERAGE_VIA_PACKS` (default `1`): um job denso de `pest --coverage`
(paralelismo = Pest `--parallel`). `0` = legado (um job por conjunto Via).
`N>1` = até N packs (ondas multi-sandbox). Arquivos sem Via ficam num batch
vazio (sem Pest).

No slot, cada batch gera `.workvm-coverage-phpunit.xml` via
`lib/coverage/phpunit_temp.py` (não altera o `phpunit.xml` do repo; temp apagado
após o job):

1. Suite `workvm-coverage` com os `*Test.php` do batch — ParaTest aceita **1**
   path; packing precisa disso para `--parallel`.
2. `<source>` estreito aos `app/*.php` do batch (`batch-N.apps`) — evita dump de
   todo `app/` (A1). Opt-out: `WORKVM_COVERAGE_FULL_SOURCE=1`. O source também
   inclui os arquivos das classes declaradas em `covers()` nas Vias; senão o
   PHPUnit marca warning e o Clover sai 0%.
3. Coverage via `--coverage-clover=.workvm-coverage-clover.xml` (A2) — sem tabela
   texto no stdout. O driver copia para `pest/batch-N.clover.xml`; `score.py`
   parseia Clover (fallback: tabela Pest legada). Opt-out texto:
   `WORKVM_COVERAGE_TEXT=1`.

`--parallel` default: `nproc-1`, sem teto (neste host nproc=32 → 31). Mutation usa `min(nproc-1, 22)`.
Override explícito: `WORKVM_COVERAGE_PROCESSES=N`. Opt-out parallel: `=1`
(mesmo temp/suite/source). Suite vazia: o driver aborta / descarta Clover;
`score.py` marca `error` (`pest_suite_empty`) em vez de gaps fictícios.

## Fluxo

1. Usuário: manager → **Coverage** (projeto + card). Replay sem skip/ratchet: `--ignore-ledger` ou `WORKVM_IGNORE_LEDGER=1`.
2. Script grava `latest.json` / `latest.md` e atualiza linhas **pass** em `${XDG_DATA_HOME:-~/.local/share}/project-card-manager/ledgers/<project>/coverage-ledger.md` (`olie`|`locav`|`televisao`|`opbed`).
3. Usuário cola o path (ou pede “olha o coverage”) no chat.
4. Agente: se `status=pass|empty` → ok; se `needs_work` → implementa só `agent_action` nos testes; se `error` → **não** implementa nada (a medição não rodou), mostra `error` ao usuário e pede Coverage de novo; **não** sobe sandbox nem roda Pest.
5. Usuário re-roda Coverage no manager até `pass`.
