# Media — TV-289

_filter=default · 41 items_

## 01a260d3-c67c-7333-afd1-a2f4065fd731

- at: `2026-12-10T16:40:21.000000Z`
- by: —
- type: `1`

Status <b>Em revisão</b> do funil <b>Dev - Tele.Visão</b> alterado. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>. Automação: #3708 - [TV] PLAY IN - REVISÃO

## 01a260d1-3d2f-7022-84bd-a357e179dacc

- at: `2026-12-10T16:37:35.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

## QA/CR — findings

### Upload de vídeo ainda é recusado no exame de vista
O card pede que a plataforma passe a aceitar vídeo, além de imagem. No exame de vista, o envio continua aceitando só imagem.

Na API, a criação e a atualização do exame validam `slit_lamp_image` e `optical_coherence_tomography_image` com a regra `image` e os tipos `jpeg`, `jpg`, `png` e `webp`. Um arquivo de vídeo é rejeitado antes de ser gravado como mídia do tipo VIDEO.

No `televisao-front`, o campo de envio do exame continua com as regras de imagem (JPEG, PNG ou WebP, até 5 MB). No `televisao-meet-front`, o seletor de arquivo aceita só `image/jpeg`, `image/png` e `image/webp`, e a validação do arquivo também recusa vídeo.

**Esperado:** o exame de vista aceita vídeo no envio (API e os dois fronts), grava `type = VIDEO` e mantém o envio de imagem como hoje.

### Prévia do formulário do exame no front principal não usa o componente de mídia
Na visualização do exame, o `televisao-front` já usa `<Media />` e mostra vídeo quando o tipo é VIDEO. No formulário de edição, a prévia do arquivo da lâmpada de fenda e da OCT ainda passa por `<Image>`, que trata o arquivo como imagem.

Se a mídia salva for vídeo, essa prévia não mostra o player.

**Esperado:** a prévia do formulário também diferencia imagem (padrão) e vídeo, pelo componente de mídia.

O que já estava pedido na revisão anterior e agora confere: no meet, as prévias de lâmpada de fenda e OCT usam o componente de mídia, mostram imagem por padrão e player quando o tipo é VIDEO; os testes do meet usam `mediable_*` e `type`.

## 01a25f90-92f0-71c9-8aed-f8abb2ccfc1b

- at: `2026-12-10T10:47:20.000000Z`
- by: —
- type: `1`

Card movido para QA/CR. Revisores:

<u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a25f90-9169-7339-9008-b2168c5fd000

- at: `2026-12-10T10:47:19.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Tele.Visão</b>. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>

## 01a25b88-652e-70b3-9b5d-ce2ddcd5ec1b

- at: `2026-12-09T15:59:55.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Tele.Visão</b>. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>

## 01a25b6b-5fdb-72e5-8f72-b9212c54471f

- at: `2026-12-09T15:28:13.000000Z`
- by: —
- type: `1`

Card movido para correção. Resolver:

<u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>

## 01a25b6b-4100-70f6-ac84-46e9a779308b

- at: `2026-12-09T15:28:05.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Tele.Visão</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a25b6b-3f31-7174-b87d-ed56e18110ec

- at: `2026-12-09T15:28:04.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 1º QA/CR pelo Fabrício

**Front** (`televisao-front` + `televisao-meet-front`)
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | falhou — front-e2e vermelho; meet-front-e2e sem stack em `:3001` |
| tsc | front ok; meet-front erro ambiente (`tsc` ausente no container bun) |
| lint | biome ok (front + meet-front) |
| contraste | n/a |
| feedback | n/a |
| comportamento | falhou — meet ainda renderiza só `<img>` (sem `<Media />` / ramo VIDEO); upload do exame no meet só aceita imagem; front principal ok no ramo VIDEO do exame |

**Back**
diff: `73dacd0..5225680` (vs `preview`, sem Pint isolado)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | falhou — change-set ainda aponta `Image.php` / `ImageService.php` removidos (`Path … does not exist`) |
| mutation | falhou — `needs_work` (Media cast L48–49 + 10 baselines red) |
| coverage | falhou — `needs_work` (Media/MediaService/EyeExamination + morphs) |
| all test | falhou — 10 failed / 1698 passed (SupportChat* + MorphOne supportChat); fronts biome ok |

**PRs:** api#121 · front#146 · meet-front#45 (OPEN)

## 01a25b2b-6011-737b-8915-8558b8898ba0

- at: `2026-12-09T14:18:19.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

## Testes esperados

Checklist obrigatório na correção (junto com os findings):

