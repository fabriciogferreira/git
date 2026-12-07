# Media — DOP-1138

_filter=default · 45 items_

## 01a25083-d73a-71b7-a900-124d6dacce15

- at: `2026-12-07T12:39:07.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a2507a-058d-731c-8809-41510614d2dc

- at: `2026-12-07T12:28:23.000000Z`
- by: —
- type: `1`

⚠ <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>: o card saiu de **QA/CR** e voltou para **Corrigir** automaticamente, porque a action [Tests](https://github.com/olie-ai/api-main/actions/runs/47818651913) **falhou** no PR [feat(funnel): status, etiquetas e bloqueios por etapa (DOP-1138)](https://github.com/olie-ai/api-main/pull/759) do **api-main**. Corrija e devolva o card para QA/CR.

## 01a2507a-04cf-73f2-b590-8a6ffd7a5e72

- at: `2026-12-07T12:28:23.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: Aplicação n8n olietech

## 01a2505b-daeb-7132-9f01-d950358507c4

- at: `2026-12-07T11:55:26.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 78</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a2407f-3848-70e0-94c8-b32da4fc284f

- at: `2026-12-04T10:00:09.000000Z`
- by: —
- type: `1`

<u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>, este item precisa de atenção pois resta 1 dia para finalizar o sprint atual.

## 01a23d0e-a4df-7134-aaf7-80d601b4ce99

- at: `2026-12-03T17:58:19.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a23d0e-9d2f-7074-881e-c9a965004ca5

- at: `2026-12-03T17:58:17.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a23c78-e88a-71d8-8cf2-f1c548847e8e

- at: `2026-12-03T15:14:46.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 2º Correção

**Back**
diff: 1f77cfff..49cb868f (alterações desta correção ainda não commitadas)

| check | resultado |
| --- | --- |
| pint | ok |
| phpstan | n/a |
| mutation | não medido nesta passada (manager) |
| coverage | não medido nesta passada (manager) |
| all test | 1250 passed / 1252 total (escopo: funil, MCP e trava de etapa; 2 falhas em GetFormToolTest que já existem no branch sem a correção) |

## 01a23c0e-8b1f-7210-b555-f0461edd8988

- at: `2026-12-03T13:18:35.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a23c0e-73ec-71ae-838d-4c175ba37ea7

- at: `2026-12-03T13:18:29.000000Z`
- by: Vinicius Cruz
- type: `1`

### Bloqueantes

1. Maturidade: faltam testes de funil e frame alheios nas escritas.
    - Hoje só o`GET`é testado (`FunnelTagCrudTest.php:178-203`,`FunnelStatusCrudTest.php:185-210`).
        - `PATCH`,`DELETE`e`POST …/restore`de tag e status nunca recebem um item de outro funil nem um funil de outro frame.
        - `RestoreFunnelTag`e`RestoreFunnelStatus`dependem só do`where('project_funnel_id')`do service. Tirando esse filtro, nenhum teste falha, e seria possível restaurar a tag apagada de outro tenant.
        - Os bloqueios também só testam`GET`com funil de outro frame (`FunnelStepBlockingCrudTest.php:154`).`POST`e`DELETE`não são testados.
        - Corrigir:para tag e status, testar`PATCH`,`DELETE`e restore com item de outro funil (404) e com funil de outro frame (404), por HTTP e por chamada direta ao service. Testar o restore no MCP com id alheio. Nos bloqueios, testar`POST`e`DELETE`com funil de outro frame. Em todos, confirmar que o registro alheio não foi alterado nem restaurado.
2. Maturidade: o ramo`withTrashed()`da unicidade não tem teste.
    - `StoreFunnelTag`/`UpdateFunnelTag`(e os de status) consultam registros apagados porque o índice único os conta.
        - Nenhum teste cria ou edita colidindo com um item apagado. Tirando o`withTrashed()`, a API devolveria 500 em vez de 422 e os testes seguiriam verdes.
        - Corrigir:apagar uma tag e um status, tentar criar e editar com o mesmo nome e cor, e esperar 422`validation_errors`.
3. Requisitos/Integridade: o restore perde os bloqueios.
    - O card pede "remoção que pode ser recuperada". Hoje`DeleteFunnelTag`e`DeleteFunnelStatus`apagam os bloqueios de vez (`->funnel_step_blockings()->delete()`).
        - Na`develop`, apagar e restaurar uma tag mantinha o bloqueio. Aqui a tag volta menos restritiva, sem aviso.
        - Corrigir:não apagar os bloqueios no soft delete. A trava de etapa só considera tags e status não apagados (`LinkProjectToFunnelStep::CheckStepBlockings`), então manter os bloqueios não muda o comportamento. Trocar os testes que hoje esperam o bloqueio removido (`FunnelTagCrudTest.php:~97-110`,`FunnelStatusCrudTest.php:~101-121`) e atualizar as descrições das tools de delete e restore.

### Observações

- O erro ao recriar o mesmo nome e cor de um item apagado diz só "já existe". Convém dizer que o item foi apagado e pode ser restaurado. O 422 em si já existia (índice único + legado).
- `hex_color`aceita também`#RGBA`e`#RRGGBBAA`, mas as tools descrevem só`#RGB`e`#RRGGBB`.
- `CreateFunnelStepBlockingTool`aceita`funnel_tag_id`e`funnel_status_id`juntos e usa só a tag. Rejeitar quando vierem os dois.
- `automation_bypass: null`dá 422 no HTTP (`StoreFunnelStepBlockingRequest.php`), enquanto o legado aceita`nullable`.
- `it('keeps mutation scoped production classes imported')`só confere`toBeString()`em nome de classe, então não prova nada.

