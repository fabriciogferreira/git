# PRs do card

_Dumped at 2026-12-02T21:27:03-03:00 · 1 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/api-main#747

- title: DOP-1136 Funnel create, edit, archive, restore and reorder via HTTP and MCP
- state: `OPEN`
- reviewDecision: `CHANGES_REQUESTED`
- branch: `feature/DOP-1136-funnel-management`
- url: https://github.com/olie-ai/api-main/pull/747

### Reviews

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-11-30T11:40:52Z · review `6111504692`
- local: `aberto`

Os pedidos das rodadas anteriores foram atendidos: paginação no index, Resources no show, 404 entre frames nas rotas REST e `null` nas tools MCP. O CI está verde e não há vazamento entre frames. Volta para correção por um único ponto.

## Bloqueante

### `GET /project-funnels/{funnel}` dá 500 fora de produção

`GetProjectFunnelConfiguration` carrega algumas relações só com parte das colunas:

- `steps.step_forward:name,id,project_funnel_id`
- `steps.step_backward:name,id,project_funnel_id`
- `steps.form:id,title`
- `form:id,title`

Agora o PR serializa essas relações com `FunnelStepResource::make()` (`FunnelStepResource.php:53-55`) e `FormResource::make()`. Esses Resources leem colunas que não foram carregadas: `sensation_amount`, `order`, `frame_id`, `created_at` etc.

O `AppServiceProvider:71` liga `preventAccessingMissingAttributes` fora de produção e fora de testing. Por isso:

- **Local e staging:** qualquer funil com etapa encadeada (`step_forward_id`/`step_backward_id`) ou com etapa ligada a formulário dá `MissingAttributeException`, ou seja, 500.
- **Produção:** não quebra, mas `step_forward`, `step_backward` e `form` saem com campos `null` que não são nulos de verdade. O contrato fica errado.
- **Suíte:** não pega o problema. A proteção fica desligada em testing, e o teste do show (`GetProjectFunnelTest.php`) não cria etapa encadeada nem etapa com form.

**Sugestão:** carregar essas relações com as colunas que o Resource usa, ou usar uma representação enxuta (id, name) para `step_forward`, `step_backward` e `form`. Adicionar um teste do show com etapas encadeadas e etapa com formulário que confira os campos dessas relações.

## Sobre `steps[]` no POST

A regra de que o funil nasce com pelo menos 1 etapa entra no DOP-1137 (#751), que já é montado em cima deste PR. Não é cobrada aqui.

## Não bloqueantes (para registrar)

- **Restore de funil ativo:** `RestoreProjectFunnel` não confere `trashed()`. `restore()` dispara o observer de uso, que incrementa a contagem e pode dar 402, mas a tool se declara `#[IsIdempotent]`. Sugestão: `if (! $projectFunnel->trashed()) return $projectFunnel;`.
- **Index REST:** `GetProjectFunnel::viewableFunnelIds` só reconhece `project_funnels.view.{id}`. Quem tem `project_funnels.view` (wildcard) passa na Policy, mas recebe a lista vazia.
- **`project_term`:** a validação é só `array`. O legado validava `key` contra o enum e `NotHtml` em singular e plural.
- **Show:** o `authorize('view')` roda depois de montar a configuração inteira. Pode vir logo depois do `checkFrameId`.
- **Descrição do PR:** está em inglês e termina com "Made with Cursor". A convenção é pt-BR, sem atribuição de ferramenta.

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
