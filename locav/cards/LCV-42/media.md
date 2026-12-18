# Media — LCV-42

_filter=default · 34 items_

## 01a28934-e941-70f4-8d9e-ae9d53ad3c58

- at: `2026-12-18T12:51:15.000000Z`
- by: Davi Torelli
- type: `1`

# **Observação (importante)**

Não testei nenhuma funcionalidade nesses PRs. Acho fora de mão por estar tudo misturado e também tiveram MUITAS alterações por conta da refatoração. Não estou disposto a pegar tamanha responsabilidade, então deixo avisado aqui que não vou mexer.

Sugiro que o Allan faça os testes em validação e avalie correções diretamente com o Juca. Mas não vou mexer.

## 01a28933-ff28-70f0-abfb-aa8629b0feef

- at: `2026-12-18T12:50:15.000000Z`
- by: Davi Torelli
- type: `1`

<u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a28932-0014-73ad-a8b6-209d1d7071ab

- at: `2026-12-18T12:48:05.000000Z`
- by: Davi Torelli
- type: `1`

# Observação (importante)

## 01a28931-ee67-720d-96e1-871638cdab47

- at: `2026-12-18T12:48:00.000000Z`
- by: Davi Torelli
- type: `1`

Dessa forma, passei pra ele arrumar estritamente o **ponto 3** (porque conflita com o que já foi feito) e ver o que fazer do restante. Não vou olhar a correção que for aplicada, apenas vou sugerir e pode ser corrigido caso o Juca queira e ache necessário.

## 01a28931-1496-7359-9232-c105613c7826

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

## 01a2892d-4c7d-7335-a1a4-ec80a3f76d3b

- at: `2026-12-18T12:42:57.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/oRrXDqJUctfebMu2OndwhTy6B81iLgj7C9NI-image.png`

## 01a2892d-2597-7234-b833-0ebb4392aa76

- at: `2026-12-18T12:42:47.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/ZdPyo53WRgI9Ss4HA6GYMmaibBQhOKEvFlJx-image.png`

## 01a2892c-e618-73c9-9e04-988a28304b8d

- at: `2026-12-18T12:42:30.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/Nf7Dh1I4XmayOABkWVCtq59ubwlzLsnFegxr-image.png`

## 01a2892c-adc3-7148-a5ec-a6a0deeaf0bd

- at: `2026-12-18T12:42:16.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/8I7jm4sZXapDYw9cBxirCnHoPfKt5ONLu2GE-image.png`

## 01a2892c-7490-7323-8968-fb938736754b

- at: `2026-12-18T12:42:01.000000Z`
- by: Davi Torelli
- type: `1`

Revisei estritamente algumas coisas referente a código, padrão e organização

## 01a285ca-8433-726f-9bb4-5071f70774f2

- at: `2026-12-17T20:56:11.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a285c9-cf73-724d-bacb-5e9bf1296f9d

- at: `2026-12-17T20:55:25.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavFront/pull/326</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2853d-e2ae-72a5-a0f1-37eebbcb455e

- at: `2026-12-17T18:22:35.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavApi/pull/222</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28434-cc62-72ee-a779-fc35f657cc6a

- at: `2026-12-17T13:33:02.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Davi Torelli</s> para <b>vazio</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a2808e-7c18-73c5-afc2-fb8d788ae9af

- at: `2026-12-16T20:32:31.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2808b-e5ef-71bf-9969-08543e60d9ef

- at: `2026-12-16T20:29:41.000000Z`
- by: —
- type: `1`

Card movido para correção. Resolver:

<u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2808b-e5c2-7006-8594-9218a07e5d12

- at: `2026-12-16T20:29:41.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Locav</b> alterado. Ação de: Sistema. Automação: #2862 - [LCV] Movido de etapa

## 01a2808b-e4e0-70a0-97b4-faf7e2af5060

- at: `2026-12-16T20:29:41.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2807c-7daf-7127-a960-2938eef6e359

- at: `2026-12-16T20:12:52.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a25c32-a34d-7272-b4a1-4f9bbd944687

- at: `2026-12-09T19:05:52.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a25c32-9402-7333-8c07-8ce3cabf92ab

- at: `2026-12-09T19:05:48.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>2</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a25c32-6fd6-7184-bb0d-91a62f2ed3e8

- at: `2026-12-09T19:05:39.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Davi Torelli</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cfc-cd8d-71ad-987e-112b45356834

- at: `2026-11-27T12:30:59.000000Z`
- by: —
- type: `1`

Status <b>Documentado</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cfc-b88b-711d-86d3-3f8d4bbad0c3

- at: `2026-11-27T12:30:54.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Feature</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cfc-b2f3-7301-8fe5-54fbbfbb279f

- at: `2026-11-27T12:30:52.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Web</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cfb-2142-70fd-b031-0bc14cb57dce

- at: `2026-11-27T12:29:09.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cfb-20c6-7287-a308-a47a9dc19308

- at: `2026-11-27T12:29:09.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cfb-1fa8-7371-bdf5-e43f87630c86

- at: `2026-11-27T12:29:09.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cfb-1f99-705f-a81e-75e04bb16c41

- at: `2026-11-27T12:29:09.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cfb-1f8b-70a7-94c7-40fb4a96e250

- at: `2026-11-27T12:29:09.000000Z`
- by: —
- type: `1`

Desvinculado do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cfb-1f7d-70f8-91ef-670961210b68

- at: `2026-11-27T12:29:09.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cfb-1f6e-73f8-a44a-aa700044d3ae

- at: `2026-11-27T12:29:09.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - boilerplate</b> alterado. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cfb-1f60-71fe-ab2d-509022229036

- at: `2026-11-27T12:29:09.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Feature</b> do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cfb-1f51-7312-8a5a-1d5dfaec8b55

- at: `2026-11-27T12:29:09.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>
