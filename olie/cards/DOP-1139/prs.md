# PRs do card

_Dumped at 2026-12-09T17:47:24-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/api-main#762

- title: DOP-1139 [Config IA] 1.5 Restrições de etapa
- state: `OPEN`
- reviewDecision: `CHANGES_REQUESTED`
- branch: `feature/DOP-1139-step-restrictions`
- url: https://github.com/olie-ai/api-main/pull/762
- mergeable: `MERGEABLE`
- mergeStateStatus: `BLOCKED`

### Reviews

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-12-04T11:49:25Z · review `6188398969`
- local: `resolvido` — hierarchy_depth null + MCP filter schema no tip; colleague Pass → Validação

A entrega está boa. O CRUD segue o mapa REST do épico, o escopo por frame está correto e o CI está verde. Faltam dois ajustes.

## Bloqueantes

### 1. O PATCH não volta `hierarchy_depth` para "todos os níveis"
`UpdateStepRestriction.php:141` descarta `hierarchy_depth` quando o valor é `null`. Só que `null` é um valor válido nesse campo: significa "todos os níveis" na avaliação da restrição.

**Cenário:** uma restrição de filtro com `descendants` tem profundidade 2. O `PATCH {"hierarchy_depth": null}` responde 200, mas a profundidade continua 2. O card pode avançar sem que os níveis abaixo sejam checados. O save antigo do funil grava `null` normalmente.

**Sugestão:** tirar `hierarchy_depth` da lista de campos que ignoram `null`. O mesmo vale para `name`, que é opcional e hoje não pode ser limpo. Os testes que fixam esse comportamento precisam mudar junto.

### 2. As tools MCP não descrevem o formato do filtro
O card pede "o formato do filtro descrito na tool". Em `HasStepRestrictionWriteSchema.php`, `filter_objects` é uma lista de objetos sem propriedades. A descrição cita só o nome das chaves, sem os campos e operadores válidos.

**Cenário:** o agente envia `operator: "="` e recebe 422, sem ter como saber o valor certo pela tool.

**Sugestão:** reaproveitar o trait `DescribesQueryingFilters`, já usado em outras tools.

## Não bloqueantes
- Um PATCH com alvo de outro tipo (por exemplo, `target_tag_id` numa restrição de etapa, sem `restriction_type`) responde 200 e não muda nada. O ideal é recusar.
- Nos FormRequests, a validação roda antes da checagem de frame e de permissão. Um payload inválido em funil de outro frame responde 422 em vez de 404.
- No merge com #747 e #751 haverá conflito no `StepRestrictionResource`. Mantenha a versão deste PR, que inclui `target_saved_filter`.

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## olie-ai/olie-fronts#836

- title: DOP-1139 [Config IA] 1.5 Restrições de etapa
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DOP-1139-step-restrictions`
- url: https://github.com/olie-ai/olie-fronts/pull/836
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
