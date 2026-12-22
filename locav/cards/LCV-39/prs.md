# PRs do card

_Dumped at 2026-12-22T13:00:22-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## enterscience/LocavFront#325

- title: LCV-39: locav-front handoff
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `feature/lcv-39-customer-profile-add-payment-method`
- url: https://github.com/enterscience/LocavFront/pull/325
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **build** · workflow `Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/49568438760/job/152627008409

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/49568438956/job/152627008425

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/49568381414/job/152626799600

### Reviews

- **torelli-codigos** · `APPROVED` · 2026-12-16T18:28:17Z · review `6377646699`
- local: `aberto`

LGTM

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## enterscience/LocavApi#221

- title: LCV-39: LocavApi handoff
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `feature/lcv-39-customer-profile-add-payment-method`
- url: https://github.com/enterscience/LocavApi/pull/221
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **Unit testing** · workflow `tests` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/enterscience/LocavApi/actions/runs/50197965738/job/154811759524
  - motivo:
    - step: Config project
    - FAILED  Tests\Feature\Material\MaterialStoreTest > check material column…
    - ##[error]Process completed with exit code 1.
    - 2026-12-18 01:07:05.178 UTC [695] ERROR:  invalid input syntax for type uuid: "01a286b0-3752-72ef-acd1-a3a36dfba2fd0"
    - 2026-12-18 01:07:05.179 UTC [695] ERROR:  current transaction is aborted, commands ignored until end of transaction block
    - Tests:    1 failed, 1143 passed (3022 assertions)

### Reviews

- **torelli-codigos** · `APPROVED` · 2026-12-16T18:29:59Z · review `6377656320`
- local: `aberto`

LGTM, só um ajuste

Inclusive, fique livre para ver se na _skill_/_rule_ não está contemplando isso. Tem que ver o porquê da IA ter 'esquecido'

- **torelli-codigos** · `APPROVED` · 2026-12-18T12:09:55Z · review `6410192848`
- local: `aberto`

### Threads inline

#### thread `4951087882` · `tests/Feature/User/UserPaymentMethodsTest.php:18`

- local: `aberto`

**torelli-codigos** · 2026-12-16T18:28:54Z

Comentar importações corretamente

#### thread `4951090670` · `database/migrations/2026_12_15_110126_add_payment_methods_to_customers_table.php:6`

- local: `aberto`

**torelli-codigos** · 2026-12-16T18:29:07Z

Comentar importações corretamente

### Comentários gerais

**fabriciogferreira** · 2026-12-18T01:05:47Z · comment `7826472610`

- local: `aberto`

## Auditoria da correção (LCV-39)

- Comentários `//* … imports` adicionados em `tests/Feature/User/UserPaymentMethodsTest.php` e na migration `add_payment_methods_to_customers_table`.
- Convenção documentada na rule/skill de import sections (overlay do meta) para os próximos cards.
- Threads da review sobre imports: resolvidas no Card Spec; suíte Pest 1144 passed.
