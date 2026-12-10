# PRs do card

_Dumped at 2026-12-10T13:40:21-03:00 · 3 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## TelevisaoHope/televisao-meet-front#45

- title: refactor(TV-289): alinhar schema de imagem do meet-front ao novo contrato Media da API
- state: `OPEN`
- reviewDecision: `—`
- branch: `refactor/TV-289-replace-image-with-media`
- url: https://github.com/TelevisaoHope/televisao-meet-front/pull/45
- mergeable: `MERGEABLE`
- mergeStateStatus: `UNSTABLE`

### Checks

- **Biome Check** · workflow `Biome` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/TelevisaoHope/televisao-meet-front/actions/runs/48528043900/job/149087865728
  - motivo:
    - step: Run Biome
    - ##[error]File content differs from formatting output
    - error: script "lint:biome" exited with code 1
    - ##[error]Process completed with exit code 1.

- **Build Project** · workflow `Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-meet-front/actions/runs/48528044027/job/149087866283

- **react-doctor** · workflow `React Doctor` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-meet-front/actions/runs/48528043949/job/149087866527

- **React Doctor** · workflow `—` · status `SUCCESS` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-meet-front/actions/runs/48528043949

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

**github-actions[bot]** · 2026-12-03T15:01:56Z · comment `7382445446`

- local: `aberto`

<!-- react-doctor:summary -->

**React Doctor** found no new issues. 🎉

<sub>Reviewed by [React Doctor](https://react.doctor) for commit `c74ca7d`.</sub>

## TelevisaoHope/televisao-front#146

- title: refactor(TV-289): substituir Image por Media e criar o componente <Media />
- state: `OPEN`
- reviewDecision: `—`
- branch: `refactor/TV-289-replace-image-with-media`
- url: https://github.com/TelevisaoHope/televisao-front/pull/146
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/48528057657/job/149087914888

- **lint-fix** · workflow `Lint (Biome) - auto fix` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/48528057683/job/149087915928

- **Bun Tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/48528057680/job/149087915818

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## TelevisaoHope/televisao-api#121

- title: refactor: substituir Image por Media para suportar imagem e vídeo
- state: `OPEN`
- reviewDecision: `—`
- branch: `refactor/TV-289-replace-image-with-media`
- url: https://github.com/TelevisaoHope/televisao-api/pull/121
- mergeable: `MERGEABLE`
- mergeStateStatus: `UNSTABLE`

### Checks

- **Laravel Tests** · workflow `Tests` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/48528053239/job/149087897253
  - motivo:
    - step: Run tests
    - FAILED  Tests\Feature\SupportChat\SupportChatIsolationTest > `clinic isol…
    - 8 linhas FAILED no log
    - ##[error]Process completed with exit code 2.
    - 2026-12-10 10:45:47.045 UTC [753] ERROR:  duplicate key value violates unique constraint "consultation_completion_requests_pending_unique"
    - 2026-12-10 10:46:01.922 UTC [915] ERROR:  duplicate key value violates unique constraint "doctor_face_embeddings_current_unique"
    - 2026-12-10 10:46:49.629 UTC [1471] ERROR:  new row for relation "collaborators" violates check constraint "collaborators_exactly_one_organization"
    - 2026-12-10 10:46:49.726 UTC [1472] ERROR:  new row for relation "collaborators" violates check constraint "collaborators_exactly_one_organization"
    - 2026-12-10 10:47:22.294 UTC [1900] ERROR:  duplicate key value violates unique constraint "balances_owner_type_owner_id_unique"
    - 2026-12-10 10:47:22.555 UTC [1903] ERROR:  duplicate key value violates unique constraint "financial_transactions_consultation_balance_type_unique"
    - Tests:    15 failed, 1733 passed (8569 assertions)

- **lint-fix** · workflow `Lint (PHP CS Fixer) - auto fix` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/48528053114/job/149087897332

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