1. **meet-front — schema + fixtures:** fixtures de exame de vista usam `mediable_id` / `mediable_type` e `type` (`IMAGE`/`VIDEO`); `eyeExaminationSchema.parse` aceita o payload novo e rejeita o antigo `imageable_*`.
2. **meet-front — render IMAGE:** com mídia `type: IMAGE` (ou default), a prévia de lâmpada de fenda / OCT continua mostrando imagem (comportamento atual preservado).
3. **meet-front — render VIDEO:** com mídia `type: VIDEO`, a prévia usa player de vídeo (não `<img>`), via componente de Media no meet.
4. **api — tipo VIDEO no serviço:** ao persistir arquivo com mime `video/*` via `MediaService`, o registro fica com `type = VIDEO` (unit/feature).
5. **api — regressão IMAGE:** fluxos existentes de logo/avatar/exame que já assertam `type = IMAGE` continuam verdes.
6. **televisao-front (smoke):** exame de vista com `type: VIDEO` ainda renderiza `<video>` via `<Media />` (já há teste; manter verde após rebase se necessário).

Gap / Coverage / Mutation do manager ainda **não rodaram** neste card — após o fix do meet (+ asserts acima), rode **Gap → Coverage → Mutation → Tests → Typecheck** no Manager antes do próximo QA/CR.

## 01a25b2b-432b-7098-a8b4-a4872c6a3720

- at: `2026-12-09T14:18:11.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

## QA/CR — findings

### meet-front — renderização de mídia do exame de vista
No `televisao-meet-front`, o schema foi alinhado para `MediaFile` (`type` IMAGE|VIDEO, `mediable_*`), mas a UI do exame de vista (`EyeExaminationImage`) continua renderizando só `<img>`. O card pede um componente que trate imagem (padrão) e vídeo conforme o enum — no front principal isso já existe como `<Media />`; no meet ainda não.

Com `type: VIDEO` (ou URI de vídeo), a prévia clínica no meet fica incorreta.

**Esperado:** no meet, equivalente ao `<Media />` do `televisao-front`, ligado às prévias de lâmpada de fenda / OCT (e demais superfícies que mostrem esse contrato).

### meet-front — fixtures de teste desatualizadas
`tests/eye-examination-images.test.ts` ainda monta fixtures com `imageable_id` / `imageable_type`. O schema novo exige `mediable_*` (e `type`). Com isso o parse do exame tende a falhar e o CI do PR #45 fica instável.

**Esperado:** fixtures e asserts no contrato novo (`mediable_*`, `type`), cobrindo pelo menos IMAGE e o caminho de render VIDEO quando o componente existir.

### Observação (api + televisao-front)
Rename Image→Media, enum, `mediable_*` e `<Media />` no `televisao-front` (exame de vista) batem com o card. Itens menores (asserts de VIDEO no Pest, headers ainda em `SeeImage`, docs parciais) ficam para depois do fix do meet — não bloqueiam sozinhos este retorno.

## 01a24108-5755-7121-bab2-1d6f56c86430

- at: `2026-12-04T12:29:55.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Tele.Visão</b>. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>

## 01a240ee-9e1b-7243-898c-1c7114a91de7

- at: `2026-12-04T12:01:49.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Tele.Visão</b> alterado. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>. Automação: #3707 - [TV] PLAY OUT

## 01a240b7-b3c3-736d-b267-71d939c4ce2a

- at: `2026-12-04T11:01:50.000000Z`
- by: Kayky Zioti
- type: `1`

[https://github.com/TelevisaoHope/televisao-meet-front/pull/45](https://github.com/TelevisaoHope/televisao-meet-front/pull/45)

<u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a240b7-8536-7029-8579-399ad738fa14

- at: `2026-12-04T11:01:38.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (back)</b> alterada de <s>vazio</s> para <b>https://github.com/TelevisaoHope/televisao-front/pull/146</b>. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>

## 01a240b7-7534-70ae-b8c2-090c4fb30ed8

- at: `2026-12-04T11:01:34.000000Z`
- by: —
- type: `1`

Campo <b>Pull Request (front)</b> alterada de <s>vazio</s> para <b>https://github.com/TelevisaoHope/televisao-api/pull/121</b>. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>

## 01a240b4-cc53-7352-9c8d-4bb2590e00e1

- at: `2026-12-04T10:58:40.000000Z`
- by: —
- type: `1`

Status <b>Em desenvolvimento</b> do funil <b>Dev - Tele.Visão</b> alterado. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>. Automação: #3706 - [TV] PLAY IN

## 01a23cda-0f06-71de-a442-103ba6ed8472

