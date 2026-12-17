# PRs do card

_Dumped at 2026-12-17T20:24:11-03:00 · 1 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## TelevisaoHope/televisao-api#126

- title: feat(TV-281): registro de discrepâncias do reconhecimento facial (api)
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `feature/TV-281-face-discrepancy-log`
- url: https://github.com/TelevisaoHope/televisao-api/pull/126
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **Laravel Tests** · workflow `Tests` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/49273731425/job/151598341996
  - motivo:
    - step: Run tests
    - FAILED  Tests\Unit\Prescription\PrescriptionPdfServiceTest > it preserves…
    - ##[error]Process completed with exit code 1.
    - 2026-12-14 11:19:04.568 UTC [837] ERROR:  duplicate key value violates unique constraint "consultation_completion_requests_pending_unique"
    - 2026-12-14 11:19:26.796 UTC [1017] ERROR:  duplicate key value violates unique constraint "doctor_face_embeddings_current_unique"
    - 2026-12-14 11:20:35.277 UTC [1600] ERROR:  new row for relation "collaborators" violates check constraint "collaborators_exactly_one_organization"
    - 2026-12-14 11:20:35.394 UTC [1601] ERROR:  new row for relation "collaborators" violates check constraint "collaborators_exactly_one_organization"
    - 2026-12-14 11:21:22.087 UTC [2057] ERROR:  duplicate key value violates unique constraint "balances_owner_type_owner_id_unique"
    - 2026-12-14 11:21:22.453 UTC [2060] ERROR:  duplicate key value violates unique constraint "financial_transactions_consultation_balance_type_unique"
    - Tests:    1 failed, 1832 passed (8975 assertions)

- **lint-fix** · workflow `Lint (PHP CS Fixer) - auto fix` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/49273731450/job/151598342290

- **sync** · workflow `Sync preview into open PRs` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/49275259452/job/151603631194

### Reviews

- **KaykyTwo** · `APPROVED` · 2026-12-14T10:45:26Z · review `6329012111`
- local: `aberto`

LGTM (so tem q resolver os conflitos)

### Threads inline

_nenhuma_

### Comentários gerais

**felipeSoaresEnterScience** · 2026-12-10T11:13:29Z · comment `7584093203`

- local: `aberto`

## 🥞 Stack de PRs

Este PR faz parte de um [stack](https://github.com/TelevisaoHope/televisao-api/stack/127): PRs encadeados, cada um sobre o anterior.

`preview` ← #125 (TV-280) ← #126 (TV-281)

- **Revisão:** cada PR tem o próprio revisor e mostra só o diff da própria camada.
- **Os dois aprovados:** use o botão **Merge stack**, que mergeia o #125 e o #126 juntos, na ordem.
- **Só o #125 aprovado:** mergeie só o #125, com **Create a merge commit**. O #126 espera.
- Não mergear o #126 isolado nem trocar a base dele.

**KaykyTwo** · 2026-12-14T10:45:53Z · comment `7695972424`

- local: `aberto`

<img width="939" height="618" alt="image" src="https://github.com/user-attachments/assets/0c11aa42-2185-4a0d-94bd-a1efb039d0ba" />
ou, como q faz isso? fica top em, bem organizado
