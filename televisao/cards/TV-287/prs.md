# PRs do card

_Dumped at 2026-12-17T20:24:41-03:00 · 4 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## TelevisaoHope/televisao-front#153

- title: feat(TV-287): registros de discrepância facial da consulta, com print (front)
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `feature/TV-287-consultation-face-discrepancies`
- url: https://github.com/TelevisaoHope/televisao-front/pull/153
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/49864380753/job/153657553400

- **lint-fix** · workflow `Lint (Biome) - auto fix` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/49864380462/job/153657482895

- **sync** · workflow `Sync preview into open PRs` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/49865309412/job/153660762271

- **Bun Tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/49864380647/job/153657485894

### Reviews

- **torelli-codigos** · `APPROVED` · 2026-12-16T17:55:04Z · review `6377085246`
- local: `aberto`

Excelente!

### Threads inline

_nenhuma_

### Comentários gerais

**felipeSoaresEnterScience** · 2026-12-15T12:27:16Z · comment `7734893627`

- local: `aberto`

Utilizei o stack para ficar mais fácil de corrigir 

1 listagem geral por consulta e o outro  monstra listagem e ver discrepância de uma consulta específica

## TelevisaoHope/televisao-api#132

- title: feat(TV-287): logs de discrepância facial para o SUPER_ADMIN (api)
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `feature/TV-287-face-recognition-discrepancy-logs`
- url: https://github.com/TelevisaoHope/televisao-api/pull/132
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **lint-fix** · workflow `Lint (PHP CS Fixer) - auto fix` · status `COMPLETED` · conclusion `SKIPPED`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/49850237273/job/153660782845

- **sync** · workflow `Sync preview into open PRs` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/49866315635/job/153664340867

- **Laravel Tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/49850237241/job/153660759754

### Reviews

- **torelli-codigos** · `APPROVED` · 2026-12-16T17:54:07Z · review `6377067704`
- local: `aberto`

LGTM

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## TelevisaoHope/televisao-front#154

- title: feat(TV-287): listagem de consultas com discrepância facial (front)
- state: `MERGED`
- reviewDecision: `—`
- branch: `feature/TV-287-face-recognition-discrepancy-logs`
- url: https://github.com/TelevisaoHope/televisao-front/pull/154
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/49865321509/job/153660793991

- **lint-fix** · workflow `Lint (Biome) - auto fix` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/49865321577/job/153660796683

- **sync** · workflow `Sync preview into open PRs` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/49870825352/job/153680259726

- **Bun Tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/49865321808/job/153660796862

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## TelevisaoHope/televisao-front#152

- title: feat(TV-287): ver registro de discrepância facial com print (front)
- state: `CLOSED`
- reviewDecision: `—`
- branch: `feature/TV-287-face-discrepancy-view`
- url: https://github.com/TelevisaoHope/televisao-front/pull/152
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **sync** · workflow `Sync preview into open PRs` · status `COMPLETED` · conclusion `SKIPPED`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/49536099688/job/152512719126

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/49535551432/job/152510771213

- **lint-fix** · workflow `Lint (Biome) - auto fix` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/49535551259/job/152510772410

- **Bun Tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/49535551436/job/152510772616

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

**felipeSoaresEnterScience** · 2026-12-15T12:06:18Z · comment `7734324753`

- local: `aberto`

Unido ao #153: o front ficou em 2 PRs. O commit deste PR já está na branch do #153.
