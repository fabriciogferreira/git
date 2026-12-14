# PRs do card

_Dumped at 2026-12-14T12:56:25-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/olie-fronts#848

- title: feat(automations): DOP-1142 paginação da listagem e labels das tools
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DOP-1142-mcp-manage-automations`
- url: https://github.com/olie-ai/olie-fronts/pull/848
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **Lint** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/48844206349/job/150192031686

- **Lint commit messages** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/48844206349/job/150192031038

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## olie-ai/api-main#790

- title: feat(automation): DOP-1142 gerenciar automações por partes via REST e MCP
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DOP-1142-mcp-manage-automations`
- url: https://github.com/olie-ai/api-main/pull/790
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **lint-commits** · workflow `Conventional Commits` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48840745244/job/150179710359

- **tests (shard 1/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48840745672/job/150179711249

- **tests (shard 2/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48840745672/job/150179711264

- **tests (shard 3/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48840745672/job/150179711423

- **tests (shard 4/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48840745672/job/150179711003

- **run-phpstan** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48840745672/job/150179710948

- **complete-tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48840745672/job/150186333520

- **security/snyk (guilherme22001)** · workflow `—` · status `SUCCESS` · conclusion `SUCCESS`
  - url: https://app.snyk.io/org/guilherme22001/pr-checks/e7366651-302a-4ef3-a197-85e52229c317

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
