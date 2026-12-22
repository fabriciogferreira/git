# Media — LCV-38

_filter=default · 37 items_

## 01a29e59-e6b3-72d8-b2a2-baf9f701961d

- at: `2026-12-22T15:23:41.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Fabrício G. Ferreiraa</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a29dd2-84d2-731c-a948-ec3d07a65ff4

- at: `2026-12-22T12:55:49.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>https://github.com/enterscience/LocavFront/pull/326</s> para <b>https://github.com/enterscience/LocavApi/pull/226</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a29dd2-84b0-7386-bb82-9e6618e1aa10

- at: `2026-12-22T12:55:49.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>https://github.com/enterscience/LocavApi/pull/222</s> para <b>https://github.com/enterscience/LocavFront/pull/330</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28934-e8e4-7227-9ab8-6957887f44a0

- at: `2026-12-18T12:51:15.000000Z`
- by: Davi Torelli
- type: `1`

# **Observação (importante)**

Não testei nenhuma funcionalidade nesses PRs. Acho fora de mão por estar tudo misturado e também tiveram MUITAS alterações por conta da refatoração. Não estou disposto a pegar tamanha responsabilidade, então deixo avisado aqui que não vou mexer.

Sugiro que o Allan faça os testes em validação e avalie correções diretamente com o Juca. Mas não vou mexer.

## 01a28933-fe3d-73db-98bf-cf01b34e517f

- at: `2026-12-18T12:50:15.000000Z`
- by: Davi Torelli
- type: `1`

<u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a28931-ff79-72cb-ade5-f2c1c322df58

- at: `2026-12-18T12:48:04.000000Z`
- by: Davi Torelli
- type: `1`

# Observação (importante)

## 01a28931-edd7-7058-8353-2034508ed5c7

- at: `2026-12-18T12:48:00.000000Z`
- by: Davi Torelli
- type: `1`

Dessa forma, passei pra ele arrumar estritamente o **ponto 3** (porque conflita com o que já foi feito) e ver o que fazer do restante. Não vou olhar a correção que for aplicada, apenas vou sugerir e pode ser corrigido caso o Juca queira e ache necessário.

## 01a28931-141e-72ed-ae0f-0e286af4568f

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

## 01a2892d-4ba6-7245-839d-39f9bcbaeec4

- at: `2026-12-18T12:42:56.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/Oq9K0DLwjzeBTuxSX6cAyimbvPgtQkrIl5EV-image.png`

## 01a2892d-249e-7139-b8d3-83d79c38994b

- at: `2026-12-18T12:42:46.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/doXYxWBpDI5RMavU49GEHgyilefcw2807tqN-image.png`

## 01a2892c-e531-711b-9dd7-bc5f458c60b2

- at: `2026-12-18T12:42:30.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/4FYja0My8lPxXRoEeDpuZtdOszB1S9TGbIwc-image.png`

## 01a2892c-acb5-7304-9e76-0488a9b99b7c

- at: `2026-12-18T12:42:16.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/Jecql1nPZKk3RQT7FdDWopGfm4vjurOHb6E0-image.png`

## 01a2892c-72da-72ec-85af-ac676350d298

- at: `2026-12-18T12:42:01.000000Z`
- by: Davi Torelli
- type: `1`

Revisei estritamente algumas coisas referente a código, padrão e organização

## 01a285ca-d2a8-7148-b876-c2e684783483

- at: `2026-12-17T20:56:31.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Locav</b> alterado. Ação de: Sistema. Automação: #1378 - [LCV] Movido de Etapa - QA/CR

## 01a285ca-8ea3-7299-a49d-7e736d4eacd0

- at: `2026-12-17T20:56:14.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a285c9-bfc0-7225-b164-ac91e19ebb6a

- at: `2026-12-17T20:55:21.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavFront/pull/326</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2853d-d572-706a-a16c-d11568a5c6ab

- at: `2026-12-17T18:22:31.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavApi/pull/222</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28434-cb96-7178-bd13-b3544efab491

- at: `2026-12-17T13:33:02.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Davi Torelli</s> para <b>vazio</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a283ed-1632-729f-bf70-d7efaa7f4a8b

- at: `2026-12-17T12:14:42.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Matheus Andrade</s> para <b>Davi Torelli</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a283eb-f472-7266-9482-2e997f59e6ec

- at: `2026-12-17T12:13:28.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a25c36-3bd4-7111-b7b3-0494140ae7a5

- at: `2026-12-09T19:09:47.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a25c35-fd92-73a2-ba61-5b75287f6fa1

- at: `2026-12-09T19:09:31.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Matheus Andrade</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a25c35-d7cf-7285-b21d-ecac1b114909

- at: `2026-12-09T19:09:22.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>5</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21ce6-5c79-7055-8e4e-665827c6e129

- at: `2026-11-27T12:06:28.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21ce6-5c49-71f6-a061-ec03ba298947

- at: `2026-11-27T12:06:28.000000Z`
- by: —
- type: `1`

Projeto pai <b>Perfil do cliente - Adicionar forma de pagamento</b> vinculado. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21ce3-6557-71e8-a8f4-fd7cf7deabca

- at: `2026-11-27T12:03:14.000000Z`
- by: —
- type: `1`

Status <b>Documentado</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21ce3-4e76-7002-8be3-9caf659d1f5a

- at: `2026-11-27T12:03:08.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Web</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21ce3-493f-71fc-9b66-2c1784bc9ae4

- at: `2026-11-27T12:03:07.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Feature</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cdc-6032-7339-bf4c-78d6db7b961f

- at: `2026-11-27T11:55:34.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cdc-5fbb-7285-b0ec-5434250df76d

- at: `2026-11-27T11:55:34.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cdc-5f17-7312-95c2-6160f78c27b1

- at: `2026-11-27T11:55:34.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cdc-5f0f-7072-a6a4-2297d897f90b

- at: `2026-11-27T11:55:34.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cdc-5f06-72dc-bbd8-ee040dd7d6ab

- at: `2026-11-27T11:55:34.000000Z`
- by: —
- type: `1`

Desvinculado do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cdc-5ef5-7342-8b8c-3460e750c633

- at: `2026-11-27T11:55:34.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cdc-5ec7-7120-afe0-317a0392a460

- at: `2026-11-27T11:55:33.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - boilerplate</b> alterado. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cdc-5ebf-7352-acec-eca94c34625f

- at: `2026-11-27T11:55:33.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Feature</b> do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cdc-5eb6-739c-8856-0d7ac799f964

- at: `2026-11-27T11:55:33.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>
