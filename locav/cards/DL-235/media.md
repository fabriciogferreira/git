# Media — DL-235

_filter=default · 44 items_

## 01a29e59-b486-735d-8795-029b04eca102

- at: `2026-12-22T15:23:28.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Fabrício G. Ferreiraa</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a2989d-7837-7361-b018-530979ff6c1d

- at: `2026-12-21T12:39:46.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>https://github.com/enterscience/LocavFront/pull/326</s> para <b>https://github.com/enterscience/LocavApi/pull/224</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2989d-7819-7179-8b6b-167ff244630f

- at: `2026-12-21T12:39:46.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>https://github.com/enterscience/LocavApi/pull/222</s> para <b>https://github.com/enterscience/LocavFront/pull/328</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28934-e808-7349-802e-48522046444e

- at: `2026-12-18T12:51:15.000000Z`
- by: Davi Torelli
- type: `1`

# **Observação (importante)**

Não testei nenhuma funcionalidade nesses PRs. Acho fora de mão por estar tudo misturado e também tiveram MUITAS alterações por conta da refatoração. Não estou disposto a pegar tamanha responsabilidade, então deixo avisado aqui que não vou mexer.

Sugiro que o Allan faça os testes em validação e avalie correções diretamente com o Juca. Mas não vou mexer.

## 01a28933-fbae-72e0-9646-ec0710478711

- at: `2026-12-18T12:50:15.000000Z`
- by: Davi Torelli
- type: `1`

<u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a28931-fe93-70b3-8ba8-8a4fd2e81d72

- at: `2026-12-18T12:48:04.000000Z`
- by: Davi Torelli
- type: `1`

;

## 01a28931-eb88-70cb-9fae-491defa45063

- at: `2026-12-18T12:47:59.000000Z`
- by: Davi Torelli
- type: `1`

Dessa forma, passei pra ele arrumar estritamente o **ponto 3** (porque conflita com o que já foi feito) e ver o que fazer do restante. Não vou olhar a correção que for aplicada, apenas vou sugerir e pode ser corrigido caso o Juca queira e ache necessário.

## 01a28931-1314-7050-8432-0b9a1b39b5c9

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

## 01a2892d-4935-71a4-a3db-ecc93607fc6e

- at: `2026-12-18T12:42:56.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/InqsaKbyPNHCEFuT9cfWz57hQ14RD6JZ2x3L-image.png`

## 01a2892d-2262-723a-ae60-cd973c19fece

- at: `2026-12-18T12:42:46.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/VBCLRDuv1kjsE5p7yenwGAfOm2iz9MXbH8lS-image.png`

## 01a2892c-e2b2-72a2-91b9-4bee37cf78cd

- at: `2026-12-18T12:42:29.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/uShs7aGUMLFEdq4PDWHxbewvQ6tIXnB8OjA9-image.png`

## 01a2892c-aa71-7377-ae07-3c9027023faa

- at: `2026-12-18T12:42:15.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/7vCigWGc0kl5xrVbPN6s9tRY3K4mhLjywapI-image.png`

## 01a2892c-7132-718e-8c76-edd6cca66c63

- at: `2026-12-18T12:42:00.000000Z`
- by: Davi Torelli
- type: `1`

Revisei estritamente algumas coisas referente a código, padrão e organização

## 01a2892c-1f72-7291-9f48-331dd7920f31

- at: `2026-12-18T12:41:39.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Davi Torelli</s> para <b>vazio</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a285ca-d5f7-702a-a5da-9b46386cfcfe

- at: `2026-12-17T20:56:32.000000Z`
- by: —
- type: `1`

Card movido para QA/CR. Revisores:

<u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a285ca-d5ce-72a7-915b-c36b5fad8586

- at: `2026-12-17T20:56:32.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Locav</b> alterado. Ação de: Sistema. Automação: #1378 - [LCV] Movido de Etapa - QA/CR

## 01a285ca-b901-71fb-913a-73ff90044bf2

- at: `2026-12-17T20:56:25.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a285c9-9079-72db-8a22-b57e370345d2

