# Media — DOP-1137

_filter=default · 67 items_

## 01a25afc-393d-71b0-bce3-518bbd283b31

- at: `2026-12-09T13:26:48.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a25afb-a67d-7338-a30d-cd67c4ec803a

- at: `2026-12-09T13:26:11.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a25adc-6a72-72b7-8a28-7267cd9e37a3

- at: `2026-12-09T12:52:04.000000Z`
- by: Vinicius Cruz
- type: `1`

Os dois bloqueantes da review de 04/12 já estavam corrigidos, provavelmente a revisão deve ter olhado para um commit antigo

## 01a2572b-2507-7245-a33d-1cb72142b313

- at: `2026-12-08T19:39:35.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a2572a-2266-73a8-9376-cb7a78b719ba

- at: `2026-12-08T19:38:28.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 2º QA/CR pelo Fabrício

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | n/a |
| tsc | n/a |
| lint | n/a |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: c51c264d..bbf99afa (sem Pint)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | n/a |
| mutation | artefato desatualizado (tip 94df3daa); remedir após o fix |
| coverage | artefato desatualizado (tip 94df3daa); remedir após o fix |
| all test | artefato desatualizado (tip 94df3daa); remedir após o fix |

## 01a2572a-0f1b-7267-8d40-2131518b6b6e

- at: `2026-12-08T19:38:23.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

<u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>, a entrega voltou para correção. Os pontos anteriores de metas, última etapa e `sort_config` sem a chave `arguments` continuam ok; o que ainda falta são os dois ajustes da revisão de 04/12.

## Bloqueantes

### 1. Criar funil com etapa inválida consome a cota do plano
O `StoreProjectFunnel` ainda salva o funil e só depois cria as etapas. O `save()` dispara o incremento de uso no observer; esse contador fica em cache, então o rollback do banco não devolve a cota.

**Cenário:** o plano permite 5 funis e o cliente tem 4. Ele cria um funil cuja segunda etapa falha validação (ex.: `step_forward_id` inválido) e recebe 422. O funil some do banco, mas a cota sobe. Na próxima tentativa válida ele recebe 402 de limite, ainda com 4 funis reais.

**Esperado:** falha na criação das etapas não pode deixar a cota consumida. Validar as etapas antes do `save()` do funil, ou devolver a cota quando a transação falhar.

### 2. `sort_config` aceita `arguments: []` em campos que exigem argumento
`FunnelStepSortConfigRules` ainda só exige que `arguments` seja array. Campos como `project_funnel_assignments_answer_pool` precisam dos ids (funil + pergunta). Com `arguments: []` a etapa é gravada; ao mover um card para ela a ordenação falha depois, com o card já movido.

**Cenário:** POST/PATCH de etapa com `{"field": "project_funnel_assignments_answer_pool", "direction": "asc", "arguments": []}` é aceito.

**Esperado:** na escrita da etapa, exigir os argumentos dos campos que dependem deles (422 na criação/edição), não só na ordenação depois.

## Testes esperados

- Criar funil ativo com etapa inválida (falha depois do `save` do funil) → 422, funil e etapas não persistem, e a cota de `project_funnel` **não** sobe.
- No limite (ex.: 4/5), depois dessa falha, um create válido ainda deve caber (não 402).
- POST/PATCH de etapa com `sort_config.field = project_funnel_assignments_answer_pool` e `arguments: []` → 422 na escrita; etapa não é gravada/alterada.
- POST/PATCH do mesmo campo com os arguments corretos → 200 e `sort_config` persistido.
- Campo sem argumento obrigatório (ex.: `name` + `arguments: []`) continua válido.

Detalhes no review: https://github.com/olie-ai/api-main/pull/751

## 01a256ed-5a35-7373-bf74-9d75d8e09818

- at: `2026-12-08T18:32:05.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 2º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | n/a |
| tsc | n/a |
| lint | n/a |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: d1536afa..bbf99afa (sem Pint; medições manager no tip 94df3daa)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | ok (CI) |
| mutation | 100% no tip medido; tip atual avançou só em testes |
| coverage | 100% no tip medido; tip atual avançou só em testes |
| all test | CI shards verdes no PR; suite local manager pass no tip 94df3daa |

