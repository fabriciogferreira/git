# PRs do card

_Dumped at 2026-12-17T21:24:01-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## enterscience/LocavFront#325

- title: LCV-39: locav-front handoff
- state: `OPEN`
- reviewDecision: `APPROVED`
- branch: `feature/lcv-39-customer-profile-add-payment-method`
- url: https://github.com/enterscience/LocavFront/pull/325
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **build** · workflow `Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/49568438760/job/152627008409

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/49568438956/job/152627008425

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/49568381414/job/152626799600

### Reviews

- **torelli-codigos** · `APPROVED` · 2026-12-16T18:28:17Z · review `6377646699`
- local: `resolvido`

LGTM

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## enterscience/LocavApi#221

- title: LCV-39: LocavApi handoff
- state: `OPEN`
- reviewDecision: `APPROVED`
- branch: `feature/lcv-39-customer-profile-add-payment-method`
- url: https://github.com/enterscience/LocavApi/pull/221
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **Unit testing** · workflow `tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavApi/actions/runs/49568403526/job/152626884618

### Reviews

- **torelli-codigos** · `APPROVED` · 2026-12-16T18:29:59Z · review `6377656320`
- local: `resolvido`

LGTM, só um ajuste

Inclusive, fique livre para ver se na _skill_/_rule_ não está contemplando isso. Tem que ver o porquê da IA ter 'esquecido'

### Threads inline

#### thread `4951087882` · `tests/Feature/User/UserPaymentMethodsTest.php:11`

- local: `resolvido`

**torelli-codigos** · 2026-12-16T18:28:54Z

Comentar importações corretamente

#### thread `4951090670` · `database/migrations/2026_12_15_110126_add_payment_methods_to_customers_table.php:5`

- local: `resolvido`

**torelli-codigos** · 2026-12-16T18:29:07Z

Comentar importações corretamente

### Comentários gerais

_nenhum_
