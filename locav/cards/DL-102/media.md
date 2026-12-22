# Media — DL-102

_filter=default · 68 items_

## 01a29e1a-5dc1-70dd-bd6b-e45d4ae43736

- at: `2026-12-22T14:14:17.000000Z`
- by: —
- type: `1`

Card movido para QA/CR. Revisores:

<u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a29e1a-5ce3-738c-a98d-13b91258ae4f

- at: `2026-12-22T14:14:17.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a29a05-ddda-7398-b8be-0d8aad0edcac

- at: `2026-12-21T19:13:25.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a29888-715d-7354-a4bd-9ba1253b7740

- at: `2026-12-21T12:16:48.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>https://github.com/enterscience/LocavFront/pull/326</s> para <b>https://github.com/enterscience/LocavApi/pull/223</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a29888-7132-737e-8c25-06f5145be57e

- at: `2026-12-21T12:16:48.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>https://github.com/enterscience/LocavApi/pull/222</s> para <b>https://github.com/enterscience/LocavFront/pull/327</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28a60-bd72-70af-afdc-d442baac1404

- at: `2026-12-18T18:18:45.000000Z`
- by: —
- type: `1`

Card movido para correção. Resolver:

<u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28a60-b7eb-71a1-923a-339fedd748b6

- at: `2026-12-18T18:18:44.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>. Automação: #5003 - [LCV] Play Out - Revisão

## 01a28a60-b642-726c-9799-d308a2cdde96

- at: `2026-12-18T18:18:43.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Locav</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a28a60-b4fd-7217-a557-972ca23859ca

- at: `2026-12-18T18:18:43.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 1º QA/CR pelo Fabricio

**Disclaimer (revisão excepcional):** card DL-102 reuniu LCV-40/33/35/37/36/41/42/38/30/14, DL-235 e DL-102 num único pacote fora do fluxo card a card. Core de produto **não** foi executado. O revisor não se responsabiliza por regressões de negócio; o retorno a Corrigir lista dívida de gates/PRs.

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | n/a |
| tsc | empty (skipped — nada para checar tipo neste repo) |
| lint | skipped (Tests — repo não alterado pelo card) |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: branch `feature/DL-102-locav-cards` (tip origin `183e23a`; working tree dirty com migração Pest validada em `preview` `c99a25c` e reaplicada na branch do card — ainda sem commit)
| check | resultado |
| --- | --- |
| pint | pending (Finalize) |
| phpstan | empty (skipped — nada para checar tipo neste repo) |
| mutation | pass em `preview` (88 pass / 0 fail / 3 skip_sha / 0 blocked) |
| coverage | falhou — needs_work em `preview --all` (10 pass / 27 fail / 111 skip_sha / 10 no_related_test); longe de 100% → **não** foram adicionados tests só para fechar Coverage |
| all test | pass em `preview` com Pest (1186 passed / 2 skipped); revalidação na tip limpa da DL-102 após commit da migração ainda pendente |
| gap | seed ready (manager) |

## Testes esperados

1. Commitar a migração Pest + fixes de baseline (`CompensationUpdateTest` stock_material_id; `AutomaticChargeTest` cache array) na `feature/DL-102-locav-cards` — esperado: tip limpo sem working tree sujo.
2. Reexecutar Tests / Mutation no tip commitado da DL-102 — esperado: pass.
3. Cobrir controllers/modelos com Coverage fail (Auth, User, Vehicle*, Stock, Material, Kit, ConstructionSite, Occurrence, Order, Payment, Charge, Compensation, Devolution, PickingList, Permission, Reports, MailService, ChargeMontlyJob, OrderSimple, CompensationFull, DateTimeService, StatusService, Payment model) — esperado: Coverage pass por arquivo **ou** decisão explícita de dívida aceita pelo autor.
4. Criar Vias para `no_related_test`: SystemController, ReportDayByDay/Financial/Rented/RentedDetail, ItselfFull, PasswordResetCode, QueryBuilder, ApiResponseTrait, Manufacturable — esperado: sem `no_related_test`.
5. Resolver conflitos de merge nos PRs do card — esperado: PRs mergeáveis.
6. Reexecutar Coverage no tip corrigido — esperado: `status=pass` se a equipe optar por fechar a dívida; caso contrário documentar aceite da dívida no card.

## 01a28987-f448-7350-9c7b-908bfc9c1850

- at: `2026-12-18T14:21:58.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Fabrício G. Ferreiraa</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a28983-522a-72d8-8471-36692e61c173

