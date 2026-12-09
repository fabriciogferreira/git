# PRs do card

_Dumped at 2026-12-09T16:18:23-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/api-main#751

- title: DOP-1137 [Config IA] 1.3 Etapas: criar, editar, reordenar e excluir com segurança
- state: `OPEN`
- reviewDecision: `CHANGES_REQUESTED`
- branch: `feature/DOP-1137-manage-steps`
- url: https://github.com/olie-ai/api-main/pull/751
- mergeable: `MERGEABLE`
- mergeStateStatus: `BLOCKED`

### Reviews

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-11-26T16:05:46Z · review `6077248051`
- local: `aberto`

A entrega está boa. Os requisitos estão atendidos, o escopo por frame e as permissões estão corretos e o CI está verde. Voltando para correção por causa de dois efeitos do DELETE e de um erro 500. Talvez esses casos não estivessem mapeados no card, mas já vamos corrigir agora.

## Bloqueantes

### 1. Excluir etapa encerra as metas dela sem avisar
`FunnelStepObserver::deleted` chama `CompleteGoalsOnFunnelStepDelete`. Esse service marca como `COMPLETED` toda `Goal` da etapa e zera o `funnel_step_id`. `DeleteFunnelStep::collectImpediments` não verifica metas.

**Cenário:** uma etapa sem cards, mas com meta ativa. O `DELETE` sem `force` passa e a meta é encerrada sem que ninguém saiba.

**Por que bloqueia:** o card promete excluir "com segurança, sem apagar nada por acidente". Encerrar meta é um efeito colateral sobre dado do cliente.

**Sugestão:** contar as metas ativas da etapa como impedimento (`goals`, com ids). Com `force`, manter o comportamento atual. Adicionar teste para os dois caminhos.

### 2. O DELETE permite excluir a última etapa do funil
Nada impede excluir a única etapa. O save antigo nunca chega nesse estado, porque exige `steps` `required|array`. Com o funil sem etapas, vincular qualquer projeto falha com `project_funnel_has_no_steps` (`ToggleProjectFunnelLink.php:137`).

**Cenário:** um funil tem 1 etapa e o agente ou a API a exclui. O funil fica inutilizável para vincular projetos.

**Sugestão:** recusar a exclusão da última etapa com uma exceção própria, inclusive com `force`. Adicionar teste.

### 3. `sort_config` sem `arguments` causa erro 500
`StoreFunnelStepRequest.php:241` aceita `sort_config` sem `arguments`. Já `ProjectStepOrderUpdate.php:42` lê `$funnelStep->sort_config['arguments']` sem valor padrão.

- No PATCH, o erro acontece na hora.
- No POST, a etapa é gravada e o erro aparece depois, em todo `LinkProjectToFunnelStep` para essa etapa (`LinkProjectToFunnelStep.php:161`). Ou seja, mover qualquer card para ela dá 500.

**Sugestão:** exigir `arguments` (ou aplicar um padrão) e validar `sort_config.field` contra os campos aceitos pelo `ProjectQuerying` na escrita. Hoje um `field` inválido também é aceito no POST e só falha ao mover projeto (`SorterTrait.php:42`).

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-12-04T11:49:23Z · review `6188398669`
- local: `aberto`

Os 3 pontos da revisão anterior foram tratados: metas viraram impedimento, a última etapa não pode ser excluída e o `sort_config` sem `arguments` é recusado. Faltam dois ajustes e um cuidado com a ordem de merge.

## Bloqueantes

### 1. Criar funil com etapa inválida consome a cota do plano
`StoreProjectFunnel.php:97-100` salva o funil e só depois valida cada etapa no `StoreFunnelStep`. O `save()` dispara o `ProjectFunnelUsageObserver::creating`, que soma 1 no contador de uso. Esse contador fica no cache, então o rollback do banco não o desfaz.

**Cenário:** o plano permite 5 funis e o cliente tem 4. Ele envia uma etapa com `sort_config` sem `arguments` pelo MCP e recebe 422. Corrige, tenta de novo e recebe 402 de limite atingido, mesmo com 4 funis.

**Sugestão:** validar todas as etapas antes do `save()` do funil, ou devolver a cota quando a transação falhar. O teste de rollback deve conferir também o contador de uso.

### 2. `sort_config` aceita `arguments: []` em campos que exigem argumento
`FunnelStepSortConfigRules.php:43` só exige que `arguments` seja um array. Campos como `answer_pool` precisam do id da pergunta e lançam `ValidationException` quando ele não vem.

**Cenário:** um POST de etapa com `{"field": "answer_pool", "direction": "asc", "arguments": []}` é gravado. Depois, mover um card para essa etapa responde 422, mas o card já foi movido, porque a ordenação roda depois da transação (`LinkProjectToFunnelStep`).

**Sugestão:** exigir os argumentos dos campos que dependem deles, já na escrita da etapa. Adicionar teste.

## Ordem de merge
Este PR contém commits do #747 (DOP-1136) até `c51c264d`, sem as correções feitas depois. O #747 precisa entrar em `develop` primeiro. Em seguida, atualize esta branch. Há conflito em 3 arquivos de teste, e os testes do #747 que criam funil sem `steps` vão precisar de ajuste.

## Não bloqueante
- Dois DELETE simultâneos pelo MCP podem deixar o funil sem etapas. O `DeleteFunnelStepTool` abre a transação e lê dados antes do lock, então a contagem de etapas pode usar um snapshot antigo.

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## olie-ai/olie-fronts#826

- title: DOP-1137 [Config IA] 1.3 Etapas: criar, editar, reordenar e excluir com segurança
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DOP-1137-manage-steps`
- url: https://github.com/olie-ai/olie-fronts/pull/826
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
