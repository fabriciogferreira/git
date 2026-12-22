# PRs do card

_Dumped at 2026-12-22T12:59:51-03:00 · 4 PR(s) linkado(s) no card (mídia, Caderno, forms)._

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

## enterscience/LocavApi#226

- title: feat(LCV-39): consultar vencimentos de contratos por período
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/LCV-39-relatorio-vencimentos`
- url: https://github.com/enterscience/LocavApi/pull/226
- mergeable: `MERGEABLE`
- mergeStateStatus: `UNSTABLE`

### Checks

- **Unit testing** · workflow `tests` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/enterscience/LocavApi/actions/runs/51062619362/job/157662559723
  - motivo:
    - _motivo indisponível: log not found: 157662559723_

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## enterscience/LocavApi#222

_erro ao buscar o PR: gh: No server is currently available to service your request. Sorry about that. Please try resubmitting your request and contact us if the problem persists. (HTTP 503)_

## enterscience/LocavFront#330

- title: feat(LCV-39): exibir vencimentos de contratos por período
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/LCV-39-relatorio-vencimentos`
- url: https://github.com/enterscience/LocavFront/pull/330
- mergeable: `MERGEABLE`
- mergeStateStatus: `UNSTABLE`

### Checks

- **build** · workflow `Build` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/enterscience/LocavFront/actions/runs/51062821245/job/157663253400
  - motivo:
    - _motivo indisponível: log not found: 157663253400_

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/enterscience/LocavFront/actions/runs/51062821254/job/157663252566
  - motivo:
    - _motivo indisponível: log not found: 157663252566_

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/enterscience/LocavFront/actions/runs/51062339310/job/157661597563
  - motivo:
    - _motivo indisponível: log not found: 157661597563_

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
