# PRs do card

_Dumped at 2026-12-17T20:24:34-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## BMWords/MicroServiceEmail#65

- title: feat(TV-286): e-mail de discrepância no reconhecimento facial para o SUPER_ADMIN
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `feature/TV-286-face-recognition-discrepancy-email`
- url: https://github.com/BMWords/MicroServiceEmail/pull/65
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **lint-fix** · workflow `Lint (Biome) - auto fix` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/BMWords/MicroServiceEmail/actions/runs/49783897061/job/153373868790

- **build-app** · workflow `Run Unit/Feature Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/BMWords/MicroServiceEmail/actions/runs/49783897088/job/153373868763

- **sync** · workflow `Sync preview into open PRs` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/BMWords/MicroServiceEmail/actions/runs/49870986221/job/153680826838

### Reviews

- **KaykyTwo** · `APPROVED` · 2026-12-16T12:01:08Z · review `6370680836`
- local: `aberto`

LGTM

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## TelevisaoHope/televisao-api#133

- title: feat(TV-286): e-mail de discrepância facial para o SUPER_ADMIN (api)
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `feature/TV-286-face-recognition-discrepancy-email`
- url: https://github.com/TelevisaoHope/televisao-api/pull/133
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **lint-fix** · workflow `Lint (PHP CS Fixer) - auto fix` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/49866331542/job/153664396309

- **sync** · workflow `Sync preview into open PRs` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/49871019378/job/153680941685

- **Laravel Tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/49866331365/job/153664394396

### Reviews

- **KaykyTwo** · `APPROVED` · 2026-12-16T12:01:55Z · review `6370693391`
- local: `aberto`

LGTM

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
