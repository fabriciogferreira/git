# PRs do card

_Dumped at 2026-12-18T10:40:47-03:00 · 4 PR(s) linkado(s) no card (mídia, Caderno, forms)._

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

## enterscience/LocavApi#222

- title: DL-102: adicionar relatórios financeiros e corrigir cobranças, pagamentos e reposição de estoque
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DL-102-locav-cards`
- url: https://github.com/enterscience/LocavApi/pull/222
- mergeable: `CONFLICTING`
- mergeStateStatus: `DIRTY`
- **merge conflict: yes** — OPEN PR cannot merge into base until conflicts are resolved (mandatory correction finding; correction.md §2).

### Checks

- **Unit testing** · workflow `tests` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/enterscience/LocavApi/actions/runs/50154883723/job/154662004894
  - motivo:
    - step: Config project
    - FAILED  Tests\Service\Charge\AutomaticChargeTest > comman…  QueryException
    - SQLSTATE[25P02]: In failed sql transaction: 7 ERROR:  current transaction is aborted, commands ignored until end of transaction block (Connection: pgsql, Host: 127.0.0.1, Port: 5432, Database: locav_testing, SQL: delete from "cache_locks" where "key" = locav-cache-charges:monthly:generation and "owner" = tMiDNUofzpox1JXM)
    - ##[error]Process completed with exit code 2.
    - 2026-12-17 20:55:04.061 UTC [715] ERROR:  invalid input syntax for type uuid: "01a285c9-7c75-7175-884d-78553b07bc9c0"
    - 2026-12-17 20:55:04.061 UTC [715] ERROR:  current transaction is aborted, commands ignored until end of transaction block
    - 2026-12-17 21:00:25.789 UTC [2918] ERROR:  duplicate key value violates unique constraint "cache_locks_pkey"
    - 2026-12-17 21:00:25.789 UTC [2918] ERROR:  current transaction is aborted, commands ignored until end of transaction block
    - 2026-12-17 21:00:25.790 UTC [2918] ERROR:  current transaction is aborted, commands ignored until end of transaction block
    - Tests:    1 failed, 1272 passed (4094 assertions)

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## enterscience/LocavFront#303

- title: feat: add compensation statuses to customer monthly report schema
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `dl-237-adicionar-indenizacao-no-relatorio-mensal-dos-clientes-e-no-relatorio-de-pagamentos-a-receber-recebidos`
- url: https://github.com/enterscience/LocavFront/pull/303
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **build** · workflow `Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/27715238132/job/81986341454

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/27715236190/job/81986337880

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavFront/actions/runs/27714522023/job/81983834280

### Reviews

- **copilot-pull-request-reviewer[bot]** · `COMMENTED` · 2026-06-17T19:47:11Z · review `4519096675`
- local: `aberto`

## Pull request overview

Adds `compensationStatuses` to the Zod schema for the customer monthly report response, extending the typed/validated filter metadata returned by the reports API.

**Changes:**
- Extended `customerMonthlyReportSchema.filters` to include `compensationStatuses` alongside existing `orderStatuses` and `chargeStatuses`.






---

💡 <a href="/enterscience/LocavFront/new/preview?filename=.github/instructions/*.instructions.md" class="Link--inTextBlock" target="_blank" rel="noopener noreferrer">Add Copilot custom instructions</a> for smarter, more guided reviews. <a href="https://docs.github.com/en/copilot/customizing-copilot/adding-repository-custom-instructions-for-github-copilot" class="Link--inTextBlock" target="_blank" rel="noopener noreferrer">Learn how to get started</a>.

- **torelli-codigos** · `APPROVED` · 2026-06-18T12:11:26Z · review `4524716906`
- local: `aberto`

LGTM

### Threads inline

#### thread `3431007571` · `src/hooks/query/reports/use-customer-monthly-report.ts:77`

- local: `aberto`

**Copilot** · 2026-06-17T19:47:11Z

`compensationStatuses.slug` is currently using the generic `statusSchema`, but elsewhere in the codebase compensation statuses are constrained to `chargeStatusSchema` (PENDING/FINISHED) (e.g. `src/schemas/compensation.ts` and `src/schemas/construction-site.ts`). Using the broader enum here weakens validation/type-safety for this response shape.

### Comentários gerais

_nenhum_

## enterscience/LocavApi#205

- title: feat: add compensation status handling and aggregation in customerMon…
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `dl-237-adicionar-indenizacao-no-relatorio-mensal-dos-clientes-e-no-relatorio-de-pagamentos-a-receber-recebidos`
- url: https://github.com/enterscience/LocavApi/pull/205
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **Unit testing** · workflow `tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/enterscience/LocavApi/actions/runs/27715589822/job/81987560728

### Reviews

- **copilot-pull-request-reviewer[bot]** · `COMMENTED` · 2026-06-17T19:54:30Z · review `4519151209`
- local: `aberto`

## Pull request overview

Este PR estende o endpoint de relatório `customerMonthly` para também considerar processos de **Compensation/Indenização**, retornando agregações por material e incluindo os novos status disponíveis no bloco de filtros da resposta.

**Changes:**
- Adiciona lista de `compensationStatuses` (PENDING/FINISHED) e inclui no payload de filtros.
- Inclui uma nova query SQL e normalização para retornar itens do tipo `COMPENSATION` no relatório mensal do cliente.
- Atualiza o arquivo `.php-cs-fixer.cache` (cache do formatter).

### Reviewed changes

Copilot reviewed 2 out of 2 changed files in this pull request and generated 2 comments.

| File | Description |
| ---- | ----------- |
| app/Http/Controllers/ReportsController.php | Inclui status e agregação de compensações no relatório `customerMonthly` e adiciona o retorno no payload. |
| .php-cs-fixer.cache | Atualiza cache gerado pelo PHP-CS-Fixer (arquivo de ferramenta). |






---

💡 <a href="/enterscience/LocavApi/new/preview?filename=.github/instructions/*.instructions.md" class="Link--inTextBlock" target="_blank" rel="noopener noreferrer">Add Copilot custom instructions</a> for smarter, more guided reviews. <a href="https://docs.github.com/en/copilot/customizing-copilot/adding-repository-custom-instructions-for-github-copilot" class="Link--inTextBlock" target="_blank" rel="noopener noreferrer">Learn how to get started</a>.

- **torelli-codigos** · `APPROVED` · 2026-06-18T12:11:48Z · review `4524719101`
- local: `aberto`

LGTM

### Threads inline

#### thread `3431050571` · `app/Http/Controllers/ReportsController.php:520`

- local: `aberto`

**Copilot** · 2026-06-17T19:54:30Z

The callback parameter name `$compensationStatusSlugs` is misleading here because it represents a single slug, not the array. Renaming it improves readability and avoids confusion with the outer `$compensationStatusSlugs` array.

#### thread `3431050613` · `.php-cs-fixer.cache:1`

- local: `aberto`

**Copilot** · 2026-06-17T19:54:30Z

`.php-cs-fixer.cache` is a tool-generated, environment-dependent cache file. Keeping it versioned causes noisy diffs/merge conflicts and (in this update) it now includes hashes for generated `storage/framework/views/*` files. Please remove it from the commit and add it to `.gitignore` so it isn’t tracked going forward.

### Comentários gerais

_nenhum_