- at: `2026-12-18T14:16:54.000000Z`
- by: —
- type: `1`

Status <b>Em revisão</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>. Automação: #5002 - [LCV] Play In - Revisão

## 01a28934-e960-70b1-8325-d72a36ebd089

- at: `2026-12-18T12:51:15.000000Z`
- by: Davi Torelli
- type: `1`

# **Observação (importante)**

Não testei nenhuma funcionalidade nesses PRs. Acho fora de mão por estar tudo misturado e também tiveram MUITAS alterações por conta da refatoração. Não estou disposto a pegar tamanha responsabilidade, então deixo avisado aqui que não vou mexer.

Sugiro que o Allan faça os testes em validação e avalie correções diretamente com o Juca. Mas não vou mexer.

## 01a28933-ff73-7179-950a-0b9f140c73de

- at: `2026-12-18T12:50:16.000000Z`
- by: Davi Torelli
- type: `1`

<u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a28932-0033-71bc-aa85-4df954597c10

- at: `2026-12-18T12:48:05.000000Z`
- by: Davi Torelli
- type: `1`

# Observação (importante)

## 01a28931-ee88-7210-89a4-71bea58e05e6

- at: `2026-12-18T12:48:00.000000Z`
- by: Davi Torelli
- type: `1`

Dessa forma, passei pra ele arrumar estritamente o **ponto 3** (porque conflita com o que já foi feito) e ver o que fazer do restante. Não vou olhar a correção que for aplicada, apenas vou sugerir e pode ser corrigido caso o Juca queira e ache necessário.

## 01a28931-14b7-72c6-8ffc-b43dfdc0e7fc

- at: `2026-12-18T12:47:04.000000Z`
- by: Davi Torelli
- type: `1`

# O que abordei?

1. Testes no spellbinder alterados = não tem nenhum card falando pra fazer isso. Pedi para desfazer
2. Código não reutilizado. Ex: já temos um enum ali que foi re-feito. Poderia ser reutilizado e não foi, o que foge do padrão de código
3. O card **LCV-39** já é o método de pagamento e foi feito pelo Fabrício. Pedi para o Juca desfazer tudo referente à isso.
4. Código não identado e também fora do padrão, ainda no conceito de reutilização
5. Services não são usadas no projeto e MUITO código foi 'refatorado' pra services. O que não estava documentado ou planejado pra fazer. Além disso, refatorou muita coisa pra FormRequest (também não tem card pra isso)
6. Policies também não são usadas e foi implementado sem um planejamento pra isso. Então talvez alguns usuários vão travar em algumas telas.

Services, FormRequest e Policies **são sim** usados em outros projetos, só que na Locav não por ser mais antigo. Foi refatorado sem um planejamento (diferente da OnTest Escolar). O que não concordo e não acho que deveria ser assim, por isso apontei nos áudios.

## 01a2892d-4cc5-7267-8d36-6605589cccc5

- at: `2026-12-18T12:42:57.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/eL9afvnuYiyPQdjCkIlwUmZKGrHhTsBg4761-image.png`

## 01a2892d-25e9-71e1-85bf-ea687f77a070

- at: `2026-12-18T12:42:47.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/OjkC6JgGqf8S39KQbV7UWPIyNchBuamxFXvo-image.png`

## 01a2892c-e664-716a-bcbd-2e8c83e64ab6

- at: `2026-12-18T12:42:30.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/GnSbmVul5PtdhrvUCKp1I73DfTHoa4e0NQMj-image.png`

## 01a2892c-ae2f-7263-b4ad-b51adde01a2d

- at: `2026-12-18T12:42:16.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/9iN8vdfhXxqa7mWB5tjGPIsrlYnS62ke0yVb-image.png`

## 01a2892c-7502-7343-91bc-190a9e501f0b

- at: `2026-12-18T12:42:01.000000Z`
- by: Davi Torelli
- type: `1`

Revisei estritamente algumas coisas referente a código, padrão e organização

## 01a2892c-2348-72e4-b5cf-7f961f550640

