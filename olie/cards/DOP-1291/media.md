# Media — DOP-1291

_filter=default · 33 items_

## 01a29ef0-3403-7235-b06e-2f23a31ed524

- at: `2026-12-22T18:07:51.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a29b02-2156-716e-88f4-d8d28dfcb5ef

- at: `2026-12-21T23:48:57.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

.

## 01a29b02-0ea1-72da-9e1c-c842c4eb7ec1

- at: `2026-12-21T23:48:53.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a29b02-0465-71ec-95e3-474d7be762c2

- at: `2026-12-21T23:48:50.000000Z`
- by: —
- type: `1`

[[olie-fronts](https://github.com/olie-ai/olie-fronts)] [DOP-1291: olie-fronts handoff](https://github.com/olie-ai/olie-fronts/pull/858) recebeu uma revisão 

## Validação (head d7726010): precisa de correção

Não achei campo do save antigo sem chamada própria, fora os itens abaixo. Os pontos de back estão no review do api-main#801. `FSR` = `funnelSaveRest.ts`.

### Bloqueantes

**1. O save deixou de ser atômico, e um erro descarta o que o usuário editou**
- Um clique em Salvar virou várias chamadas em sequência, sem rollback. Se uma falha no meio, as anteriores ficam gravadas.
- No erro, `reloadFunnelAfterPartialSave` (`ProjectFunnelForm.vue`) recarrega o funil do servidor e apaga tudo o que não foi gravado, mesmo quando a primeira chamada já falhou. Antes o formulário ficava intacto.
- Correção: o caminho mais seguro é um endpoint transacional único. No mínimo: manter o rascunho na tela, guardar os ids já criados e avisar que o save foi parcial.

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
- Cabeçalho, etapas, acesso e modelos são enviados sempre, mesmo sem mudança. Enviar só o que mudou reduz o risco dos itens 1 e 3.
- Automação nova acima do limite do plano fica inativa sem aviso, porque `objects_above_limit` é descartado.
- No alerta de limite, o botão "redirecionar" não faz nada.

## 01a29b02-0201-71fb-983a-ebc3cb8c89b0

- at: `2026-12-21T23:48:49.000000Z`
- by: —
- type: `1`

Campo <b>Revisor</b> alterada de <s>vazio</s> para <b>Guilherme Henrique da Silva</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a29b01-facb-736f-a0dc-810a864b3bb7

- at: `2026-12-21T23:48:47.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] [DOP-1291: api-main handoff](https://github.com/olie-ai/api-main/pull/801) recebeu uma revisão 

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
- Correção: a criação completa precisa ser autorizada por `create`.

**6. Assistente sem destino de resultado**
- `StoreStepAssistant` e `UpdateStepAssistant` recusam o que o save antigo aceitava. Editar o prompt de um assistente legado nessa situação falha.
- Correção: não travar edição de legado que não mexe no destino. Para item novo, validar no modal do front.

## 01a29af3-468a-737d-a87c-8c5c3cfea233

- at: `2026-12-21T23:32:44.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a29af3-4562-71bc-a410-27a3c0aa2c17

- at: `2026-12-21T23:32:44.000000Z`
- by: —
- type: `1`

Marcado o checklist <b>Pull Request criado</b> da etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a29af3-42c0-71dd-8a8d-8a109f00947f

- at: `2026-12-21T23:32:43.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — Implementation

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a (worktree sujo até Finalize; branch `feature/DOP-1291-funnel-config-rest-routes`) |
| e2e | n/a — Playwright pulado a pedido (gate Tests com `finalize-skip-gates`; Vitest unit ok) |
| tsc | ok |
| lint | ok |
| contraste | ok claro+escuro — banner de total zero no wizard de contratação |
| feedback | loading+erro API ok — sem etapas e limite 402 via Swal |
| comportamento | aceite+overlay+clicável ok — save REST na tela de configuração de funil |

**Arquivos mexidos mas não convertidos para TypeScript**
| arquivo | motivo |
| --- | --- |
| `packages/management/src/modules/funnel/services/FunnelServices.js` | fachada legada ainda consumida por telas JS; clientes REST novos já em `.ts` |
| `packages/ui/src/utils/helper.js` | util compartilhado do design system; só ajuste de `objectLimitsAlert` (titleKey) |

**Back**
diff: 5affcf3c..74db51df (+ worktree sujo até Finalize; sem Pint nesta passada)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | ok |
| mutation | pass (19 skip_sha); meta 1 pp: sim |
| coverage | pass (2 medidos + skip_sha); meta 1 pp: sim |
| all test | Pest api-main pass (reuso na árvore); fronts lint/ts-check pass |

A tela de configuração de funil grava por REST aninhado (`project-funnels` + steps/tags/checklists/attachments/assistants/restrictions/blockings). Rotas antigas de save em lote ficam fora do caminho do front. Toast de “adicione pelo menos uma etapa” e alerta de limite de objeto cobertos no fluxo local. Playwright completo ficou de fora deste handoff (OOS / fixture OS-575 ausente neste frame).

## 01a29af3-405f-72b3-a2fb-a2f103a5bc82

- at: `2026-12-21T23:32:42.000000Z`
- by: —
- type: `1`

Campo <b>Adicione informações sobre o que precisa ser atualizado</b> alterada de <s>vazio</s> para <b>Documentar as rotas REST de configuração de funil no management (`project-funnels` e nested: steps, tags, statuses, checklists, attachments, assistants, restrictions, blockings, reorder/archive/restore) e marcar as rotas legadas de save/get em lote como obsoletas na coleção Postman.</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a29af3-4051-72ec-a76b-fa38084f2b3f

- at: `2026-12-21T23:32:42.000000Z`
- by: —
- type: `1`

Campo <b>Precisa atualizar a documentação do api-main no Postman?</b> alterada de <s>vazio</s> para <b>Sim</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a29af3-36bd-73c0-bb95-cc6e8316bfa9

- at: `2026-12-21T23:32:40.000000Z`
- by: —
- type: `1`

[develop ⬅ feature/DOP-1291-funnel-config-rest-routes] [DOP-1291: olie-fronts handoff](https://github.com/olie-ai/olie-fronts/pull/858) foi aberto no GitHub pelo usuário [@fabriciogferreira](https://github.com/fabriciogferreira) no repositório [olie-fronts](https://github.com/olie-ai/olie-fronts)


Conteúdo: Card `DOP-1291`.

Handoff for `olie-fronts` (`feature/DOP-1291-funnel-config-rest-routes` → `develop`).

## 01a29af3-360a-7399-9a39-0d0821c96433

- at: `2026-12-21T23:32:40.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/801 |</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/801 |
| olie-fronts | https://github.com/olie-ai/olie-fronts/pull/858 |</b>. Ação de: Aplicação n8n olietech

## 01a29af3-121d-726b-b8b2-868380fad379

- at: `2026-12-21T23:32:30.000000Z`
- by: —
- type: `1`

[develop ⬅ feature/DOP-1291-funnel-config-rest-routes] [DOP-1291: api-main handoff](https://github.com/olie-ai/api-main/pull/801) foi aberto no GitHub pelo usuário [@fabriciogferreira](https://github.com/fabriciogferreira) no repositório [api-main](https://github.com/olie-ai/api-main)


Conteúdo: Card `DOP-1291`.

Handoff for `api-main` (`feature/DOP-1291-funnel-config-rest-routes` → `develop`).

## 01a29af3-1173-7241-b1e4-d18b8abec37f

- at: `2026-12-21T23:32:30.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>vazio</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/801 |</b>. Ação de: Aplicação n8n olietech

## 01a298fc-01e5-7287-8b60-eae1f4e0198c

- at: `2026-12-21T14:23:02.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 79</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a28898-3c98-70b5-b5b3-fd8ae4b607cd

- at: `2026-12-18T10:00:08.000000Z`
- by: —
- type: `1`

<u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>, este item precisa de atenção pois resta 1 dia para finalizar o sprint atual.

## 01a27994-8e15-7160-8401-f2b836bef8c9

- at: `2026-12-15T12:01:48.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a27472-f27f-70dc-9e42-e78d875b84f4

- at: `2026-12-14T12:06:59.000000Z`
- by: —
- type: `1`

Campo <b>Branch</b> alterada de <s>vazio</s> para <b>feature/DOP-1291-funnel-config-rest-routes</b>. Ação de: Sistema

## 01a27472-f1e4-7033-a993-63a347e0e6a1

- at: `2026-12-14T12:06:59.000000Z`
- by: —
- type: `1`

[Gerador de branch] feature/DOP-1291-funnel-config-rest-routes

## 01a27472-d746-7348-8164-3081c1901722

- at: `2026-12-14T12:06:52.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 78</b>. Ação de: Sistema. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a27472-d4e6-7222-8117-9ee36e14e32a

- at: `2026-12-14T12:06:52.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: Sistema. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a27472-d19b-71c9-af80-3d8d1f3e7dbb

- at: `2026-12-14T12:06:51.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a27472-ccce-715d-81b0-e5789a2c2e48

- at: `2026-12-14T12:06:50.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>5</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a237c7-9abe-7037-bb38-e67fdae97132

- at: `2026-12-02T17:22:37.000000Z`
- by: Vinicius Cruz
- type: `1`

O formulário sobre a refatoração foi atualizado!<br>

## 01a23390-e455-7228-97c9-c9c49d16eeea

- at: `2026-12-01T21:44:23.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a20f25-c278-7100-8955-e996902705ed

- at: `2026-11-24T20:01:02.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

O formulário sobre a refatoração foi atualizado!<br>

## 01a20f25-9ad2-72e7-9174-a4a96eb24fc9

- at: `2026-11-24T20:00:52.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

Documentação no Caderno: "Página principal" e "Detalhes técnicos". Filho do épico DOP-1134.

## 01a20f25-0d43-70d8-b2b4-9020437992fa

- at: `2026-11-24T20:00:16.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20f25-0ccb-71f7-a852-ab0c88fe3737

- at: `2026-11-24T20:00:16.000000Z`
- by: —
- type: `1`

Projeto pai <b>Configuração de funis reorganizada por partes no padrão REST (base para agentes de IA)</b> vinculado. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20f24-fa4c-71d1-9a67-4b76984f1285

- at: `2026-11-24T20:00:11.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

Este item foi marcado como refatoração, a documentação já está disponível na guia Formulários para preencher.&nbsp;

## 01a20f24-f9c7-711b-ad0e-a6b5ec21f48b

- at: `2026-11-24T20:00:11.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Ref</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20f24-f8af-7146-a77d-68aa3ff273b4

- at: `2026-11-24T20:00:10.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>
