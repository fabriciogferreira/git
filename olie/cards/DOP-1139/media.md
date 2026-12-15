# Media — DOP-1139

_filter=default · 62 items_

## 01a266a8-97bb-7239-942d-4a55a6a1b3ab

- at: `2026-12-11T19:50:54.000000Z`
- by: —
- type: `1`

<u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa> o deploy do api-main acabou de ser realizado https://github.com/olie-ai/api-main/pull/792

## 01a266a8-93f4-7148-ad63-1ad0b1bc30c8

- at: `2026-12-11T19:50:53.000000Z`
- by: —
- type: `1`

Campo <b>Data do deploy</b> alterada de <s>vazio</s> para <b>2026-12-11T16:50:53.528-03:00</b>. Ação de: Aplicação n8n olietech

## 01a26578-c2c2-732b-afa8-c03433835d0b

- at: `2026-12-11T14:19:02.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] [[a285231](https://github.com/olie-ai/api-main/commit/a28523159cb159d23731d0cd7e7e668eca572eb1)] (develop ⬅ feature/DOP-1139-step-restrictions) Merge pull request #762 from olie-ai/feature/DOP-1139-step-restrictions

DOP-1139 [Config IA] 1.5 Restrições de etapa

## 01a26574-63b2-731b-adac-c2303cc1c1d8

- at: `2026-12-11T14:14:16.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Revisão produção</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a26574-554f-7142-a0e3-85c5cf3b5151