- at: `2026-12-17T20:55:09.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavFront/pull/326</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2853d-9853-727d-bc34-a8aa3faa637e

- at: `2026-12-17T18:22:16.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavApi/pull/222</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a284ea-c8a0-72c0-8ab6-5df967008256

- at: `2026-12-17T16:51:49.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a11cf2-7e7e-70a5-9382-8f5405269d29

- at: `2026-10-08T19:16:56.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Web</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019e5f6a-861c-72fd-988d-0b64db471f1d

- at: `2026-05-25T13:54:37.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 019df449-0182-7348-aabd-6484510d3d9d

- at: `2026-05-04T18:38:38.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Backlog</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 019df447-fbe2-706f-9596-187602d356cf

- at: `2026-05-04T18:37:31.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 019df447-ace9-70ee-b3cb-ae8a2471a7ee

- at: `2026-05-04T18:37:11.000000Z`
- by: —
- type: `1`

Status <b>Documentado</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 019df447-4320-71ad-a1f2-59cd64e7533e

- at: `2026-05-04T18:36:44.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 019d49f7-0248-706f-a5be-786fed64d5a4

- at: `2026-04-01T16:53:37.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 019d4517-087f-7077-881e-39e234455dfd

- at: `2026-03-31T18:10:30.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreira>

## 019d44c2-52a9-7042-a0f3-3187672a354b

- at: `2026-03-31T16:37:59.000000Z`
- by: —
- type: `1`

Status <b>Em desenvolvimento</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreira>. Automação: #1366 - Dev - Locav-Em andamento

## 019d44c2-5190-73bc-a694-0db23440fc65

- at: `2026-03-31T16:37:58.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreira>

## 019bfb8e-76c3-7168-b928-c76ba33d9fa7

- at: `2026-01-26T18:26:16.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>5</s> para <b>6</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfb20-552d-73f2-82b0-fa8a8473c740

- at: `2026-01-26T16:25:58.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>5</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfb1f-f7c2-706c-b024-c69271834617

- at: `2026-01-26T16:25:34.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Davi Torelli</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfb1f-ea24-7295-ad37-3aca6d25c312

- at: `2026-01-26T16:25:31.000000Z`
- by: —
- type: `1`

Status <b>Documentado</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfb1d-06de-73ad-802e-b7e176f54975

- at: `2026-01-26T16:22:22.000000Z`
- by: Davi Torelli
- type: `1`

UX:&nbsp;<br>- ter as 2 tabelas (pagamentos a receber e recebidos)<br>- ter o seletor por mês + ano<br>- ter um sumário (resumo de tudo que precisa receber em R$ e o que foi pago em R$)

## 019bfb1b-b345-72d1-8fb5-e670c5ad81e7

- at: `2026-01-26T16:20:55.000000Z`
- by: Davi Torelli
- type: `1`

Essa tela: https://locav.dashboard.enterscience.com.br/dashboard/reports/customers-month/a0edb250-1e1f-43db-928e-b40e99e93ee2/2026/1<br>Mostra justamente a mesma lógica, a diferença é que não será baseado em 1 só cliente, e sim em todos os clientes.

## 019bfb1b-56e1-7303-9d6a-a46288054e50

- at: `2026-01-26T16:20:31.000000Z`
- by: Davi Torelli
- type: `1`

Como identificar pagamentos recebidos?<br><br>Você vai usar a tabela de pagamentos, mostrando todos os pagamentos feitos naquele mês (considerando a data de recebimento, não a data de inserção)<br><br>

## 019bfb1a-7cb5-716c-916a-bfbc19cecbea

- at: `2026-01-26T16:19:35.000000Z`
- by: Davi Torelli
- type: `1`

