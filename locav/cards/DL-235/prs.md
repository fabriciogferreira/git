# PRs do card

_Dumped at 2026-12-22T13:04:00-03:00 · 4 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## enterscience/LocavFront#326

- title: relatórios adicionais, correções de inconsistencia nos fluxos.
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DL-102-locav-cards`
- url: https://github.com/enterscience/LocavFront/pull/326
- mergeable: `CONFLICTING`
- mergeStateStatus: `DIRTY`
- **merge conflict: yes** — OPEN PR cannot merge into base until conflicts are resolved (mandatory correction finding; correction.md §2).

### Checks

- **build** · workflow `Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/50155376229/job/154663740967

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/50155376380/job/154663741186

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/50155113891/job/154662812269

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## enterscience/LocavApi#224

- title: feat(DL-235): relatório mensal de pagamentos a receber e recebidos
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DL-235-relatorio-pagamentos-mensais`
- url: https://github.com/enterscience/LocavApi/pull/224
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **Unit testing** · workflow `tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavApi/actions/runs/50802444087/job/156779715522

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## enterscience/LocavApi#222

- title: DL-102: adicionar relatórios financeiros e corrigir cobranças, pagamentos e reposição de estoque
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DL-102-locav-cards`
- url: https://github.com/enterscience/LocavApi/pull/222
- mergeable: `CONFLICTING`
- mergeStateStatus: `DIRTY`
- **merge conflict: yes** — OPEN PR cannot merge into base until conflicts are resolved (mandatory correction finding; correction.md §2).

### Checks

- **Unit testing** · workflow `tests` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/enterscience/LocavApi/actions/runs/50154883723/job/154662004894
  - motivo:
    - step: Config project
    - FAILED  Tests\Service\Charge\AutomaticChargeTest > comman…  QueryException
    - SQLSTATE[25P02]: In failed sql transaction: 7 ERROR:  current transaction is aborted, commands ignored until end of transaction block (Connection: pgsql, Host: 127.0.0.1, Port: 5432, Database: locav_testing, SQL: delete from "cache_locks" where "key" = locav-cache-charges:monthly:generation and "owner" = tMiDNUofzpox1JXM)
    - ##[error]Process completed with exit code 2.
    - 2026-12-17 20:55:04.061 UTC [715] ERROR:  invalid input syntax for type uuid: "01a285c9-7c75-7175-884d-78553b07bc9c0"
    - 2026-12-17 20:55:04.061 UTC [715] ERROR:  current transaction is aborted, commands ignored until end of transaction block
    - 2026-12-17 21:00:25.789 UTC [2918] ERROR:  duplicate key value violates unique constraint "cache_locks_pkey"
    - 2026-12-17 21:00:25.789 UTC [2918] ERROR:  current transaction is aborted, commands ignored until end of transaction block
    - 2026-12-17 21:00:25.790 UTC [2918] ERROR:  current transaction is aborted, commands ignored until end of transaction block
    - Tests:    1 failed, 1272 passed (4094 assertions)

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## enterscience/LocavFront#328

- title: feat(DL-235): tela mensal de pagamentos a receber e recebidos
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DL-235-relatorio-pagamentos-mensais`
- url: https://github.com/enterscience/LocavFront/pull/328
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **build** · workflow `Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/50802566459/job/156780139886

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/50802566356/job/156780139710

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/50802211538/job/156778914779

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