- at: `2026-12-03T17:00:53.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Tele.Visão</b> alterado. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>. Automação: #3707 - [TV] PLAY OUT

## 01a23b91-2499-71f8-9a4f-9cf219c1a43f

- at: `2026-12-03T11:01:37.000000Z`
- by: —
- type: `1`

Status <b>Em desenvolvimento</b> do funil <b>Dev - Tele.Visão</b> alterado. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>. Automação: #3706 - [TV] PLAY IN

## 01a23b91-1935-70e6-8be2-dbaa859de280

- at: `2026-12-03T11:01:34.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Tele.Visão</b>. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>

## 01a23b90-c501-71da-8bbd-4d4ad30329fe

- at: `2026-12-03T11:01:13.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não Iniciado</b> do funil <b>Dev - Tele.Visão</b>. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>

## 01a23b90-b662-7286-b2d2-83972fc854a8

- at: `2026-12-03T11:01:09.000000Z`
- by: —
- type: `1`

Status <b>Documentado</b> do funil <b>Dev - Tele.Visão</b> alterado. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>

## 01a23b90-9784-73ab-91dd-0b1014939d5c

- at: `2026-12-03T11:01:01.000000Z`
- by: —
- type: `1`

Status <b>vazio</b> do funil <b>Dev - Tele.Visão</b> alterado. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>. Automação: #3707 - [TV] PLAY OUT

## 01a23b8a-cfba-725d-935a-eaddbccf5474

- at: `2026-12-03T10:54:42.000000Z`
- by: —
- type: `1`

Status <b>Em desenvolvimento</b> do funil <b>Dev - Tele.Visão</b> alterado. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>. Automação: #3706 - [TV] PLAY IN

## 01a23b8a-caae-7041-a60e-8015cc0d212b

- at: `2026-12-03T10:54:41.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em andamento</b> do funil <b>Dev - Tele.Visão</b>. Ação de: <u@019d4393-9728-7174-a014-292202227360:Kayky Zioti>

## 01a237db-c952-738e-b1f6-17976ca84e46

- at: `2026-12-02T17:44:40.000000Z`
- by: —
- type: `1`

Projeto filho <b>Pré-Consulta - Remontar processo</b> vinculado. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237cb-e38a-736b-b74a-dec903b2c310

- at: `2026-12-02T17:27:18.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não Iniciado</b> do funil <b>Dev - Tele.Visão</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237cb-db4d-706e-944a-fed54e981e28

- at: `2026-12-02T17:27:16.000000Z`
- by: —
- type: `1`

Status <b>Documentado</b> do funil <b>Dev - Tele.Visão</b> alterado. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-9a67-70f2-a45e-d15dfe683e63

- at: `2026-12-02T17:19:21.000000Z`
- by: —
- type: `1`

Campo <b>Revisor(es)</b> alterada de <s>vazio</s> para <b>Fabrício G. Ferreiraa</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-5e03-701d-a8d0-fe6fbaa1ea3d

- at: `2026-12-02T17:19:05.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Refatoração</b> do funil <b>Dev - Tele.Visão</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-49fa-72d0-9b08-23296afb28a9

- at: `2026-12-02T17:19:00.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Web</b> do funil <b>Dev - Tele.Visão</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-1f29-7080-8e3f-06622c0e1f94

- at: `2026-12-02T17:18:49.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Planejamento</b> do funil <b>Dev - Tele.Visão</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-1e7e-72e8-8042-436cb8a69610

- at: `2026-12-02T17:18:49.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Tele.Visão</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-1dd5-718a-8413-f783ee878f65

- at: `2026-12-02T17:18:49.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-1dcd-7079-bc45-df48fd74e31d

- at: `2026-12-02T17:18:49.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-1dc5-70bd-9066-7e26816154c8

- at: `2026-12-02T17:18:49.000000Z`
- by: —
- type: `1`

Desvinculado do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-1dbc-7366-bab9-818cf478d3d2

- at: `2026-12-02T17:18:49.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-1db3-70ea-97c6-4036ade028cc

- at: `2026-12-02T17:18:49.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-1daa-708e-854d-568d71e04a07

- at: `2026-12-02T17:18:49.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Refatoração</b> do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-1da2-73cf-8b15-1bb14562ad99

- at: `2026-12-02T17:18:49.000000Z`
- by: —
- type: `1`

Movido simultâneamente para a etapa <b>Backlog</b> do funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-1d98-7244-80df-31cedaf4666d

- at: `2026-12-02T17:18:49.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - boilerplate</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>

## 01a237c4-1d41-730b-9b4b-81fe3670f40d

- at: `2026-12-02T17:18:49.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>3</b>. Ação de: <u@becbdc23-4623-4a20-b591-0824a96c2301:Davi Torelli>