Como&nbsp;identificar&nbsp;pagamentos&nbsp;a&nbsp;receber?<br><br>Seguindo&nbsp;essa&nbsp;ideia:&nbsp;https://locav.dashboard.enterscience.com.br/dashboard/reports/customers-month/a0edb250-1e1f-43db-928e-b40e99e93ee2/2026/1<br>Aqui,&nbsp;listam-se&nbsp;cobranças&nbsp;e&nbsp;pedidos&nbsp;que&nbsp;precisam&nbsp;ser&nbsp;pagos<br>-&nbsp;pedido:&nbsp;baseia-se&nbsp;na&nbsp;'Data&nbsp;Fim'<br>-&nbsp;cobrança:&nbsp;baseia-se&nbsp;na&nbsp;''Data&nbsp;da&nbsp;cobrança'<br><br>Nossa&nbsp;tela&nbsp;nova&nbsp;vai&nbsp;ter&nbsp;basicamente&nbsp;a&nbsp;mesma&nbsp;lógica,&nbsp;a&nbsp;diferença&nbsp;é&nbsp;que&nbsp;não&nbsp;irá&nbsp;se&nbsp;restringir&nbsp;a&nbsp;apenas&nbsp;1&nbsp;cliente,&nbsp;e&nbsp;sim&nbsp;vai&nbsp;mostrar&nbsp;as&nbsp;informações&nbsp;de&nbsp;todos&nbsp;os&nbsp;clientes&nbsp;devedores&nbsp;daquele&nbsp;mês&nbsp;(que&nbsp;ainda&nbsp;não&nbsp;pagaram&nbsp;tudo)<br>ex:&nbsp;o&nbsp;cliente&nbsp;João&nbsp;tem&nbsp;um&nbsp;pedido&nbsp;de&nbsp;R$1000,00&nbsp;que&nbsp;tem&nbsp;a&nbsp;data&nbsp;fim&nbsp;em&nbsp;Janeiro&nbsp;de&nbsp;2026&nbsp;=&nbsp;mostra<br>o&nbsp;mesmo&nbsp;cliente&nbsp;pagou&nbsp;R$600,00&nbsp;=&nbsp;mostra&nbsp;que&nbsp;ele&nbsp;deve&nbsp;R$400,00<br>o&nbsp;mesmo&nbsp;cliente&nbsp;pagou&nbsp;tudo&nbsp;(R$1000,00)&nbsp;=&nbsp;não&nbsp;mostra

## 019bfa7e-1be8-7166-908d-cb0a71a2dd9c

- at: `2026-01-26T13:28:47.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Feature</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfa6c-400d-70eb-bdf0-0d14cb6edea8

- at: `2026-01-26T13:09:16.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/Ipb63oRhBAqlYkyCeDiacdznrmjFwuK7fxJ1-image.png`

## 019bfa6c-3559-735f-b9b8-c8997c113232

- at: `2026-01-26T13:09:14.000000Z`
- by: Davi Torelli
- type: `1`

exemplo:

## 019bfa6c-2d58-7141-93be-4082559e6da9

- at: `2026-01-26T13:09:12.000000Z`
- by: Davi Torelli
- type: `1`

Conceito&nbsp;da&nbsp;tela:<br>-&nbsp;Ter&nbsp;a&nbsp;lista&nbsp;de&nbsp;pagamentos&nbsp;a&nbsp;receber<br>-&nbsp;Por&nbsp;padrão:&nbsp;estou&nbsp;no&nbsp;dia&nbsp;20/01/2026.&nbsp;O&nbsp;seletor&nbsp;deve&nbsp;apontar o mês completo de Janeiro.&nbsp;Então&nbsp;ficaria:&nbsp;01/01/2026&nbsp;-&nbsp;31/01/2026<br>-&nbsp;É&nbsp;um&nbsp;seletor,&nbsp;então&nbsp;posso&nbsp;trocar o mês<br>ex: seleciono fevereiro 2025, março 2025, abril 2025... e assim por diante.

## 019bfa69-d108-7151-b8c6-47abb1b119fc

- at: `2026-01-26T13:06:37.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Não iniciado</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019bfa69-d0d9-71c4-944e-c0b17de50360

- at: `2026-01-26T13:06:37.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>
