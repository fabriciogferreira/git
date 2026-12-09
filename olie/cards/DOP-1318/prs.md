# PRs do card

_Dumped at 2026-12-09T09:35:27-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/olie-fronts#842

- title: fix(billing): DOP-1318 pedir os dados de cobrança dentro do pagamento da fatura
- state: `MERGED`
- reviewDecision: `—`
- branch: `bugfix/DOP-1318-pix-boleto-payment-billing`
- url: https://github.com/olie-ai/olie-fronts/pull/842
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## olie-ai/api-main#784

- title: fix(billing): DOP-1318 responder missing_frame_billing_data ao pagar sem dados de cobrança
- state: `MERGED`
- reviewDecision: `—`
- branch: `bugfix/DOP-1318-pix-boleto-payment-billing`
- url: https://github.com/olie-ai/api-main/pull/784
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