- at: `2026-12-18T12:41:40.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Davi Torelli</s> para <b>vazio</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a285cb-08c8-7324-a159-4f0827f6e93d

- at: `2026-12-17T20:56:45.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Davi Torelli, Matheus Andrade</s> para <b>Davi Torelli</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a285ca-d620-7111-a7ef-56bff3fa856f

- at: `2026-12-17T20:56:32.000000Z`
- by: —
- type: `1`

Card movido para QA/CR. Revisores:

<u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>, <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a285ca-d5e5-7207-ba40-81643aa716d5

- at: `2026-12-17T20:56:32.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Locav</b> alterado. Ação de: Sistema. Automação: #1378 - [LCV] Movido de Etapa - QA/CR

## 01a285ca-c5ce-730f-9053-4381ffbeba71

- at: `2026-12-17T20:56:28.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a285c9-7eb3-7054-ae70-dad36406088f

- at: `2026-12-17T20:55:04.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavFront/pull/326</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2853d-83e3-72ad-81cf-4e514c50c66b

- at: `2026-12-17T18:22:10.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavApi/pull/222</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28523-fd51-73ba-bccd-e7f8221ab13c

- at: `2026-12-17T17:54:18.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a11cf2-7f86-72e7-b1ac-2c4973bfd29f

- at: `2026-10-08T19:16:56.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Web</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019e5f6a-534a-72f0-b9fd-0fa46ff095d7

- at: `2026-05-25T13:54:24.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 019df449-536a-720a-8d80-0603faf5b488

- at: `2026-05-04T18:38:59.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Backlog</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 019df445-9861-73c3-aef2-efbc60531f82

- at: `2026-05-04T18:34:54.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 019c95c3-aead-7157-93f2-e84489954fe6

- at: `2026-02-25T17:05:55.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfa7e-3853-71bc-820f-ff09da6be92f

- at: `2026-01-26T13:28:54.000000Z`
- by: —
- type: `1`

Removida a etiqueta <b>Manutenção</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfa7e-3531-738f-bf4e-ab899b107c7f

- at: `2026-01-26T13:28:53.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Feature</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfa77-601d-70c5-824e-f4e6536e18ce

- at: `2026-01-26T13:21:26.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfa77-54a8-7110-b593-02e43d4defbd

- at: `2026-01-26T13:21:23.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Davi Torelli, Matheus Andrade</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfa77-36a1-7098-8873-3710ad3cb768

- at: `2026-01-26T13:21:15.000000Z`
- by: —
- type: `1`

Status <b>Documentado</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfa76-efdb-706f-8006-af64a03e7cbe

- at: `2026-01-26T13:20:57.000000Z`
- by: Davi Torelli
- type: `1`

e também o botão de 'ver'.

## 019bfa76-7a4b-708d-a7a1-56e28b9af77d

- at: `2026-01-26T13:20:27.000000Z`
- by: Davi Torelli
- type: `1`

Na lista, vamos apresentar:<br>- código<br>- tipo (se é pedido, cobrança, devolução ou indenização)<br>- valor total<br>- data início/data fim<br>- valor proporcional (que é o cálculo feito acima)

## 019bfa75-9bab-72d4-bfec-ecf38044fffb

- at: `2026-01-26T13:19:30.000000Z`
- by: Davi Torelli
- type: `1`

Nessa tela, deve ser apresentada uma lista de:<br>PEDIDO, COBRANÇA, INDENIZAÇÃO, DEVOLUÇÃO (pois tem frete)<br>todos os itens acima, movimentam dinheiro dentro do software

## 019bfa74-9352-7149-9b0b-b74d5cda3cf5

- at: `2026-01-26T13:18:22.000000Z`
- by: Davi Torelli
- type: `1`

O período contado por mês, então o seletor deve ter:<br><br>Janeiro<br>Fevereiro<br>Março<br><br>assim por diante

## 019bfa72-c161-7271-a398-dd1538e0cb61

- at: `2026-01-26T13:16:23.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>2</s> para <b>13</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfa72-c0f6-71a4-ac9e-d29799ab2e28

