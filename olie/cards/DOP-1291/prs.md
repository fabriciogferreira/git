# PRs do card

_Dumped at 2026-12-26T14:40:55-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/olie-fronts#858

- title: DOP-1291: olie-fronts handoff
- state: `OPEN`
- reviewDecision: `CHANGES_REQUESTED`
- branch: `feature/DOP-1291-funnel-config-rest-routes`
- url: https://github.com/olie-ai/olie-fronts/pull/858
- mergeable: `MERGEABLE`
- mergeStateStatus: `BLOCKED`

### Checks

- **Lint** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/50926080284/job/157206449361

- **Lint commit messages** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/50926080284/job/157206449933

### Reviews

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-12-21T23:48:46Z · review `6450572960`
- local: `resolvido` — F1-F6 e NB1/NB2 fechados no save REST, modal de restrição/assistente (legado sem destino segue editável) e alertas de limite.

## Validação (head d7726010): precisa de correção

Não achei campo do save antigo sem chamada própria, fora os itens abaixo. Os pontos de back estão no review do api-main#801. `FSR` = `funnelSaveRest.ts`.

### Bloqueantes

**1. Se uma chamada falha, a tela perde o que o usuário editou**
- Salvar em partes é o objetivo do épico, então parte do funil pode gravar e parte não. O problema é como a tela trata isso.
- No erro, `reloadFunnelAfterPartialSave` (`ProjectFunnelForm.vue`) recarrega o funil do servidor e apaga tudo o que não foi gravado, mesmo quando a primeira chamada já falhou.
- Correção, mantendo as rotas REST:
  - enviar só o que mudou. Hoje cabeçalho, etapas, acesso e modelos vão sempre;
  - manter na tela o que não foi gravado;
  - guardar os ids já criados, para que salvar de novo continue de onde parou, sem duplicar;
  - dizer qual item falhou e o motivo.

**2. Não dá para remover o formulário da etapa nem do funil**
- Escolher "sem formulário" deixa `form = undefined`, e `form?.id ?? form_id` (`funnelHeaderPayload` e `scalarStepPayload`) reenvia o id antigo. A tela mostra sucesso e nada muda.
- Correção: enviar `null` quando o formulário foi removido. `business_area` usa o mesmo padrão, conferir junto.

**3. A ordem das chamadas quebra saves que funcionavam**
- Remover a etapa "X" e criar outra "X" dá 422, porque a criação vem antes da exclusão. Trocar os nomes de duas etapas também falha.
- Remover uma restrição e a etiqueta ou status que ela usa, no mesmo save, dá "em uso", porque as etiquetas são processadas antes das restrições.
- Etiqueta e status têm o mesmo problema ao trocar um item por outro igual.
- Correção: remover restrições primeiro, depois exclusões e renomeações, e só então criar.

**4. Tela permite remover todas as etapas na edição**
- O front envia `allow_last=1` em toda exclusão de etapa, e a checagem de "ao menos uma etapa" só vale para funil novo.
- Correção: tirar `allow_last` e validar também na edição.

**5. Restrição com alvo em outro funil**
- O modal (`computedFunnels` em `StepRestrictionModal.vue`) oferece etapas, etiquetas e status de outros funis, e o REST recusa com 422.
- Correção: oferecer só alvos do próprio funil e não travar restrição legada que não mudou.

**6. Modal de assistente aceita salvar sem destino de resultado**
- Dentro do editor do funil, o aviso é pulado (`!props.explicitStep`), e o erro só aparece no save do funil inteiro.
- Correção: validar também nesse caso.

### Não bloqueantes
- Automação nova acima do limite do plano fica inativa sem aviso, porque `objects_above_limit` é descartado.
- No alerta de limite, o botão "redirecionar" não faz nada.

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## olie-ai/api-main#801

- title: DOP-1291: api-main handoff
- state: `OPEN`
- reviewDecision: `CHANGES_REQUESTED`
- branch: `feature/DOP-1291-funnel-config-rest-routes`
- url: https://github.com/olie-ai/api-main/pull/801
- mergeable: `MERGEABLE`
- mergeStateStatus: `BLOCKED`

