# Media — LCV-40

_filter=default · 31 items_

## 01a28934-e903-7137-a4a9-376fd0e508b5

- at: `2026-12-18T12:51:15.000000Z`
- by: Davi Torelli
- type: `1`

# **Observação (importante)**

Não testei nenhuma funcionalidade nesses PRs. Acho fora de mão por estar tudo misturado e também tiveram MUITAS alterações por conta da refatoração. Não estou disposto a pegar tamanha responsabilidade, então deixo avisado aqui que não vou mexer.

Sugiro que o Allan faça os testes em validação e avalie correções diretamente com o Juca. Mas não vou mexer.

## 01a28933-fe90-7039-bbe6-dc719c0f09f6

- at: `2026-12-18T12:50:15.000000Z`
- by: Davi Torelli
- type: `1`

<u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a28931-ffa2-70dd-80f3-2d1636d9a0be

- at: `2026-12-18T12:48:05.000000Z`
- by: Davi Torelli
- type: `1`

# Observação (importante)

## 01a28931-ee17-70c0-9380-0c6b638a9aac

- at: `2026-12-18T12:48:00.000000Z`
- by: Davi Torelli
- type: `1`

Dessa forma, passei pra ele arrumar estritamente o **ponto 3** (porque conflita com o que já foi feito) e ver o que fazer do restante. Não vou olhar a correção que for aplicada, apenas vou sugerir e pode ser corrigido caso o Juca queira e ache necessário.

## 01a28931-1442-706b-88ca-35b8b3402678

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

## 01a2892d-4bec-7031-90e6-446424b88790

- at: `2026-12-18T12:42:56.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/mIuPnFHthb5KfJTVeMQXlEBY7OL8326NCy9q-image.png`

## 01a2892d-24ee-70af-a5a1-5d2ed883b4f3

- at: `2026-12-18T12:42:46.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/USiWcZKTgt8DzjEhNFMVO0Amq3Cu27GLek61-image.png`

## 01a2892c-e57c-7146-b14a-f3199a02e6f1

- at: `2026-12-18T12:42:30.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/r2o8zKmN6t9QscXqdukGTECnbV4FvSHhW5yJ-image.png`

## 01a2892c-ad04-70e3-8666-56493de6edd3

- at: `2026-12-18T12:42:16.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/6A2Kfm3sEyelgiZu84PptqVhTz9IXkdaY0Uw-image.png`

## 01a2892c-735b-72ff-a8ad-41ba9262d2e3

- at: `2026-12-18T12:42:01.000000Z`
- by: Davi Torelli
- type: `1`

Revisei estritamente algumas coisas referente a código, padrão e organização

## 01a285ca-3460-712e-93d3-4ac1ed95ab24

- at: `2026-12-17T20:55:51.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Locav</b> alterado. Ação de: Sistema. Automação: #1378 - [LCV] Movido de Etapa - QA/CR

## 01a285ca-3349-702c-8b4f-da76680b9360

- at: `2026-12-17T20:55:50.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a285ca-2386-729b-94cd-763fb0be99e8

- at: `2026-12-17T20:55:46.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavFront/pull/326</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2853e-3677-726f-9041-5498891a9a4c

- at: `2026-12-17T18:22:56.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavApi/pull/222</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28434-f45d-730e-80b9-cfe42e3f6112

- at: `2026-12-17T13:33:12.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Davi Torelli</s> para <b>vazio</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a283ee-86d0-73ee-958b-125b4b18b7dd

- at: `2026-12-17T12:16:17.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Davi Torelli</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2801e-6c4a-73d0-9748-8c0530ade723

- at: `2026-12-16T18:30:07.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a27599-5dea-72fa-8faf-b6332cfe91e0

- at: `2026-12-14T17:28:35.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21ced-4214-709f-bac2-d85b138715ea

- at: `2026-11-27T12:14:00.000000Z`
- by: —
- type: `1`

Status <b>Documentado</b> do funil <b>Dev - Locav</b> alterado. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21ced-2d9b-73ff-bfc6-754264f3b13d

- at: `2026-11-27T12:13:55.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Melhoria</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21ced-2882-70a8-9907-607d255976e8

- at: `2026-11-27T12:13:54.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Web</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cea-067c-713b-86c6-54a0ce789dab

- at: `2026-11-27T12:10:28.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cea-05e8-7055-a067-1d37116eb0d7

- at: `2026-11-27T12:10:28.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Locav</b>. Ação de: <u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a21cea-0510-71c8-a563-9c4d165ec896

- at: `2026-11-27T12:10:28.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cea-0502-706c-898b-8fcf00180c35

- at: `2026-11-27T12:10:28.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cea-04f4-71d5-ab55-0294eb698abc

- at: `2026-11-27T12:10:28.000000Z`
- by: —
- type: `1`

Desvinculado do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cea-04e6-704e-8c56-f280578f9856

- at: `2026-11-27T12:10:28.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cea-04d8-72b6-ba01-cd91b1c5f6da

- at: `2026-11-27T12:10:28.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cea-04ca-72c6-8583-6f0517184d4b

- at: `2026-11-27T12:10:28.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Melhoria</b> do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cea-04bc-721f-9234-0694adc58697

- at: `2026-11-27T12:10:28.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Backlog</b> do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a21cea-04ad-7297-9414-5c38a9843d53

- at: `2026-11-27T12:10:28.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>
