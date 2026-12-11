# PRs do card

_Dumped at 2026-12-11T13:23:22-03:00 · 1 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/api-main#789

- title: DOP-1140: api-main handoff
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DOP-1140-funnel-config-unified-api`
- url: https://github.com/olie-ai/api-main/pull/789
- mergeable: `CONFLICTING`
- mergeStateStatus: `DIRTY`
- **merge conflict: yes** — OPEN PR cannot merge into base until conflicts are resolved (mandatory correction finding; correction.md §2).
- local: `resolvido`

### Checks

- **lint-commits** · workflow `Conventional Commits` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48692964176/job/149672809924

- **tests (shard 1/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48692964326/job/149672811057

- **tests (shard 2/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48692964326/job/149672810976

- **tests (shard 3/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48692964326/job/149672810956

- **tests (shard 4/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48692964326/job/149672811012

- **run-phpstan** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48692964326/job/149672810618

- **complete-tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/48692964326/job/149676489156

- **security/snyk (guilherme22001)** · workflow `—` · status `SUCCESS` · conclusion `SUCCESS`
  - url: https://app.snyk.io/org/guilherme22001/pr-checks/b2f1c4d9-6ab0-40c8-bdd6-14cd3e1b4ebb

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
