# Media — LCV-14

_filter=default · 35 items_

## 01a29e59-a0ba-7298-b9da-32092801f6ab

- at: `2026-12-22T15:23:23.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Matheus Andrade</s> para <b>Fabrício G. Ferreiraa</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a29e0b-9fbf-739a-ae3e-53b5496eb222

- at: `2026-12-22T13:58:11.000000Z`
- by: Matheus Andrade
- type: `1`

Já estava adicionado no código mesmo o card não sendo marcado como finalizado

## 01a29e0a-77ca-7216-8e7e-51a4cec02d11

- at: `2026-12-22T13:56:55.000000Z`
- by: —
- type: `1`

Card movido para QA/CR. Revisores:

<u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a29e0a-76e5-72dc-8e0b-73209fb3cc7f

- at: `2026-12-22T13:56:55.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a29e0a-6a22-732c-9d4f-e3c78057159b

- at: `2026-12-22T13:56:52.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a29e09-35e7-70ad-9fb9-e695c93122e5

- at: `2026-12-22T13:55:33.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a29a06-e584-71ed-9d2f-93efa34325f9

- at: `2026-12-21T19:14:32.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>https://github.com/enterscience/LocavFront/pull/326</s> para <b>vazio</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a29a06-c048-70c2-84e6-47b7f7a4fcd1

- at: `2026-12-21T19:14:23.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>https://github.com/enterscience/LocavApi/pull/222</s> para <b>vazio</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a29a06-1ba4-733c-b92a-0daf823a23f4

- at: `2026-12-21T19:13:41.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Matheus Andrade</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a28934-e82b-71cc-897e-03b12e053fd7

- at: `2026-12-18T12:51:15.000000Z`
- by: Davi Torelli
- type: `1`

# **Observação (importante)**

Não testei nenhuma funcionalidade nesses PRs. Acho fora de mão por estar tudo misturado e também tiveram MUITAS alterações por conta da refatoração. Não estou disposto a pegar tamanha responsabilidade, então deixo avisado aqui que não vou mexer.

Sugiro que o Allan faça os testes em validação e avalie correções diretamente com o Juca. Mas não vou mexer.

## 01a28933-fc57-7396-a5e9-b83b89d3b45d

- at: `2026-12-18T12:50:15.000000Z`
- by: Davi Torelli
- type: `1`

<u@e0e3f706-712c-462d-997a-6433d9a2528a:Allan Contessoto>

## 01a28931-feb8-7050-b7b6-089d7ebc6fb6

- at: `2026-12-18T12:48:04.000000Z`
- by: Davi Torelli
- type: `1`

# Observação (importante)

## 01a28931-ebb2-7093-a65a-ccfa1926b2f7

- at: `2026-12-18T12:47:59.000000Z`
- by: Davi Torelli
- type: `1`

Dessa forma, passei pra ele arrumar estritamente o **ponto 3** (porque conflita com o que já foi feito) e ver o que fazer do restante. Não vou olhar a correção que for aplicada, apenas vou sugerir e pode ser corrigido caso o Juca queira e ache necessário.

## 01a28931-1348-7049-93d4-218df940b596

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

## 01a2892d-4998-7150-bd77-14da6d45cba3

- at: `2026-12-18T12:42:56.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/mVsfpjnD14dcCqM0Q9FuGIBXkUHaKYPNTtWe-image.png`

## 01a2892d-22bb-73ed-a5aa-e59b09574207

- at: `2026-12-18T12:42:46.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/pOMVULuDi4ft01Asag6H7d8cGb9yxPZQXFlC-image.png`

## 01a2892c-e307-73f0-8e21-bae288e0e7a4

- at: `2026-12-18T12:42:30.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/9LHzYgvTP6XaOW0lUfpoD57e2AFV4qykxmiS-image.png`

## 01a2892c-aacb-7263-9a6f-c314f18d70b1

- at: `2026-12-18T12:42:15.000000Z`
- by: Davi Torelli
- type: `2`
- file: `https://olie-main.s3.sa-east-1.amazonaws.com/app/frames/baa6959c-9db5-4e36-ab79-7b53dfa63483/media_files/uRlIxEWANfcjYZw4aGXe3zgK9OHPFhLd5k7p-image.png`

## 01a2892c-7161-73e1-82e8-2349e54b8a2f

- at: `2026-12-18T12:42:00.000000Z`
- by: Davi Torelli
- type: `1`

Revisei estritamente algumas coisas referente a código, padrão e organização

## 01a2892c-2044-7207-a3d3-2aa4b02e8b36

- at: `2026-12-18T12:41:40.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>Davi Torelli</s> para <b>vazio</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a285ca-d435-71d0-868d-2a27d6493b94

- at: `2026-12-17T20:56:32.000000Z`
- by: —
- type: `1`

Card movido para QA/CR. Revisores:

<u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a285ca-a8be-729b-bbed-39e946e00a8e

- at: `2026-12-17T20:56:20.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a285c9-a082-72c3-a945-3f2a1a053277

- at: `2026-12-17T20:55:13.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavFront/pull/326</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a2853d-ba9d-739a-93ff-2d492da428e1

- at: `2026-12-17T18:22:24.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>vazio</s> para <b>https://github.com/enterscience/LocavApi/pull/222</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a284db-a6c6-724d-afba-2b76c1965b99

- at: `2026-12-17T16:35:17.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a284db-48d6-7021-a668-75b9237e8ca1

- at: `2026-12-17T16:34:53.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Davi Torelli</b>. Ação de: <u@92945b42-7208-429f-9fe2-2da87cc8c252:Matheus Andrade>

## 01a11cf2-7f0a-7013-9d45-fda093138e38

- at: `2026-10-08T19:16:56.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Web</b> do funil <b>Dev - Locav</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 019edabf-f615-70e0-815c-7fc8d731b98a

- at: `2026-06-18T12:41:14.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

<u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>&nbsp;

## 019edabf-e2e7-71cb-80d6-b0b9e4382d4b

- at: `2026-06-18T12:41:09.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

PR do front: https://github.com/enterscience/LocavFront/pull/303

## 019edabf-c0a4-730b-9abb-70e9d1203fed

- at: `2026-06-18T12:41:00.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

PR do back: https://github.com/enterscience/LocavApi/pull/205

## 019edabe-99c9-72dd-aa9b-964b42d514ed

- at: `2026-06-18T12:39:44.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

A ideia é fazer a mesma coisa no relatório de 'pagamentos a receber'

## 019edabd-05fd-73d2-b4c8-35c9db058216

- at: `2026-06-18T12:38:01.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

No relatório abaixo (https://locav.dashboard.enterscience.com.br/dashboard/reports/customers-month/a0edb250-1e1f-43db-928e-b40e99e93ee2/2026/1) foi adicionado a indenização no card dl237

## 019edabc-4ae6-7339-9602-88e1845bc60e

- at: `2026-06-18T12:37:13.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>2</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreira>

## 019edabc-342a-7050-b053-f671ac26ea1b

- at: `2026-06-18T12:37:07.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Planejamento</b> do funil <b>Dev - Locav</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreira>

## 019edabc-3405-7116-9afd-839970726aa0

- at: `2026-06-18T12:37:07.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Locav</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreira>
