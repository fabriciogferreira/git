# Media — LCV-37

_filter=default · 23 items_

## 01a28934-e8c4-73be-8728-3b703cf819e7

- at: `2026-12-18T12:51:15.000000Z`
- by: Davi Torelli
- type: `1`

# **Observação (importante)**

Não testei nenhuma funcionalidade nesses PRs. Acho fora de mão por estar tudo misturado e também tiveram MUITAS alterações por conta da refatoração. Não estou disposto a pegar tamanha responsabilidade, então deixo avisado aqui que não vou mexer.

Sugiro que o Allan faça os testes em validação e avalie correções diretamente com o Juca. Mas não vou mexer.

## 01a28933-fdfa-714d-a868-e4ed9c437f33

- at: `2026-12-18T12:50:15.000000Z`
- by: Davi Torelli
- type: `1`

<u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a28931-ff5a-733c-8629-c06f4a52247e

- at: `2026-12-18T12:48:04.000000Z`
- by: Davi Torelli
- type: `1`

# Observação (importante)

## 01a28931-eda6-70e1-9c9f-60122560bf2e

- at: `2026-12-18T12:48:00.000000Z`
- by: Davi Torelli
- type: `1`

Dessa forma, passei pra ele arrumar estritamente o **ponto 3** (porque conflita com o que já foi feito) e ver o que fazer do restante. Não vou olhar a correção que for aplicada, apenas vou sugerir e pode ser corrigido caso o Juca queira e ache necessário.

## 01a28931-13fa-7086-8c9c-72116a6a75fe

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

## 01a2892d-4b5b-715f-9a7f-aa019c61952e

- at: `2026-12-18T12:42:56.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/VS6TE2uo109Jm45BhfUYXdnMxRPFiOK7Wrqz-image.png`

## 01a2892d-244b-7123-8dd9-c9645f8d8c58

- at: `2026-12-18T12:42:46.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/iULQIlP5Gck1D3qZoVEObHsxyXNjAzTv79Mn-image.png`

## 01a2892c-e4e3-71a4-99f5-8e75272ca331

- at: `2026-12-18T12:42:30.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/sF7xfizHwBaK3ujJyb0pEkXvcdV4hZlONG9I-image.png`

## 01a2892c-ac62-7082-ae87-53c627534ae8

- at: `2026-12-18T12:42:16.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/EVpBK4wuyN90o5PdDfmar12UkTCbxqvWnOtM-image.png`

## 01a2892c-723f-70a3-814f-9f09b2760815

- at: `2026-12-18T12:42:01.000000Z`
- by: Davi Torelli
- type: `1`

Revisei estritamente algumas coisas referente a código, padrão e organização

## 01a285ca-5a09-725c-b3cc-7b8c1a6ab970

- at: `2026-12-17T20:56:00.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Locav</b> alterado. Ação de: Sistema. Automação: #1378 - [LCV] Movido de Etapa - QA/CR

## 01a285ca-594d-70cc-b156-938e8d6ac7f8

- at: `2026-12-17T20:56:00.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a285c9-fa41-709f-820b-66301648d462

- at: `2026-12-17T20:55:36.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavFront/pull/326</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2853e-0afd-72c7-a541-2bf85f562f44

- at: `2026-12-17T18:22:45.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavApi/pull/222</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28434-cdd3-706b-b445-76ed1f418354

- at: `2026-12-17T13:33:02.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Davi Torelli</s> para <b>vazio</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a283ed-c3df-71be-8708-6591c3b61c35

- at: `2026-12-17T12:15:27.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Davi Torelli</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28042-51f1-701e-be3b-61311dd64e82

- at: `2026-12-16T19:09:19.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a26619-6aef-7362-8b4a-671bf91d049d

- at: `2026-12-11T17:14:31.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cd9-d3a6-7138-8c23-e7f6c1810035

- at: `2026-11-27T11:52:47.000000Z`
- by: —
- type: `1`

Status <b>Documentado</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cd9-bc7c-73b9-9a5e-7ffdda5531cb

- at: `2026-11-27T11:52:41.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>verificação</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cd9-b25e-7304-a617-1aeb8ea9e252

- at: `2026-11-27T11:52:38.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Web</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cd8-d4dc-715d-9890-92946d3cbb2f

- at: `2026-11-27T11:51:42.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cd8-d46c-701d-bfc4-36596687cbf5

- at: `2026-11-27T11:51:41.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>