## 01a2377b-1a67-7088-a5be-5dfb1dd5fc06

- at: `2026-12-02T15:59:04.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a23770-d003-71c3-a903-735fb929ed47

- at: `2026-12-02T15:47:49.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a232a2-8e3e-70cb-928d-047e2e570bb1

- at: `2026-12-01T17:24:03.000000Z`
- by: —
- type: `1`

⚠ <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>: o card saiu de **QA/CR** e voltou para **Corrigir** automaticamente, porque o PR [feat(funnel): status, etiquetas e bloqueios por etapa (DOP-1138)](https://github.com/olie-ai/api-main/pull/759) do **api-main** está com **conflito** com a `develop`. Resolva o conflito e devolva o card para QA/CR.

## 01a232a2-8d1f-70f9-92d1-9376e911d11c

- at: `2026-12-01T17:24:03.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: Aplicação n8n olietech

## 01a2328f-3b3c-70b6-99f3-a5dd3cb358f6

- at: `2026-12-01T17:02:57.000000Z`
- by: —
- type: `1`

Desmarcado o checklist <b>Pull Request criado</b> da etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a2328f-38e8-72df-aa20-3c85d0e2c484

- at: `2026-12-01T17:02:56.000000Z`
- by: —
- type: `1`

Campo <b>Adicione informações sobre o que precisa ser atualizado</b> alterada de <s>vazio</s> para <b>## Novas rotas REST aninhadas em `project-funnels/{project_funnel}` (management)

Prefixo: `/api/management/project-funnels/{project_funnel}`

### Etiquetas (funnel tags)
- `GET /tags` — listar
- `POST /tags` — criar (`name`, `color` hex)
- `GET /tags/{funnel_tag}` — detalhe
- `PATCH /tags/{funnel_tag}` — atualização parcial
- `DELETE /tags/{funnel_tag}` — soft-delete (bloqueado se em uso: projetos, step restrictions, automações); remove `FunnelStepBlocking` próprios no sucesso
- `POST /tags/{funnel_tag_id}/restore` — restaurar soft-deleted

### Status (funnel statuses)
- `GET /statuses` — listar
- `POST /statuses` — criar (`name`, `color` hex, `is_conclusive`)
- `GET /statuses/{funnel_status}` — detalhe
- `PATCH /statuses/{funnel_status}` — atualização parcial
- `DELETE /statuses/{funnel_status}` — soft-delete (mesma regra de uso)
- `POST /statuses/{funnel_status_id}/restore` — restaurar

### Bloqueios por etapa (step-blockings)
- `GET|POST /tags/{funnel_tag}/step-blockings`
- `DELETE /tags/{funnel_tag}/step-blockings/{funnel_step_blocking}` (hard delete)
- `GET|POST /statuses/{funnel_status}/step-blockings`
- `DELETE /statuses/{funnel_status}/step-blockings/{funnel_step_blocking}` (hard delete)

Body de create blocking: `funnel_step_id` (mesmo funil), `automation_bypass` opcional.

### Notas
- Param de rota de tag é `{funnel_tag}` (não `{tag}` — binding global de `Tag`).
- Sem rotas de reorder (sem coluna `order`).
- Permissões: reutiliza `project_funnels.view*` / `project_funnels.edit.{id}`.
- MCP: tools equivalentes registrados no `ManagementServer` (mesmos services).</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a2328d-9692-7332-91b1-3670f81c0464

- at: `2026-12-01T17:01:09.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a2328d-9545-722f-a517-fbe1bf804e78

- at: `2026-12-01T17:01:09.000000Z`
- by: —
- type: `1`

Marcado o checklist <b>Pull Request criado</b> da etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a231ab-d7f5-70fc-addd-b6ab366ee86a

- at: `2026-12-01T12:54:35.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 1º Correção

**Back**
diff: 3c705d2b..HEAD (correção MCP; sem Pint no diff de %)
| check | resultado |
| --- | --- |
| pint | ok |
| phpstan | n/a |
| mutation | n/a |
| coverage | n/a |
| all test | 15 passed / FunnelTagStatusBlockingToolsTest |

## 01a231a0-6a77-72e8-b36e-93216ac18293

- at: `2026-12-01T12:42:06.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a22c6c-5e31-731d-b89e-4cf8ec982dcd

- at: `2026-11-30T12:27:09.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a22c6c-3b98-731b-9143-c75a374cbbed

- at: `2026-11-30T12:27:00.000000Z`
- by: Vinicius Cruz
- type: `1`

### Bloqueantes

1. Maturidade (MCP — null em opcional)—`EditFunnelTagTool.php:31-34`+`:58-63`,`EditFunnelStatusTool.php:31-35`+`:59-67`,`CreateFunnelStatusTool.php:63-65`,`CreateFunnelStepBlockingTool.php:65-67`. Schema anuncia`nullable`; tools não usam`HasNullableOptionalArguments`/`KeepsNullOptionalArguments`(padrão de`EditCustomerTool`).`null`cai em`sometimes|required|boolean`→`validation_errors`. Agente preenche opcional com`null`e quebra o fluxo. Sem teste de`null`por campo em`FunnelTagStatusBlockingToolsTest.php`. Corrigir: trait + dropar`null`como “não informado” + testes.
2. Maturidade (MCP — paridade tool↔HTTP)—`FunnelTagStatusBlockingToolsTest.php`(arquivo inteiro). Caderno: mesmas rules/services. Repo já tem`ProjectExecutionToolsParityTest.php`. Aqui não há caso que compare tool e rota no mesmo estado (create/list,`funnel_tag_in_use`, step de outro funil). Corrigir: pelo menos 1–2 testes de paridade (payload feliz + slug de domínio).
3. Maturidade (MCP — permissão)— Tools descrevem`project_funnels.edit.{id}`/ view; HTTP testa 403 (`FunnelTagCrudTest.php:200-209`,`:327-359`). Nenhum caso MCP de permissão recusada em`FunnelTagStatusBlockingToolsTest.php`. Corrigir: revoke da permissão vizinha mantendo a outra + assert do erro na tool.

### Observações

- Soft-delete da tag/status apaga blockings; restore não os traz de volta (1A) — ok se documentado para o agente; vale uma linha na descrição das tools de restore.

## 01a22c6b-98b1-71de-99b0-c56e929b2eb0

- at: `2026-11-30T12:26:18.000000Z`
- by: —
- type: `1`

Campo <b>Revisor</b> alterada de <s>vazio</s> para <b>Vinicius Cruz</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>. Automação: #5625 - QA/CR e Revisão produção: ao iniciar execução, adicionar quem iniciou como Revisor

## 01a22491-cff1-72d7-8482-8628d718c2e3

- at: `2026-11-28T23:51:05.000000Z`
- by: —
- type: `1`

Desmarcado o checklist <b>Pull Request criado</b> da etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a22491-674c-71c2-a17f-9f828a4b3e9d

- at: `2026-11-28T23:50:38.000000Z`
- by: —
- type: `1`

[develop ⬅ feature/DOP-1138-funnel-status-tags-step-blocking] [feat(funnel): status, etiquetas e bloqueios por etapa (DOP-1138)](https://github.com/olie-ai/api-main/pull/759) foi aberto no GitHub pelo usuário [@fabriciogferreira](https://github.com/fabriciogferreira) no repositório [api-main](https://github.com/olie-ai/api-main)


Conteúdo: ## Summary
- CRUD REST aninhado em `project-funnels/{id}` para etiquetas, status e step-blockings (com restore e bloqueio de delete quando em uso).
- Tools MCP equivalentes no ManagementServer.
- Nomes de rota `project-funnels.tags.*` / `project-funnels.statuses.*` para não colidir com `tags.*` global.

## Test plan
- [x] Pest feature/CRUD + MCP + usages
- [x] Coverage / Mutation / Pest full suite no manager
- [ ] Smoke manual: criar/editar/remover tag e status; step-blocking; delete em uso → 422

## 01a22491-66ab-7216-a082-173b7e6e5d20

- at: `2026-11-28T23:50:38.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>vazio</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/759 |</b>. Ação de: Aplicação n8n olietech

## 01a2248f-ac41-73a4-b9a9-1a97acbb9173

- at: `2026-11-28T23:48:45.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a2248f-aae1-7328-b103-42cab6991542

- at: `2026-11-28T23:48:44.000000Z`
- by: —
- type: `1`

Marcado o checklist <b>Pull Request criado</b> da etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a2248f-a9c5-7160-9143-21b794476f5d

- at: `2026-11-28T23:48:44.000000Z`
- by: —
- type: `1`

Campo <b>Precisa atualizar a documentação do api-main no Postman?</b> alterada de <s>vazio</s> para <b>Sim</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a218fd-16e5-7191-9ffb-dfa12ac99035

- at: `2026-11-26T17:52:49.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a20f25-927c-7074-8569-1391533ac24c

- at: `2026-11-24T20:00:50.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

Ajuste de escopo 24/11 (padrão REST do épico DOP-1134) no Caderno, página "Padrão REST (ajuste 24/11)": rotas aninhadas para tags, statuses e bloqueios, incluindo GET de lista e item, e respostas via API Resource.

## 01a20846-ac86-718e-a757-2e8d66f14569

- at: `2026-11-23T11:59:39.000000Z`
- by: —
- type: `1`

Campo <b>Branch</b> alterada de <s>vazio</s> para <b>feature/DOP-1138-funnel-status-tags-step-blocking</b>. Ação de: Sistema

## 01a20846-ac3b-712e-ab3d-40d2bf5c9dc8

- at: `2026-11-23T11:59:39.000000Z`
- by: —
- type: `1`

[Gerador de branch] feature/DOP-1138-funnel-status-tags-step-blocking

## 01a20846-68c1-726f-8dca-93a564f84ddb

- at: `2026-11-23T11:59:21.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 77</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-6892-70f1-90b2-57ac52f2b9b9

- at: `2026-11-23T11:59:21.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-686a-701a-8fd1-060f256a08aa

- at: `2026-11-23T11:59:21.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20846-4bdc-729c-865e-e34c9f144710

- at: `2026-11-23T11:59:14.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>3</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a18cba-c3c6-7133-912a-a8c5231c8fc5

- at: `2026-10-30T12:13:32.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6ad-0056-7119-bbf9-bbc30592a1bb

- at: `2026-09-15T20:05:50.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a7-5524-7254-960b-b9327d0d17a6

- at: `2026-09-15T19:59:39.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-17d2-725e-b90f-25d6d5d931fc

- at: `2026-09-15T19:58:18.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-17ac-7009-b12e-f475cf650fa9

- at: `2026-09-15T19:58:18.000000Z`
- by: —
- type: `1`

Projeto pai <b>Agentes de IA configurando a Olie via MCP: funis e automações</b> vinculado. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-0883-7009-a178-1f054770c5a5

- at: `2026-09-15T19:58:14.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

# DOP-1138 — Status e etiquetas do funil, com bloqueios por etapa

> Conteúdo consolidado do card (negócio + técnico). Substitui o anexo técnico anterior deste card.

Entrega da fase 1 do épico DOP-1134 (Agentes de IA configurando a Olie via MCP).

**O que é:** permite criar, editar e remover os status e as etiquetas de um funil, e definir em quais etapas um card com aquele status ou etiqueta fica bloqueado. Tudo pela API e por um agente de IA via MCP.

**Por que importa:** hoje status e etiquetas só podem ser alterados salvando o funil inteiro. O que não é enviado junto é apagado de forma definitiva, sem possibilidade de recuperar. Para um agente, isso é um risco alto.

**O que entrega:**
- Criar, editar e remover status do funil, incluindo marcar se um status significa conclusão.
- Criar, editar e remover etiquetas do funil, com nome e cor validados.
- Remoção que pode ser recuperada, em vez de apagar para sempre.
- Aviso claro ao tentar remover um status ou etiqueta que ainda está em uso.
- Configurar em quais etapas cada status ou etiqueta bloqueia o card.
- Tudo disponível para o agente via MCP, respeitando as mesmas permissões do usuário.

**Depende de:** DOP-1135 (fundação).

## Detalhes técnicos

Levantamento de 15/09/2026 sobre o `develop` do api-main.

### Modelos
- **`FunnelStatus`** (`app/Models/FunnelStatus.php`), com `is_conclusive`.
- **`FunnelTag`** (`app/Models/FunnelTag.php`): a etiqueta de funil real. Não confundir com `Tag`/`Taggable` (genérico) nem com `ProjectTag` (pivot).
- **`FunnelStepBlocking`**: bloqueio etapa × etiqueta/status.

### Estado atual
- **Etiquetas:** só via `tags[]` do `FunnelController::CreateProjectFunnel` (`app/Http/Controllers/FunnelController.php:648-738`). Omitidas → `forceDelete()` (`:736-738`), apesar de `SoftDeletes`.
- **Status:** só via `funnel_status[]` (`:741-811`). Omitidos → `forceDelete()` (`:809-811`).
- **Unicidade** `name + color + project_funnel_id` só pelo banco, via `QueryException` (`:697-705`). Cor é string livre.
- **Bloqueios:** dentro de `tags[].funnel_step_blockings` (`:707-733`) e `funnel_status[].funnel_step_blockings` (`:778-804`), com frame validado por `whereHas` (`:712-716`, `:783-787`).
- **Já é service:** aplicar/remover etiqueta em projeto (`ToggleProjectFunnelTag`).
- **Permissão:** sem Policy própria; herda do funil pai.
- **Convenção de exclusão** (`docs/concepts/soft-delete-and-cascade.md`): status e etiqueta são *Reference* para projetos, restrições e automações.

### Escopo
1. **CRUD de status** (`name`, `color`, `is_conclusive`) com soft delete e restore.
2. **CRUD de etiquetas** (`name`, `color`) com soft delete e restore; cor validada (hex); unicidade como erro de validação (422).
3. **Exclusão de item em uso:** exceção de domínio listando:
   - projetos marcados;
   - restrições com `target_tag_id`/`target_status_id`;
   - bloqueios;
   - automações que referenciam via `AutomationComponentRelation`.

   Definir a regra e documentar.
4. **CRUD de bloqueios** por etapa, validando mesmo funil e frame.
5. **Tools MCP** equivalentes.
6. **Testes:**
   - happy path;
   - sem permissão, cross-frame e item de outro funil;
   - cor inválida;
   - duplicado;
   - exclusão em uso;
   - restore;
   - bloqueio com etapa de outro funil.

### Atenção
Até o DOP-1140, a tela continua usando `forceDelete`, e as duas vias terão exclusão diferente.

## 01a0a6a1-e649-718a-ab2b-510ed787be9a

- at: `2026-09-15T19:53:43.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>História</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a1-d814-7018-b73d-64fe8d57783b

- at: `2026-09-15T19:53:39.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>