## 01a256ed-55f2-713d-ad4e-859d185a88c3

- at: `2026-12-08T18:32:04.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

@Vinicius Cruz, a entrega continua boa no escopo principal (CRUD de etapas, MCP, impedimentos, última etapa e arguments obrigatório como chave), mas voltou para correção por dois bloqueantes que ainda estão abertos na revisão do Guilherme (PR #751).

## Bloqueantes

### 1. Criar funil com etapa inválida consome a cota do plano
O `StoreProjectFunnel` ainda salva o funil e só depois valida cada etapa no `StoreFunnelStep`. O `save()` dispara o `ProjectFunnelUsageObserver::creating`, que incrementa o uso no cache; o rollback do banco não desfaz esse contador.

**Cenário:** plano com limite 5 e 4 funis em uso. Envia etapa inválida (ex.: `step_forward_id` inexistente) → 422. Corrige e tenta de novo → 402 de limite, mesmo com 4 funis reais.

**Sugestão:** validar todas as etapas antes do `save()` do funil, ou devolver a cota quando a transação falhar. O teste de rollback precisa conferir também o contador de uso.

### 2. `sort_config` aceita `arguments: []` em campos que exigem argumento
`FunnelStepSortConfigRules` exige só que `arguments` seja um array. Campos como `answer_pool` precisam do id da pergunta e falham depois, ao mover card para a etapa.

**Cenário:** POST/PATCH com `{"field": "answer_pool", "direction": "asc", "arguments": []}` grava a etapa. Depois, mover um card para ela responde 422, mas o card já foi movido.

**Sugestão:** exigir os argumentos dos campos que dependem deles já na escrita da etapa. Adicionar teste.

## Observação
O #747 (DOP-1136) já entrou em `develop`. Vale atualizar a branch deste PR em cima do `develop` atual antes de reenviar.

Não bloqueante (mantido do review anterior): dois DELETE simultâneos pelo MCP ainda podem deixar o funil sem etapas por corrida no lock.

## 01a256e6-144a-7146-974d-d76cf099b8e5

- at: `2026-12-08T18:24:08.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 2º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | n/a |
| tsc | n/a |
| lint | n/a |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: c51c264d..bbf99afa (sem Pint)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | n/a |
| mutation | pass no artefato (tip 94df3daa; HEAD bbf99afa — só testes depois) |
| coverage | pass no artefato (tip 94df3daa) |
| all test | pass no artefato (tip 94df3daa) |

## 01a256e6-0fc0-722e-ac92-39675ed68c63

- at: `2026-12-08T18:24:07.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

Revisão em QA/CR — voltou para correção. Os pontos da review de 04/12 ainda estão abertos; não há commit de produto depois dessa review.

## Bloqueantes

### 1. Criar funil com etapa inválida ainda consome a cota do plano
`StoreProjectFunnel` continua salvando o funil e só depois cria as etapas. O `ProjectFunnelUsageObserver::creating` incrementa o uso no cache; o rollback do banco não desfaz esse contador.

**Cenário:** plano com limite 5 e 4 funis ativos. Enviar criação com etapa inválida que passa do FormRequest e só falha no `StoreFunnelStep` (ex.: `step_forward_id` inexistente) → 422 e funil some do banco, mas a cota fica +1. Nova tentativa válida → 402.

**Sugestão:** validar/criar etapas de forma que a cota só seja consumida com sucesso final, ou devolver a cota no rollback. O teste de rollback precisa afirmar também o contador de uso.

### 2. `sort_config` ainda aceita `arguments: []` em campos que exigem argumento
`FunnelStepSortConfigRules` só exige que `arguments` seja array. Campos como `project_funnel_assignments_answer_pool` precisam de funil + edge; com `[]` a etapa grava e a falha aparece só ao ordenar/mover card.

**Cenário:** POST/PATCH de etapa com `{"field": "project_funnel_assignments_answer_pool", "direction": "asc", "arguments": []}` → 200. Depois, mover card para a etapa quebra na ordenação.

**Sugestão:** na escrita da etapa, exigir os argumentos dos campos que dependem deles (reusar a declaração do `ProjectQuerying`). Adicionar teste.

## Testes a adicionar (Gap)

1. **Cota após falha na criação com steps** — criar funil ativo com step que falha depois do `save()` do funil; esperar 422, nenhum funil no banco e contador de `project_funnel` igual ao baseline.
2. **`sort_config` com arguments vazios em campo que exige args** — create/update (HTTP e MCP) com `project_funnel_assignments_answer_pool` + `arguments: []`; esperar 422 e etapa inalterada.

## Observações

- Metas como impedimento, bloqueio da última etapa e `sort_config` sem chave `arguments` estão ok.
- Front (`olie-fronts`): só chaves de locale; sem achado de produto.
- Review do api-main#751 segue com CHANGES_REQUESTED nos dois bloqueantes acima. Atenção à ordem de merge com o DOP-1136 (#747), se ainda não estiver resolvida.

## 01a2528f-65b1-722d-9188-681d3c25e82c

- at: `2026-12-07T22:10:59.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a2522f-47bb-7222-8eea-871f4a620681