- at: `2026-01-26T13:16:23.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfa72-08b3-7046-bb86-e61d0fa0535c

- at: `2026-01-26T13:15:35.000000Z`
- by: Davi Torelli
- type: `1`

Como pegar essa periodicidade?<br>cálculo:<br><br>valor total (incluso o valor do frete) / (data início - data fim) = valor diário da cobrança/pedido<br><br>em seguida, pegar a qtd de dias que o pedido/cobrança está contando no mês<br>então seguindo o exemplo acima.<br>O relatório é de Março: ele deve contar do dia 01 até o dia 15 apenas, que seriam 15 dias<br>então a conta fica:::: valor diário da cobrança/pedido * qtd. de dias&nbsp;

## 019b9de3-75ee-7090-b711-5abb3cbdbfa8

- at: `2026-01-08T13:54:48.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 019b9b1a-9cd9-70df-a2a6-8cbcf2fa6fb5

- at: `2026-01-08T00:56:11.000000Z`
- by: —
- type: `1`

Removida a etiqueta <b>Urgente</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019b9b1a-95cd-70a1-989f-2e064ca949f5

- at: `2026-01-08T00:56:09.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Urgente</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019b9b1a-6475-738f-b686-e80b866fbb7e

- at: `2026-01-08T00:55:56.000000Z`
- by: —
- type: `1`

Removida a etiqueta <b>Prioridade</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019b9b19-5448-7147-b8b4-c141cfc5d25c

- at: `2026-01-08T00:54:47.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Backlog</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019817f8-70fe-726a-825b-2d37a94b1660

- at: `2025-07-17T10:40:14.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Planejamento</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 9f3dbfa9-5124-4209-ac6f-734db4160c3e

- at: `2025-06-25T18:19:33.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Prioridade</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 9f2d2d31-0418-4faa-a0f2-e4d171c677c8

- at: `2025-06-17T12:36:45.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>BackLog</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 9ecaff6a-336f-415f-b932-77bfd017dc5f

- at: `2025-04-29T17:17:37.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 9e8648b1-72d7-4a1b-8b0f-6e7875af8826

- at: `2025-03-26T13:30:23.000000Z`
- by: —
- type: `1`

Removida a etiqueta <b>Ideia</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 9e82aaba-1844-49fe-9efa-97399991d535

- at: `2025-03-24T18:21:12.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>BackLog</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 9e82aab5-88f2-4287-8a7f-f054977f1597

- at: `2025-03-24T18:21:09.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Ideia</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 9e82aab2-6875-4e92-a557-98ce8a55bdb4

- at: `2025-03-24T18:21:07.000000Z`
- by: —
- type: `1`

Removida a etiqueta <b>Sprint 3</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 9e65edf2-7da8-46d3-9b76-2d35364a0d14

- at: `2025-03-10T11:30:09.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 9e5bd426-2f76-4902-baa2-cdce1821500d

- at: `2025-03-05T10:59:44.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>2</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 9e3e375a-e3d6-47f3-b289-ca61524341bf

- at: `2025-02-18T17:42:18.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Manutenção</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 9e3e3759-5520-4d91-8afc-a053b3df2991

- at: `2025-02-18T17:42:17.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Sprint 3</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 9e3e36fd-5ac1-40ef-b2a3-fd75af841e06

- at: `2025-02-18T17:41:17.000000Z`
- by: Allan Contessoto
- type: `1`

Fazer proporcional os pedidos: Exemplo pedido feito no dia 15/02 e vai até 15/03 e o valor total é 10.000,00. 5k fica para 15 dias de fevereiro e 5K entro no mês de março referente a 15 dias tbm

## 9e3e369f-ddae-4b1d-973f-5e5a08111b96

- at: `2025-02-18T17:40:16.000000Z`
- by: Allan Contessoto
- type: `1`

Todas as cobranças feitas dentro do mes

## 9e3e3689-ea25-492d-9c83-378cad84d213

- at: `2025-02-18T17:40:01.000000Z`
- by: Allan Contessoto
- type: `1`

Criar relatório contabil para eles verem as movimentações financeiras do mês&nbsp;

## 9e3e3668-d86b-4ab8-9243-7fd92fde82cb

- at: `2025-02-18T17:39:40.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>BackLog</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 9e3e3668-bfb2-468e-9700-b1d258a6b32f

- at: `2025-02-18T17:39:39.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>
