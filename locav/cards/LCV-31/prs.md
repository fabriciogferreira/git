# PRs do card

_Dumped at 2026-12-10T09:53:04-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## enterscience/LocavApi#218

- title: chore: sobe API e frontend com docker compose up
- state: `OPEN`
- reviewDecision: `—`
- branch: `chore/docker-compose-local-stack`
- url: https://github.com/enterscience/LocavApi/pull/218
- mergeable: `MERGEABLE`
- mergeStateStatus: `UNSTABLE`

### Checks

- **Unit testing** · workflow `tests` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/enterscience/LocavApi/actions/runs/48547327550/job/149154817859
  - motivo:
    - step: Config project
    - FAILED  Tests\Feature\Charge\ChargeDestroyTest > fails when…  PDOException
    - 319 linhas FAILED no log
    - SQLSTATE[08006] [7] connection to server at "127.0.0.1", port 5432 failed: FATAL:  password authentication failed for user "root"
    - ##[error]Process completed with exit code 2.
    - Tests:    1116 failed, 1 passed (1 assertions)

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## enterscience/LocavFront#322

- title: chore: API em localhost:8000 e yarn.lock regenerado
- state: `OPEN`
- reviewDecision: `—`
- branch: `chore/docker-compose-local-stack`
- url: https://github.com/enterscience/LocavFront/pull/322
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **build** · workflow `Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/48547040451/job/149153826638

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/48547040340/job/149153826200

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/48547034302/job/149153804925

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