### Checks

- **lint-commits** · workflow `Conventional Commits` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50926052760/job/157206357249

- **tests (shard 1/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50926052839/job/157206357644

- **tests (shard 2/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50926052839/job/157206357548

- **tests (shard 3/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50926052839/job/157206357392

- **tests (shard 4/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50926052839/job/157206357416

- **run-phpstan** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50926052839/job/157206357056

- **complete-tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50926052839/job/157211073467

- **security/snyk (guilherme22001)** · workflow `—` · status `SUCCESS` · conclusion `SUCCESS`
  - url: https://app.snyk.io/org/guilherme22001/pr-checks/cc4b7ea6-4c05-4eee-b884-b4d4dc2c0392

### Reviews

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-12-21T23:48:43Z · review `6450572468`
- local: `resolvido` — Tip DOP-1140 ingerido; allow_last removido; bloqueio no mesmo funil; unicidade só se o nome muda; automação respeita active; criador recebe view/edit; assistente legado sem destino edita.

## Validação (head 90521665): precisa de correção

Reorder, archive e restore estão corretos em frame, transação e lock, e as rotas antigas seguem ativas e marcadas como obsoletas. Os pontos do front estão no review do olie-fronts#858.

**Antes de tudo:** esta branch saiu do DOP-1140 antes da última correção dele. Mergear o #789 primeiro, atualizar esta branch e rodar o CI de novo. Há conflito em `SaveProjectFunnelConfigurationCoverageTest.php`: manter os testes dos dois lados.

### Bloqueantes

**1. `allow_last` permite deixar o funil sem etapas**
- Onde: `DeleteFunnelStep.php` (`$stepsInFunnel === 1 && ! $allowLast`) e `ProjectFunnelStepController.php:89`.
- A regra definida em 26/11 é que o funil tem sempre ao menos 1 etapa, e apagar a última devolve 422 `funnel_last_step_delete_blocked`. Com `?allow_last=1`, qualquer cliente REST que edita o funil contorna a regra.
- Correção: remover o parâmetro do service, do controller, do front e dos testes. Ajustar o passo 3 de "Como validar em produção".

**2. REST e MCP passam a aceitar bloqueio para etapa de outro funil**
- Onde: `StoreFunnelStepBlocking::execute`. O filtro trocou "mesmo funil" por "mesmo frame", e dois testes de recusa em `FunnelStepBlockingCrudTest` foram invertidos.
- O #789 passou a recusar exatamente isso no save antigo. Com os dois mergeados, a mesma operação dá 422 em um caminho e 200 no outro, e o git não acusa conflito nesse arquivo.
- Correção: voltar a regra do mesmo funil e os testes. O bloqueio legado que já existe pode continuar.

**3. Etapa legada com nome repetido volta a travar o save**
- Onde: `UpdateFunnelStep::execute` valida unicidade sempre que `name` vem no payload, e o front manda `name` em todas as etapas.
- Cenário: funil antigo com "Contato" e "contato". Mudar só a descrição dá 422, com o cabeçalho já gravado.
- Correção: validar só quando o nome mudou, com teste via PATCH.

**4. Automação criada como inativa entra ativa**
- Onde: `AutomationController::store` ignora `active` e sempre tenta ativar. O save antigo respeitava o valor enviado, e a tela agora usa esta rota.
- Correção: respeitar `active` e usar `true` só quando ele não vier.

**5. Quem só tem permissão de criar funil não conclui a criação**
- O `POST /project-funnels` passa, mas as chamadas seguintes exigem `update` no funil (`UpdateFunnelStepRequest`) e devolvem 403. O funil fica criado pela metade. O save antigo exigia só `create`.
- Correção: quem cria o funil precisa conseguir gravar as partes dele pelas próprias rotas REST, sem voltar para um request único.

**6. Assistente sem destino de resultado**
- `StoreStepAssistant` e `UpdateStepAssistant` recusam o que o save antigo aceitava. Editar o prompt de um assistente legado nessa situação falha.
- Correção: não travar edição de legado que não mexe no destino. Para item novo, validar no modal do front.

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
