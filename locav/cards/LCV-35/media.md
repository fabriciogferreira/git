# Media — LCV-35

_filter=default · 24 items_

## 01a28934-e887-73b6-8854-fc1a2a7707bb

- at: `2026-12-18T12:51:15.000000Z`
- by: Davi Torelli
- type: `1`

# **Observação (importante)**

Não testei nenhuma funcionalidade nesses PRs. Acho fora de mão por estar tudo misturado e também tiveram MUITAS alterações por conta da refatoração. Não estou disposto a pegar tamanha responsabilidade, então deixo avisado aqui que não vou mexer.

Sugiro que o Allan faça os testes em validação e avalie correções diretamente com o Juca. Mas não vou mexer.

## 01a28933-fd6f-703c-b73a-0e1a8ee1c7d7

- at: `2026-12-18T12:50:15.000000Z`
- by: Davi Torelli
- type: `1`

<u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a28931-ff1c-733a-8f04-14b2aa96b219

- at: `2026-12-18T12:48:04.000000Z`
- by: Davi Torelli
- type: `1`

# Observação (importante)

Não testei nenhuma funcionalidade nesses PRs. Acho fora de mão por estar tudo misturado e também tiveram MUITAS alterações por conta da refatoração. Não estou disposto a pegar tamanha responsabilidade, então deixo avisado aqui que não vou mexer.

Sugiro que o Allan faça os testes em validação e avalie correções diretamente com o Juca. Mas não vou mexer.

## 01a28931-ecd7-7352-b50c-05874d63ccde

- at: `2026-12-18T12:48:00.000000Z`
- by: Davi Torelli
- type: `1`

Dessa forma, passei pra ele arrumar estritamente o **ponto 3** (porque conflita com o que já foi feito) e ver o que fazer do restante. Não vou olhar a correção que for aplicada, apenas vou sugerir e pode ser corrigido caso o Juca queira e ache necessário.

## 01a28931-13b4-7060-b6d3-5e6f2d86be98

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

## 01a2892d-4ac9-73bd-a6c1-31de4a281aa3

- at: `2026-12-18T12:42:56.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/PGDTHML51OzFEXkwmr4poqsycZn6AbfvaK7x-image.png`

## 01a2892d-23ac-71f2-884c-6573db46972f

- at: `2026-12-18T12:42:46.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/JtNiOKbDLYAa0PumzcTMk32go9E6QXpfvqxW-image.png`

## 01a2892c-e440-7297-9128-bcc123de4f1f

- at: `2026-12-18T12:42:30.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/h3vijKAmlL1cneETpxSzYMJ89ItuyoPwaGUO-image.png`

## 01a2892c-abbf-7328-9a4e-c878b7fdee31

- at: `2026-12-18T12:42:15.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/ZuibV0qsz1St84OvoNenPR5lBQfaYcW3kjhE-image.png`

## 01a2892c-71c5-7288-b9c2-6b410b07a9dc

- at: `2026-12-18T12:42:01.000000Z`
- by: Davi Torelli
- type: `1`

Revisei estritamente algumas coisas referente a código, padrão e organização

## 01a285ca-4c6c-728c-a622-42700543a224

- at: `2026-12-17T20:55:57.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Locav</b> alterado. Ação de: Sistema. Automação: #1378 - [LCV] Movido de Etapa - QA/CR

## 01a285ca-4bc5-7028-8970-0630f1993c9d

- at: `2026-12-17T20:55:57.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a285ca-074e-71d1-b48b-d210e691f067

- at: `2026-12-17T20:55:39.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavFront/pull/326</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2853e-1986-73f4-93d4-d0c7a4da64af

- at: `2026-12-17T18:22:49.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavApi/pull/222</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28435-0c6e-733c-9158-6245590711b2

- at: `2026-12-17T13:33:18.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Davi Torelli</s> para <b>vazio</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a283ed-fb4f-7227-a348-2fb8696a9b40

- at: `2026-12-17T12:15:41.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Davi Torelli</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2803a-da98-737b-83bb-3697100ff6b5

- at: `2026-12-16T19:01:10.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a26619-986c-73e4-a865-01006803942c

- at: `2026-12-11T17:14:43.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cc1-ef3e-7364-b9dc-e4a039eabdd3

- at: `2026-11-27T11:26:41.000000Z`
- by: —
- type: `1`

Status <b>Documentado</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cc1-d4d0-729f-bd70-6f51fd9cfc0d

- at: `2026-11-27T11:26:34.000000Z`
- by: Allan Contessoto
- type: `1`

Orientação no caderno

## 01a21cc1-9e7a-70b3-a262-9a150f22865d

- at: `2026-11-27T11:26:20.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Web</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cc1-9751-72c7-859f-b7db333046e7

- at: `2026-11-27T11:26:18.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>verificação</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cbe-ad9b-738b-874b-5d7e799732e5

- at: `2026-11-27T11:23:08.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cbe-ad32-71e8-8268-e5137aeb120f

- at: `2026-11-27T11:23:07.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>