- at: `2026-12-11T14:14:12.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] O PR [DOP-1139 [Config IA] 1.5 Restrições de etapa](https://github.com/olie-ai/api-main/pull/762) foi aprovado por [GuiHSilva](https://github.com/GuiHSilva): Re-validação: os dois bloqueantes foram resolvidos. O PATCH com `hierarchy_depth: null` volta para todos os níveis, e o schema de `filter_objects` na tool MCP descreve os campos e os operadores. CI verde. Aprovado.

## 01a26283-9f9f-704a-8c62-d0dfe4a02840

- at: `2026-12-11T00:32:02.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] O PR [DOP-1139 [Config IA] 1.5 Restrições de etapa](https://github.com/olie-ai/api-main/pull/762) foi aprovado por [fabriciogferreira](https://github.com/fabriciogferreira): Colleague review Pass.

## 01a26283-9846-71c7-b9f2-cef64ebc53b1

- at: `2026-12-11T00:32:01.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Validação</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a26283-9606-722d-bc10-570b4dc21d8b

- at: `2026-12-11T00:32:00.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 3º QA/CR pelo Fabrício G. Ferreira

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | n/a |
| tsc | n/a (typecheck empty — nada a checar no tip) |
| lint | n/a (fronts sem alteração pendente nesta revisão) |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: 083e0547..ff4c556f (sem Pint; asserts do revisor ainda no working tree)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (binário ausente; typecheck empty) |
| mutation | pass no tip (ledger skip_sha; equivalentes registrados); meta 1 pp: n/a |
| coverage | 100% no diff; meta 1 pp: n/a |
| all test | 15857 passed / 15867 total |

## 01a26133-75bd-7081-936a-de3e34bdb5af

- at: `2026-12-10T18:24:52.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a26121-a26c-7046-b170-a8f09b17e5bf

- at: `2026-12-10T18:05:23.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a2610e-1c20-737f-a82a-6f1969b9c1ca

- at: `2026-12-10T17:44:04.000000Z`
- by: —
- type: `1`

⚠ <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>: o card saiu de **QA/CR** e voltou para **Corrigir** automaticamente, porque o PR [DOP-1139 [Config IA] 1.5 Restrições de etapa](https://github.com/olie-ai/api-main/pull/762) do **api-main** está com **conflito** com a `develop`. Resolva o conflito e devolva o card para QA/CR.

## 01a2610e-1b2a-7132-8160-dcc3b1d20bcf

- at: `2026-12-10T17:44:04.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: Aplicação n8n olietech

## 01a260fa-362e-73ab-b100-19ed572a47a5

- at: `2026-12-10T17:22:20.000000Z`
- by: —
- type: `1`

[[olie-fronts](https://github.com/olie-ai/olie-fronts)] [[51ec89b](https://github.com/olie-ai/olie-fronts/commit/51ec89b5aa0bd28023bc60a94e00a0febf4146c8)] (develop ⬅ feature/DOP-1139-step-restrictions) Merge pull request #837 from olie-ai/feature/DOP-1298-step-checklists

DOP-1298 [Config IA] 1.8 Checklists da etapa

## 01a2602e-045d-711f-a718-895fe060f833

- at: `2026-12-10T13:39:18.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a26009-262a-720c-8eaa-00c3d27920d3

- at: `2026-12-10T12:59:02.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a25c95-afbb-7042-937a-c2be970132e9

- at: `2026-12-09T20:54:03.000000Z`
- by: —
- type: `1`

⚠ <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>: o card saiu de **Validação** e voltou para **Corrigir** automaticamente, porque o PR [DOP-1139 [Config IA] 1.5 Restrições de etapa](https://github.com/olie-ai/api-main/pull/762) do **api-main** está com **conflito** com a `develop`. Resolva o conflito e devolva o card para QA/CR.

## 01a25c95-add2-7358-aa76-f718769c1462

- at: `2026-12-09T20:54:02.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: Aplicação n8n olietech

## 01a25c95-6f86-7117-be97-2a31883ff0c4

- at: `2026-12-09T20:53:47.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Validação</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a25c95-6dce-7071-b6b2-bc6e86fc9dd7

- at: `2026-12-09T20:53:46.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 2º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | verificado localmente (ok) |
| tsc | n/a (typecheck empty — nada a checar no tip) |
| lint | ok (0 errors) |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: b19b288b..95b67d5f (sem Pint; dirty test hardening vai no tip do Finalize)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (binário ausente; typecheck empty) |
| mutation | 100% no tip (ledger skip_sha); meta 1 pp: n/a |
| coverage | 100% no tip (ledger skip_sha); meta 1 pp: n/a |
| all test | 14620 passed / 10 skipped (suite completa api-main) |

## 01a25b12-cc48-71df-89d7-73934a7a19fa

- at: `2026-12-09T13:51:28.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a25afd-3244-7112-88cd-5c4225e0a685

- at: `2026-12-09T13:27:52.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a2570c-3829-7377-a83f-4549a4dbec68

- at: `2026-12-08T19:05:48.000000Z`
- by: —
- type: `1`

⚠ <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>: o card saiu de **Validação** e voltou para **Corrigir** automaticamente, porque a action [Tests](https://github.com/olie-ai/api-main/actions/runs/48136530645) **falhou** no PR [DOP-1139 [Config IA] 1.5 Restrições de etapa](https://github.com/olie-ai/api-main/pull/762) do **api-main**. Corrija e devolva o card para QA/CR.

## 01a2570c-3765-738c-b95c-9dd0602b8771

- at: `2026-12-08T19:05:48.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: Aplicação n8n olietech

## 01a256fd-44aa-70e8-9a42-8a311ffa5d74

- at: `2026-12-08T18:49:28.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Validação</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a256da-ec4d-7199-9927-6f2f19ec7b00

- at: `2026-12-08T18:11:57.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 1º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | verificado localmente (ok) |
| tsc | n/a |
| lint | ok |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: d00a4447..70bae3fe (sem Pint)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | ok |
| mutation | pass no tip (ledger skip_sha); meta 1 pp: n/a |
| coverage | pass no tip (ledger skip_sha); meta 1 pp: n/a |
| all test | pass (api-main + fronts) |

## 01a2522d-c738-7227-999f-43fdfa7bd364

- at: `2026-12-07T20:24:21.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a251c9-4f9c-72a9-b312-0af7cbfcfdcb

- at: `2026-12-07T18:34:37.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a251b6-7e63-705c-a4b4-3b9db19d1043

- at: `2026-12-07T18:14:04.000000Z`
- by: —
- type: `1`

⚠ <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>: o card saiu de **QA/CR** e voltou para **Corrigir** automaticamente, porque o PR [DOP-1139 [Config IA] 1.5 Restrições de etapa](https://github.com/olie-ai/api-main/pull/762) do **api-main** está com **conflito** com a `develop`. Resolva o conflito e devolva o card para QA/CR.

## 01a251b6-7d0e-71b5-874b-1adbb198bd84

- at: `2026-12-07T18:14:03.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: Aplicação n8n olietech

## 01a2505b-da4d-720c-8132-d91041f4a52d

- at: `2026-12-07T11:55:26.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 78</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a2424e-b1b6-7291-8bfc-d0b03b434f1c

- at: `2026-12-04T18:26:23.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a24219-3a62-726f-90b6-e977462baac4

- at: `2026-12-04T17:27:59.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a240e3-602c-71c6-8c46-6e07d735b1fb

- at: `2026-12-04T11:49:32.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a240e3-5a77-7123-be2f-7430d7159948

- at: `2026-12-04T11:49:31.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

<u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>, a entrega está boa. Voltou para correção por dois ajustes:

- O PATCH não consegue voltar `hierarchy_depth` para "todos os níveis".
- As tools MCP não descrevem o formato do filtro, como o card pede.

Detalhes no review: https://github.com/olie-ai/api-main/pull/762

## 01a240e3-4e7f-7370-b340-9d41ef7a6a20

- at: `2026-12-04T11:49:28.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] [DOP-1139 [Config IA] 1.5 Restrições de etapa](https://github.com/olie-ai/api-main/pull/762) recebeu uma revisão 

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

## 01a2407f-34ea-71a4-9122-6258ec1d80ac

- at: `2026-12-04T10:00:08.000000Z`
- by: —
- type: `1`

<u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>, este item precisa de atenção pois resta 1 dia para finalizar o sprint atual.

## 01a23c39-8813-718b-b6ef-5c8c14e1ce5d

- at: `2026-12-03T14:05:33.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Validação</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a23766-e398-7080-8aca-6a03c12c7192

- at: `2026-12-02T15:36:59.000000Z`
- by: —
- type: `1`

Campo <b>Revisor</b> alterada de <s>vazio</s> para <b>Fabrício G. Ferreiraa</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>. Automação: #5625 - QA/CR e Revisão produção: ao iniciar execução, adicionar quem iniciou como Revisor

## 01a232a3-d2f7-7249-8e19-d7f98f3efe84

- at: `2026-12-01T17:25:26.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a232a1-edf6-7079-8dc3-19422387c564

- at: `2026-12-01T17:23:22.000000Z`
- by: —
- type: `1`

[develop ⬅ feature/DOP-1139-step-restrictions] [DOP-1139 [Config IA] 1.5 Restrições de etapa](https://github.com/olie-ai/olie-fronts/pull/836) foi aberto no GitHub pelo usuário [@viniciusrvcruz](https://github.com/viniciusrvcruz) no repositório [olie-fronts](https://github.com/olie-ai/olie-fronts)


Conteúdo: N/A

## 01a232a1-ed53-72ef-b579-1efb85f9fd06

- at: `2026-12-01T17:23:22.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/762 |</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/762 |
| olie-fronts | https://github.com/olie-ai/olie-fronts/pull/836 |</b>. Ação de: Aplicação n8n olietech

## 01a23280-9932-73ea-988a-82340bdb1867

- at: `2026-12-01T16:46:58.000000Z`
- by: —
- type: `1`

Campo <b>Precisa atualizar a documentação do api-main no Postman?</b> alterada de <s>vazio</s> para <b>Sim</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a23280-6527-71ed-9f16-ac240cc246f0

- at: `2026-12-01T16:46:45.000000Z`
- by: —
- type: `1`

Marcado o checklist <b>Pull Request criado</b> da etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a23210-e212-72a5-b496-2af09b5e9c5d

- at: `2026-12-01T14:44:56.000000Z`
- by: Vinicius Cruz
- type: `1`

Decisão sobre o ponto em aberto da exclusão de`StepRestriction`:nãovamos introduzir SoftDeletes neste card. Mantemos hard delete, e no`DELETE`explícito o`SavedFilter`associado segue sendo removido junto — alinhado ao ajuste REST de 24/11 e à classificação de Dependent Child. Soft delete, se fizer sentido, fica para outro momento.

## 01a2320d-ab32-7115-be16-52db0125d693

- at: `2026-12-01T14:41:26.000000Z`
- by: —
- type: `1`

[develop ⬅ feature/DOP-1139-step-restrictions] [DOP-1139 [Config IA] 1.5 Restrições de etapa](https://github.com/olie-ai/api-main/pull/762) foi aberto no GitHub pelo usuário [@viniciusrvcruz](https://github.com/viniciusrvcruz) no repositório [api-main](https://github.com/olie-ai/api-main)


Conteúdo: Add FunnelStepRestrictionController to manage step restrictions, including methods for indexing, showing, storing, updating, and deleting restrictions. Introduce StoreStepRestrictionRequest and UpdateStepRestrictionRequest for validation. Create StepRestrictionResource for API responses. Implement service classes for handling business logic related to step restrictions, including creation, retrieval, updating, and deletion. Enhance MCP tools for managing step restrictions in the project funnel context.

## 01a2320d-aa8a-71e2-ba9a-ad3e1549612c

- at: `2026-12-01T14:41:26.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>vazio</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/762 |</b>. Ação de: Aplicação n8n olietech

## 01a22e67-5539-7016-adf3-6d45a2e1fe77

- at: `2026-11-30T21:40:53.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a20f25-9740-7177-9196-43ef0a11fe26

- at: `2026-11-24T20:00:51.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

Ajuste de escopo 24/11 (padrão REST do épico DOP-1134) no Caderno, página "Padrão REST (ajuste 24/11)": rotas aninhadas em project-funnels/{funnel}/steps/{step}/restrictions, incluindo GET de lista e item, e respostas via API Resource.

## 01a20846-ad98-70ac-a3c0-bf57d67d27af

- at: `2026-11-23T11:59:39.000000Z`
- by: —
- type: `1`

Campo <b>Branch</b> alterada de <s>vazio</s> para <b>feature/DOP-1139-step-restrictions</b>. Ação de: Sistema

## 01a20846-ad4d-7114-b0dd-ba55313b6062

- at: `2026-11-23T11:59:39.000000Z`
- by: —
- type: `1`

[Gerador de branch] feature/DOP-1139-step-restrictions

## 01a20846-69df-71a1-8cdd-6b2ab5eed3c0

- at: `2026-11-23T11:59:22.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 77</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-69af-7116-b719-e8529e51e800

- at: `2026-11-23T11:59:22.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-6985-7006-a79a-db7acd735ae5

- at: `2026-11-23T11:59:21.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20846-4c14-7075-98b2-04b9d9c54538

- at: `2026-11-23T11:59:14.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>3</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a18cba-c3ec-7276-9ee8-27845e320f84

- at: `2026-10-30T12:13:32.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6ad-042b-72c6-9af5-abfdc7a63dc6

- at: `2026-09-15T20:05:51.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a7-813b-70d3-8e71-038c177b5d66

- at: `2026-09-15T19:59:50.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-6778-709b-b164-28108a3c8550

- at: `2026-09-15T19:58:38.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

# DOP-1139 — Restrições de etapa

> Conteúdo consolidado do card (negócio + técnico). Substitui o anexo técnico anterior deste card.

Entrega da fase 1 do épico DOP-1134 (Agentes de IA configurando a Olie via MCP).

**O que é:** permite configurar as regras que impedem um card de entrar ou sair de uma etapa, pela API e por um agente de IA via MCP. Por exemplo: só avança se tiver uma certa etiqueta, se estiver num certo status, se vier de uma etapa específica ou se atender a um filtro salvo.

**Por que importa:** hoje essas regras só podem ser alteradas salvando o funil inteiro. A regra que não é enviada junto é apagada de forma definitiva, junto com o filtro associado a ela. É uma das configurações mais sensíveis do funil, porque controla o fluxo de trabalho do cliente.

**O que entrega:**
- Criar, editar e remover as regras de entrada e saída de uma etapa, uma de cada vez.
- Validação de que tudo o que a regra referencia (etapas, etiquetas, status, filtros) pertence ao mesmo ambiente e funil.
- Tudo disponível para o agente via MCP, respeitando as mesmas permissões do usuário.

**Depende de:** DOP-1135 (fundação) e, para as regras que apontam para etapas, etiquetas e status, de DOP-1137 e DOP-1138.

## Detalhes técnicos

Levantamento de 15/09/2026 sobre o `develop` do api-main.

### Estado atual
- **Onde vive:** `StepRestriction` só via `steps[].restrictions[]` do `FunnelController::CreateProjectFunnel` (`app/Http/Controllers/FunnelController.php:559-646`). **Nenhum endpoint dedicado.**
- **Exclusão:** restrição não reenviada é **hard delete** (`:644`); o model não tem `SoftDeletes`. Com `restriction_type = FILTER`, o `SavedFilter` associado também é apagado (`:637-641`).
- **Validação de frame** inline e duplicada 3x: `target_step_id` (`:587`), `target_tag_id` (`:592`) e `target_status_id` (`:596`), via `whereHas('funnel', ...)`, sem `existsRule()`.
- **Permissão:** sem Policy própria; herda do funil pai.
- **Útil para o agente:** o erro `incoming_restrictions` do move já devolve o filtro salvo inteiro, então dá para ler a regra real.

### Escopo
1. **CRUD de restrições** por etapa (entrada e saída), por tipo:
   - etapa alvo;
   - etiqueta alvo;
   - status alvo;
   - filtro salvo, com o `SavedFilter` criado e editado junto e o payload do filtro validado pelas regras do `ProjectQuerying`.
2. **Alvos validados com `existsRule()`:** mesmo frame e mesmo funil (ou regra explícita, se o tipo aceitar outro funil).
3. **Exclusão:** decidir soft delete (ver `docs/concepts/soft-delete-and-cascade.md`) e o destino do `SavedFilter`.
4. **Tools MCP** equivalentes, com os tipos de restrição e o formato do filtro descritos na tool.
5. **Testes:**
   - cada tipo de restrição;
   - alvo de outro frame e de outro funil;
   - filtro inválido;
   - exclusão com filtro;
   - sem permissão e cross-frame;
   - integração: a restrição criada bloqueia o move de fato.

### Atenção
Até o DOP-1140, a tela continua apagando restrições por omissão.

## 01a0a6a6-1834-71a3-af20-c585bd380f9b

- at: `2026-09-15T19:58:18.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-1812-73f3-96dc-d976f44a6eb1

- at: `2026-09-15T19:58:18.000000Z`
- by: —
- type: `1`

Projeto pai <b>Agentes de IA configurando a Olie via MCP: funis e automações</b> vinculado. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a2-4fb4-7246-b74d-55f82a4f73c7

- at: `2026-09-15T19:54:10.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>História</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a2-402f-7343-a9c7-0ff2ea9bab1f

- at: `2026-09-15T19:54:06.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>
