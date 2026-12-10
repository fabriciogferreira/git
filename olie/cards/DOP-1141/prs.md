# PRs do card

_Dumped at 2026-12-10T15:10:17-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/olie-fronts#846

- title: feat(ai-agents): DOP-1141 tradução da tool de catálogo de automações
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DOP-1141-automation-catalog`
- url: https://github.com/olie-ai/olie-fronts/pull/846
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **Lint** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/48345503590/job/148451354259

- **Lint commit messages** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/48345503590/job/148451353478

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## olie-ai/api-main#787

- title: feat(automation): DOP-1141 catálogo de componentes de automação
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DOP-1141-automation-catalog`
- url: https://github.com/olie-ai/api-main/pull/787
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **lint-commits** · workflow `Conventional Commits` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48549145365/job/149161146901

- **tests (shard 1/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48549145426/job/149161147763

- **tests (shard 2/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48549145426/job/149161147627

- **tests (shard 3/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48549145426/job/149161147332

- **tests (shard 4/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48549145426/job/149161147761

- **run-phpstan** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48549145426/job/149161147828

- **complete-tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48549145426/job/149166707871

- **security/snyk (guilherme22001)** · workflow `—` · status `SUCCESS` · conclusion `SUCCESS`
  - url: https://app.snyk.io/org/guilherme22001/pr-checks/a81ea488-11b5-491e-8d51-8159e814e3f6

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
