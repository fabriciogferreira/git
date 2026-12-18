# Media — LCV-33

_filter=default · 33 items_

## 01a28934-e869-72db-ad2c-8886cdcb2909

- at: `2026-12-18T12:51:15.000000Z`
- by: Davi Torelli
- type: `1`

# **Observação (importante)**

Não testei nenhuma funcionalidade nesses PRs. Acho fora de mão por estar tudo misturado e também tiveram MUITAS alterações por conta da refatoração. Não estou disposto a pegar tamanha responsabilidade, então deixo avisado aqui que não vou mexer.

Sugiro que o Allan faça os testes em validação e avalie correções diretamente com o Juca. Mas não vou mexer.

## 01a28933-fd23-70b6-9187-b3893b3a8068

- at: `2026-12-18T12:50:15.000000Z`
- by: Davi Torelli
- type: `1`

<u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a28931-fef9-72a6-aec4-ee06efcf1cc4

- at: `2026-12-18T12:48:04.000000Z`
- by: Davi Torelli
- type: `1`

# Observação (importante)

## 01a28931-ebf3-7381-84a3-2ec3d16cc0e4

- at: `2026-12-18T12:47:59.000000Z`
- by: Davi Torelli
- type: `1`

Dessa forma, passei pra ele arrumar estritamente o **ponto 3** (porque conflita com o que já foi feito) e ver o que fazer do restante. Não vou olhar a correção que for aplicada, apenas vou sugerir e pode ser corrigido caso o Juca queira e ache necessário.

## 01a28931-1390-73c6-845e-67e3fc02e3e2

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

## 01a2892d-4a70-725d-b099-f7975cb73681

- at: `2026-12-18T12:42:56.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/F1btT0KvGC54pm87Q9huEsRHzNUodaOyinXI-image.png`

## 01a2892d-235e-7182-b08d-16467183b97c

- at: `2026-12-18T12:42:46.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/wdLQP1Uz0aSWeZHjgqI9hK8634ylVcXRxstT-image.png`

## 01a2892c-e3f1-719d-9c35-381e05e020c2

- at: `2026-12-18T12:42:30.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/y74X13tkleqnDSBAF8WQmz50rPRfdpvu9bNw-image.png`

## 01a2892c-ab6c-711f-a965-2ca8b9f19632

- at: `2026-12-18T12:42:15.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/M4YkPXhwgOo5TlfrRFySVnA0m2EtqWNxDb7j-image.png`

## 01a2892c-71a5-709e-a77c-01af4a24bb19

- at: `2026-12-18T12:42:00.000000Z`
- by: Davi Torelli
- type: `1`

Revisei estritamente algumas coisas referente a código, padrão e organização

## 01a285ca-403c-70d4-9606-161f5be5d5f4

- at: `2026-12-17T20:55:54.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Locav</b> alterado. Ação de: Sistema. Automação: #1378 - [LCV] Movido de Etapa - QA/CR

## 01a285ca-3f66-708f-8b49-6f044f9c92d4

- at: `2026-12-17T20:55:53.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a285ca-15a2-723b-a454-bd44c18db4bd

- at: `2026-12-17T20:55:43.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavFront/pull/326</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2853e-25f4-72a0-a6ed-178b0d16e795

- at: `2026-12-17T18:22:52.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavApi/pull/222</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28435-003e-7295-b90a-b3d9d793b9e1

- at: `2026-12-17T13:33:15.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Davi Torelli</s> para <b>vazio</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a283ee-3609-70ab-aa8b-4e4db3af942a

- at: `2026-12-17T12:15:56.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Davi Torelli</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2801e-62f9-7271-9fa9-95ecfba24db3

- at: `2026-12-16T18:30:04.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a27599-6fb9-7109-ab1a-a31c3c10cdc7

- at: `2026-12-14T17:28:39.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a1c027-e2bd-734b-8442-9f4fa77b32f2

- at: `2026-11-09T11:53:21.000000Z`
- by: —
- type: `1`

Status <b>Documentado</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a188ed-6502-7036-bc79-aecead646727

- at: `2026-10-29T18:30:21.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Melhoria</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a188ed-5c0c-7158-9e75-a2e3bf0118b8

- at: `2026-10-29T18:30:19.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Web</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a188ed-539a-731a-9c6d-ced967640f8d

- at: `2026-10-29T18:30:17.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Manutenção</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a188ed-4ac2-73a6-9242-f4fd96c92ade

- at: `2026-10-29T18:30:14.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Urgente</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a188e9-222a-7065-8fd4-b25b61055a56

- at: `2026-10-29T18:25:42.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a188e9-21e4-73d5-8e95-a47f74931cd9

- at: `2026-10-29T18:25:42.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a188e9-201f-7369-a0c9-703dd6f7c532

- at: `2026-10-29T18:25:41.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a188e9-2013-726b-8b61-305ad9779bb9

- at: `2026-10-29T18:25:41.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a188e9-2007-71bf-b539-537d7114d553

- at: `2026-10-29T18:25:41.000000Z`
- by: —
- type: `1`

Desvinculado do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a188e9-1ffb-70ce-8412-e11d4e6ab242

- at: `2026-10-29T18:25:41.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a188e9-1ff0-7206-b4a8-602b2b3f46bd

- at: `2026-10-29T18:25:41.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a188e9-1fe4-72f6-9b94-4c665b3738c2

- at: `2026-10-29T18:25:41.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Melhoria</b> do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a188e9-1fc9-730b-b907-abe7d76e4f09

- at: `2026-10-29T18:25:41.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Backlog</b> do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a188e9-1fbd-70a3-b1b7-45ef0ed885da

- at: `2026-10-29T18:25:41.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>