- at: `2026-12-07T20:25:59.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a251d1-f65d-7151-acf4-1556e29ff1f7

- at: `2026-12-07T18:44:04.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: Aplicação n8n olietech

## 01a2505b-db88-716f-bbd6-db825dc807d7

- at: `2026-12-07T11:55:26.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 78</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a24218-b3ae-719a-8caf-c235442b1cd7

- at: `2026-12-04T17:27:24.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a2417c-6eb4-7365-b9c0-e8e67f38c07d

- at: `2026-12-04T14:36:43.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a240e3-5df2-7226-8f74-0327bc40c6c6

- at: `2026-12-04T11:49:32.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a240e3-5428-706a-801a-e3d5426b89da

- at: `2026-12-04T11:49:29.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

<u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>, os pontos anteriores foram tratados. Voltou para correção por dois ajustes:

- Criar funil com etapa inválida consome a cota do plano, mesmo sem criar o funil.
- `sort_config` aceita `arguments: []` em campos que exigem argumento.

Atenção à ordem de merge: o #747 (DOP-1136) precisa entrar antes.

Detalhes no review: https://github.com/olie-ai/api-main/pull/751

## 01a240e3-4b1c-7024-8e9c-bacd4d69a7e3

- at: `2026-12-04T11:49:27.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] [DOP-1137 [Config IA] 1.3 Etapas: criar, editar, reordenar e excluir com segurança](https://github.com/olie-ai/api-main/pull/751) recebeu uma revisão 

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

## 01a2407f-354e-70c3-8d7c-e76cf63b9370

- at: `2026-12-04T10:00:08.000000Z`
- by: —
- type: `1`

<u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>, este item precisa de atenção pois resta 1 dia para finalizar o sprint atual.

## 01a23864-e08f-7399-afda-d956576fc46f

- at: `2026-12-02T20:14:24.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Validação</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a23864-7843-72b5-9a18-8b4e22432f14

- at: `2026-12-02T20:13:58.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 1º QA/CR pelo Fabrício

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | n/a |
| tsc | n/a |
| lint | n/a |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: d1536afa..6d8d9ee (sem Pint)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | ok |
| mutation | 100% no diff; meta 1 pp: sim |
| coverage | 100% no diff; meta 1 pp: sim |
| all test | 13974 passed / 13982 total |


## 01a237ae-b2de-702b-b5a9-3d158a2597d3

- at: `2026-12-02T16:55:25.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a2379d-972c-7073-b6f6-cc897d27ad91

- at: `2026-12-02T16:36:44.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a2379d-709b-700a-b6bd-47ea62048a48

- at: `2026-12-02T16:36:34.000000Z`
- by: Vinicius Cruz
- type: `1`

O card voltou por causa de um flaky test, eu resolvi corrigir ele

## 01a236ad-8339-720f-8a8a-3e16c9d41de3

- at: `2026-12-02T12:14:30.000000Z`
- by: —
- type: `1`

⚠ <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>: o card saiu de **Validação** e voltou para **Corrigir** automaticamente, porque a action [Tests](https://github.com/olie-ai/api-main/actions/runs/46877427745) **falhou** no PR [DOP-1137 [Config IA] 1.3 Etapas: criar, editar, reordenar e excluir com segurança](https://github.com/olie-ai/api-main/pull/751) do **api-main**. Corrija e devolva o card para QA/CR.

## 01a236ad-8256-7184-8c0e-af61840ea29e

- at: `2026-12-02T12:14:30.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: Aplicação n8n olietech

## 01a236a5-ef24-72a1-af18-e519c2a2ae81

- at: `2026-12-02T12:06:14.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Validação</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a23323-2a2e-726c-bd01-14b24235e494

- at: `2026-12-01T19:44:32.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a23323-25c9-7224-b995-bc8746d5aedf

- at: `2026-12-01T19:44:31.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a23319-172b-70fc-8c71-9915cb9f0720

- at: `2026-12-01T19:33:32.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a21df2-e63b-7170-8080-6746384423a2

- at: `2026-11-27T16:59:47.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a21cee-b70a-7253-a315-27ad112f7fc0

- at: `2026-11-27T12:15:36.000000Z`
- by: Vinicius Cruz
- type: `1`

Blz, vou seguir por esse caminho então

## 01a21918-3b42-72d5-ad63-ebd9ab5b381e

- at: `2026-11-26T18:22:28.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

Me menciona novamente aqui dizendo se ficou claro o que eu trouxe de contra proposta para ter certeza de que ficou claro, pra seguirmos no mesmo caminho, se não a gente se fala na call pra esclarecer.

## 01a21915-9acf-717f-bc23-fa0178dab0f4

- at: `2026-11-26T18:19:36.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

<u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz> faz sentido o que você falou: do jeito que está no #747 (DOP-1136), o funil nasce sem etapa, então travar só o DELETE ficaria pela metade mesmo. Mas acho que o caminho é o contrário: em vez de liberar funil sem etapa, a gente garante que ele sempre tenha pelo menos uma.

Por quê:
- Hoje essa regra já existe em produção. O save antigo exige `steps`, então nunca tivemos funil sem etapa. O REST estaria criando um estado que o sistema nunca teve.
- Funil sem etapa não serve pra nada. Vincular projeto já falha com `project_funnel_has_no_steps`.
- Com agente de IA isso piora: se ele cria o funil e falha antes de criar as etapas, sobra um funil quebrado na tela do cliente.
- Assim fica uma regra só, "funil tem no mínimo 1 etapa", valendo igual na criação e na exclusão. Resolve a simetria que você apontou.

Proposta:
- No DOP-1136 (#747), o `POST /project-funnels` passa a receber `steps[]` (min 1) e cria as etapas na mesma transação, reaproveitando o `StoreFunnelStep`. Depois disso, mexer em etapa continua separado, em `/project-funnels/{funnel}/steps`.
- Aqui no DOP-1137, o DELETE recusa a última etapa com 422, slug `funnel_last_step_delete_blocked` e uma mensagem do tipo "Um funil precisa de pelo menos uma etapa; para removê-lo, exclua o funil".

Pensei em apagar o funil junto quando tentarem apagar a última etapa, pra facilitar, mas não vale:
- Foge do REST: o DELETE da etapa tem que mexer só na etapa.
- Um agente que só queria tirar uma etapa acabaria apagando o funil inteiro, com projetos, automações e acessos.
- A permissão de editar o funil viraria permissão de excluir o funil.
Com o 422 e a mensagem clara, quem chama entende na hora e faz o `DELETE /project-funnels/{funnel}`, que é o caminho explícito.

## 01a218ca-13b2-7350-b030-a57bd3467dec

- at: `2026-11-26T16:57:06.000000Z`
- by: Vinicius Cruz
- type: `1`

<u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva> Sobre permitir o funil sem nenhuma etapa, essa foi uma decisão minha mesmo.

A criação do funil já é independente da criação das etapas. Então, quando um funil é criado, ele naturalmente começa sem nenhuma etapa. Não existe a possibilidade de criar os dois juntos.

Por isso, achei que bloquear o DELETE da última etapa não faria muito sentido. Na criação, o funil pode ficar sem etapas, mas na exclusão não poderia. Acabaríamos tendo duas regras diferentes para a mesma situação.

Posso manter assim?

## 01a218b4-3e6d-7353-8a45-5b5acdd569a7

- at: `2026-11-26T16:33:15.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a2189b-2a4a-7287-acb1-344dd09ec68e

- at: `2026-11-26T16:05:51.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a2189b-27eb-705b-ac53-02bf2ef77419

- at: `2026-11-26T16:05:51.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

<u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>, a entrega está boa, mas voltou para correção por causa do DELETE de etapa. Talvez esses casos não estivessem mapeados no card. Já vamos corrigir:

- Excluir uma etapa encerra as metas dela sem avisar. Metas precisam entrar como impedimento.
- O DELETE permite excluir a última etapa, e o funil fica sem etapas, sem conseguir vincular projetos.
- `sort_config` sem `arguments` causa erro 500 ao mover card para a etapa.

Detalhes no review: [https://github.com/olie-ai/api-main/pull/751](https://github.com/olie-ai/api-main/pull/751)

## 01a2189b-2151-72e7-ad24-5e5d2851307a

- at: `2026-11-26T16:05:49.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] [DOP-1137 [Config IA] 1.3 Etapas: criar, editar, reordenar e excluir com segurança](https://github.com/olie-ai/api-main/pull/751) recebeu uma revisão 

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

## 01a2182a-b159-7240-8499-5827ea5b28a8

- at: `2026-11-26T14:03:00.000000Z`
- by: —
- type: `1`

Campo <b>Changelog (IA)</b> alterada de <s>vazio</s> para <b>As etapas do funil podem ser criadas em qualquer posição. Agora é possível alterar o nome, texto de ajuda e formulário de uma etapa. Também é possível reordenar as etapas. As etapas só podem ser excluídas se não houver projetos, regras ou automações vinculadas a elas.</b>. Ação de: Sistema

## 01a2182a-a311-7374-a220-86018faeb4cc

- at: `2026-11-26T14:02:57.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Validação</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a21824-6235-72f7-9976-75ef5629101c

- at: `2026-11-26T13:56:07.000000Z`
- by: —
- type: `1`

Campo <b>Revisor</b> alterada de <s>vazio</s> para <b>Fabrício G. Ferreiraa</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>. Automação: #5625 - QA/CR e Revisão produção: ao iniciar execução, adicionar quem iniciou como Revisor

## 01a213b0-8aa0-72b4-8ba2-50b0e4cfda57

- at: `2026-11-25T17:11:06.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a21380-eaa5-7216-bf6f-6fa133d5ad75

- at: `2026-11-25T16:19:05.000000Z`
- by: —
- type: `1`

[develop ⬅ feature/DOP-1137-manage-steps] [DOP-1137 [Config IA] 1.3 Etapas: criar, editar, reordenar e excluir com segurança](https://github.com/olie-ai/olie-fronts/pull/826) foi aberto no GitHub pelo usuário [@viniciusrvcruz](https://github.com/viniciusrvcruz) no repositório [olie-fronts](https://github.com/olie-ai/olie-fronts)


Conteúdo: N/A

## 01a21380-e9b7-73a0-a5a2-cd411c2cc75e

- at: `2026-11-25T16:19:05.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/751 |</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/751 |
| olie-fronts | https://github.com/olie-ai/olie-fronts/pull/826 |</b>. Ação de: Aplicação n8n olietech

## 01a2137a-0e1b-73bf-87df-bdf782652157

- at: `2026-11-25T16:11:35.000000Z`
- by: —
- type: `1`

Campo <b>Precisa atualizar a documentação do api-main no Postman?</b> alterada de <s>vazio</s> para <b>Sim</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a21379-c1b6-7266-a85c-e625c68bd165

- at: `2026-11-25T16:11:16.000000Z`
- by: —
- type: `1`

Marcado o checklist <b>Pull Request criado</b> da etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a2130d-c89a-70c8-8ee8-a274c477b0e9

- at: `2026-11-25T14:13:20.000000Z`
- by: —
- type: `1`

[develop ⬅ feature/DOP-1137-manage-steps] [DOP-1137 [Config IA] 1.3 Etapas: criar, editar, reordenar e excluir com segurança](https://github.com/olie-ai/api-main/pull/751) foi aberto no GitHub pelo usuário [@viniciusrvcruz](https://github.com/viniciusrvcruz) no repositório [api-main](https://github.com/olie-ai/api-main)


Conteúdo: Added functionality for managing funnel steps, including creating, updating, deleting, and reordering steps within a project funnel. Introduced new exceptions for handling deletion impediments and implemented request validation for funnel step operations. Also added necessary tools for integration with the MCP server.

## 01a2130d-c1a3-70bd-aae4-acce556598d7

- at: `2026-11-25T14:13:18.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>vazio</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/751 |</b>. Ação de: Aplicação n8n olietech

## 01a21306-1c81-7167-b455-22d4b017d950

- at: `2026-11-25T14:04:57.000000Z`
- by: Vinicius Cruz
- type: `1`

### Decisões de implementação que estavam em aberto

- POST cria com`order`e empurra as demais etapas (≥).
- Resource = campos da`FunnelStep`(sem checklist/anexo/assistente).
- Checklists, anexos e assistentes fora deste card.
- DELETE: sem`force`→ recusa listando impedimentos; com`force`→ soft delete + desvínculo de projeto do funil como hoje (não limpa automação/assistente/checklist/anexo/forward-backward).

## 01a20fd7-c69c-72cd-8728-0d512c06c1fe

- at: `2026-11-24T23:15:29.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a20f25-8d99-71e4-b772-a70d2de248cb

- at: `2026-11-24T20:00:49.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

Ajuste de escopo 24/11 (padrão REST do épico DOP-1134) no Caderno, página "Padrão REST (ajuste 24/11)": rotas aninhadas em project-funnels/{funnel}/steps, incluindo GET de lista e item, e respostas via FunnelStepResource.

## 01a20846-ab10-73d5-af91-5925dfffa917

- at: `2026-11-23T11:59:38.000000Z`
- by: —
- type: `1`

Campo <b>Branch</b> alterada de <s>vazio</s> para <b>feature/DOP-1137-manage-steps</b>. Ação de: Sistema

## 01a20846-aac6-7359-89c9-5422aaf79799

- at: `2026-11-23T11:59:38.000000Z`
- by: —
- type: `1`

[Gerador de branch] feature/DOP-1137-manage-steps

## 01a20846-67a3-701d-909c-27f5902d2d01

- at: `2026-11-23T11:59:21.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 77</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-6777-71d0-af87-31ad3a394a86

- at: `2026-11-23T11:59:21.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-6750-7162-9ef7-831f8bb65e9e

- at: `2026-11-23T11:59:21.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20846-4b99-71c0-bf2d-59738270b2e3

- at: `2026-11-23T11:59:14.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>3</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a18cba-c39d-7192-9a75-e601db6431a7

- at: `2026-10-30T12:13:32.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6ac-fc55-72f5-bf68-34100a5c1f19

- at: `2026-09-15T20:05:49.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a7-5307-71f5-a0db-2c8d1a292df8

- at: `2026-09-15T19:59:38.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-176b-7076-a8b9-607232f6ba32

- at: `2026-09-15T19:58:17.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-1747-70b8-a2eb-92f7626358cb

- at: `2026-09-15T19:58:17.000000Z`
- by: —
- type: `1`

Projeto pai <b>Agentes de IA configurando a Olie via MCP: funis e automações</b> vinculado. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a5-d3ab-72eb-a54e-4ed491ac1d34

- at: `2026-09-15T19:58:00.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

# DOP-1137 — Etapas: criar, editar, reordenar e excluir com segurança

> Conteúdo consolidado do card (negócio + técnico). Substitui o anexo técnico anterior deste card.

Entrega da fase 1 do épico DOP-1134 (Agentes de IA configurando a Olie via MCP).

**O que é:** permite mexer em uma etapa do funil de forma isolada, pela API e por um agente de IA via MCP, sem precisar reenviar o funil inteiro.

**Por que importa:** hoje, para renomear uma única etapa, é preciso mandar o funil completo. A etapa que ficar de fora é excluída e, se algum card estava só nela, esse card sai do funil sem aviso. Um agente com uma visão parcial do funil poderia causar isso sem perceber.

**O que entrega:**
- Criar uma etapa já na posição desejada.
- Alterar só o que mudou numa etapa (nome, texto de ajuda, próxima etapa e anterior, formulário vinculado, ordenação dos cards e demais opções).
- Reordenar as etapas.
- Excluir uma etapa com proteção: se houver cards nela, ou outras regras e automações dependendo dela, a exclusão é recusada com a explicação do motivo.
- Tudo disponível para o agente via MCP, respeitando as mesmas permissões do usuário.

**Fora desta entrega:** checklists, anexos e assistentes de etapa.

**Depende de:** DOP-1135 (fundação).

## Detalhes técnicos

Levantamento de 15/09/2026 sobre o `develop` do api-main.

### Estado atual
- **Onde vive:** `FunnelStep` só via `steps[]` do `FunnelController::CreateProjectFunnel` (`app/Http/Controllers/FunnelController.php:236-529`). Sem endpoint por etapa.
- **Ordem:** `order = index + 1` (`:257`); não é aceita como campo.
- **Exclusão por omissão** (`:505-528`): soft delete da etapa. Se era a única etapa do projeto no funil, `ToggleProjectFunnelLink` **desvincula o projeto do funil inteiro**. Sem bloqueio nem erro.
- **Assistentes e automações da etapa** apagados com `Gate::check('delete', ...)` item a item (`:376-378`, `:481-493`). Os não autorizados são ignorados em silêncio.
- **Nome único** só dentro do payload (`distinct:ignore_case`, `:81`). Reenviar sem `id` duplica.
- **Referência quebrável:** nada impede excluir a etapa que é `target_step_id` de restrição de outra etapa.
- **Permissão:** sem Policy de `FunnelStep`; herda do funil pai.
- **Não confundir:** reordenar cards dentro da etapa já é service (`app/Services/ProjectFunnel/SortProjectFunnelStep.php`).

### Escopo
1. **Criar etapa** em posição (`position`/`after_step_id`) com:
   - `name`, `help_text`, `sensation_amount`;
   - `step_forward_id`/`step_backward_id` (mesmo funil);
   - `allow_execution`, `form_id` (`existsRule`), `sort_config`;
   - flags de form de cliente/contato.
2. **PATCH parcial.**
3. **Reordenar** com endpoint dedicado (lista completa de ids do funil; rejeitar ids faltando ou de outro funil).
4. **Excluir com trava explícita:** exceção de domínio (factory + `additionalData`) listando os impedimentos:
   - projetos na etapa;
   - restrições com `target_step_id`;
   - `step_forward_id`/`step_backward_id` de outras etapas;
   - automações e assistentes ligados.

   Resolução só por flag explícita, nunca por padrão.
5. **Nome único no funil** validado no service.
6. **Tools MCP** equivalentes (`IsDestructive` no excluir).
7. **Testes:**
   - happy path;
   - sem permissão, cross-frame e etapa de outro funil na rota;
   - `step_forward_id` de outro funil;
   - cada impedimento de exclusão;
   - reordenação inválida;
   - nome duplicado.

## 01a0a6a1-7e36-73f9-bbae-1c3164614355

- at: `2026-09-15T19:53:16.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>História</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a1-70ee-70a8-90ff-e6caefd815cb

- at: `2026-09-15T19:53:13.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>
