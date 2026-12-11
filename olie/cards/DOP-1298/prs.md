# PRs do card

_Dumped at 2026-12-11T10:37:29-03:00 · 4 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/olie-fronts#847

- title: Deploy
- state: `MERGED`
- reviewDecision: `—`
- branch: `develop`
- url: https://github.com/olie-ai/olie-fronts/pull/847
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **Lint** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/48603223200/job/149354999763

- **Lint commit messages** · workflow `CI` · status `COMPLETED` · conclusion `SKIPPED`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/48603223200/job/149355063738

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## olie-ai/api-main#788

- title: Deploy
- state: `MERGED`
- reviewDecision: `—`
- branch: `develop`
- url: https://github.com/olie-ai/api-main/pull/788
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **security/snyk (guilherme22001)** · workflow `—` · status `SUCCESS` · conclusion `SUCCESS`
  - url: https://app.snyk.io/org/guilherme22001/pr-checks/3e3dc048-5a87-4a68-a92f-4d505445bd62

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## olie-ai/olie-fronts#837

- title: DOP-1298 [Config IA] 1.8 Checklists da etapa
- state: `MERGED`
- reviewDecision: `—`
- branch: `feature/DOP-1298-step-checklists`
- url: https://github.com/olie-ai/olie-fronts/pull/837
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **Lint** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/47104816801/job/144247688521

- **Lint commit messages** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/47104816801/job/144247689009

### Reviews

- **fabriciogferreira** · `APPROVED` · 2026-12-09T22:33:12Z · review `6270467274`
- local: `aberto`

Colleague review Pass.

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## olie-ai/api-main#773

- title: DOP-1298 [Config IA] 1.8 Checklists da etapa
- state: `MERGED`
- reviewDecision: `—`
- branch: `feature/DOP-1298-step-checklists`
- url: https://github.com/olie-ai/api-main/pull/773
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **lint-commits** · workflow `Conventional Commits` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48603022709/job/149354322188

- **tests (shard 1/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48603022799/job/149354322527

- **tests (shard 2/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48603022799/job/149354322429

- **tests (shard 3/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48603022799/job/149354321798

- **tests (shard 4/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48603022799/job/149354322599

- **run-phpstan** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48603022799/job/149354322991

- **complete-tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48603022799/job/149362271511

- **security/snyk (guilherme22001)** · workflow `—` · status `SUCCESS` · conclusion `SUCCESS`
  - url: https://app.snyk.io/org/guilherme22001/pr-checks/01568d92-3422-4872-9c74-25b155b77a49

### Reviews

- **fabriciogferreira** · `APPROVED` · 2026-12-09T22:33:11Z · review `6270466859`
- local: `aberto`

Colleague review Pass.

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
