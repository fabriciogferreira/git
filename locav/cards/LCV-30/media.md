# Media — LCV-30

_filter=default · 31 items_

## 01a28934-e84a-7135-8ade-03d6cfbbed03

- at: `2026-12-18T12:51:15.000000Z`
- by: Davi Torelli
- type: `1`

# **Observação (importante)**

Não testei nenhuma funcionalidade nesses PRs. Acho fora de mão por estar tudo misturado e também tiveram MUITAS alterações por conta da refatoração. Não estou disposto a pegar tamanha responsabilidade, então deixo avisado aqui que não vou mexer.

Sugiro que o Allan faça os testes em validação e avalie correções diretamente com o Juca. Mas não vou mexer.

## 01a28933-fcc6-7298-bce8-a220d2c1ca38

- at: `2026-12-18T12:50:15.000000Z`
- by: Davi Torelli
- type: `1`

<u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a28931-fed7-72e1-b906-a36d25f48dc9

- at: `2026-12-18T12:48:04.000000Z`
- by: Davi Torelli
- type: `1`

# Observação (importante)

## 01a28931-ebd2-71b6-ab36-c83877f4b582

- at: `2026-12-18T12:47:59.000000Z`
- by: Davi Torelli
- type: `1`

Dessa forma, passei pra ele arrumar estritamente o **ponto 3** (porque conflita com o que já foi feito) e ver o que fazer do restante. Não vou olhar a correção que for aplicada, apenas vou sugerir e pode ser corrigido caso o Juca queira e ache necessário.

## 01a28931-136d-7075-b500-111b012f6ade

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

## 01a2892d-4a0a-71c8-be7b-d5b28428a61e

- at: `2026-12-18T12:42:56.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/z1URDTlQFf6rdVaJgIvq39YcC0MeBmnNtwK5-image.png`

## 01a2892d-2307-7101-9ed7-fdcbfa1c2077

- at: `2026-12-18T12:42:46.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/wQB1GvX5VPrJfghCFE3SU20DYNplnye4auci-image.png`

## 01a2892c-e39a-7241-95bf-ea8b9e014c16

- at: `2026-12-18T12:42:30.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/CFy1PzL3H6n9BKYDsZ4hXVTjSfbegQtArwvo-image.png`

## 01a2892c-ab20-71b0-821a-edefedaebcac

- at: `2026-12-18T12:42:15.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/5P0cUwhGkQ7AWoL9K2dejMIRguSaOtlFniDZ-image.png`

## 01a2892c-7185-7255-902c-707b69d6c829

- at: `2026-12-18T12:42:00.000000Z`
- by: Davi Torelli
- type: `1`

Revisei estritamente algumas coisas referente a código, padrão e organização

## 01a2892c-209a-7147-81a5-76018c8a24db

- at: `2026-12-18T12:41:40.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Davi Torelli</s> para <b>vazio</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a285ca-d36c-714d-ac47-1c91aaaad37f

- at: `2026-12-17T20:56:31.000000Z`
- by: —
- type: `1`

Card movido para QA/CR. Revisores:

<u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a285ca-d2bc-713a-a289-54ef07d97066

- at: `2026-12-17T20:56:31.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Locav</b> alterado. Ação de: Sistema. Automação: #1378 - [LCV] Movido de Etapa - QA/CR

## 01a285ca-9b5f-7232-9112-bf3e675b2f71

- at: `2026-12-17T20:56:17.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a285c9-b0c9-7141-894f-156609bdd4ad

- at: `2026-12-17T20:55:17.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavFront/pull/326</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2853d-c7cc-739f-b6b7-dcaeed9ce6cc

- at: `2026-12-17T18:22:28.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavApi/pull/222</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a284d9-cb6b-70be-8c9d-52726456932b

- at: `2026-12-17T16:33:15.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a284d9-c08a-7254-86ae-6a76146718df

- at: `2026-12-17T16:33:12.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Davi Torelli</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a11cf2-7f4c-7170-848d-faa58c7d6726

- at: `2026-10-08T19:16:56.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Web</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a0fce2-cf88-705c-84d9-603e7afbf970

- at: `2026-10-02T13:51:57.000000Z`
- by: —
- type: `1`

Status <b>Documentado</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a0fce2-7a5a-7016-9fb6-68ce44aaefda

- at: `2026-10-02T13:51:36.000000Z`
- by: Allan Contessoto
- type: `1`

Aguardar início da fase 2 para fazer

## 01a0fce2-3f23-73be-ab13-1b2ced6dc3cb

- at: `2026-10-02T13:51:20.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Feature</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a0fcde-474a-7152-9ef2-5b7c0e9ebc80

- at: `2026-10-02T13:47:00.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a0fcde-4719-7336-a6de-521100c14e95

- at: `2026-10-02T13:47:00.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a0fcde-4197-72ee-bb77-66bb77b344e2

- at: `2026-10-02T13:46:59.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a0fcde-4187-715e-9e2f-382eec3c74cd

- at: `2026-10-02T13:46:59.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a0fcde-4182-70e3-b20b-04adcf562e71

- at: `2026-10-02T13:46:59.000000Z`
- by: —
- type: `1`

Desvinculado do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a0fcde-417d-73ab-86d0-c03a9c6d2703

- at: `2026-10-02T13:46:59.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a0fcde-4175-71d3-b10f-007de081df3f

- at: `2026-10-02T13:46:59.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - boilerplate</b> alterado. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a0fcde-4167-7307-a076-a0f9840be042

- at: `2026-10-02T13:46:59.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Feature</b> do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a0fcde-4160-73f6-8478-8a276af23dc7

- at: `2026-10-02T13:46:59.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>
