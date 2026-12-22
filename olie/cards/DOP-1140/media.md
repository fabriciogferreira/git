# Media — DOP-1140

_filter=default · 66 items_

## 01a29b02-17af-7068-801d-6f0122246a95

- at: `2026-12-21T23:48:55.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

<u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa> voltando pra correção, o dado legado ficou certo. Faltam 2 pontos, q escaparam na revisão passada:
- Excluir de vez etiqueta ou status arquivado não apaga, ele volta ao reabrir o funil
- Remover uma etapa e criar outra com o mesmo nome no mesmo save dá 422

Detalhes no review: https://github.com/olie-ai/api-main/pull/789

## 01a29b02-0c5d-71c6-b56d-85089bfbf9ce

- at: `2026-12-21T23:48:52.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a29b01-f83e-7222-b860-7ace8535afaa

- at: `2026-12-21T23:48:47.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] [DOP-1140: api-main handoff](https://github.com/olie-ai/api-main/pull/789) recebeu uma revisão 

## Revalidação (head cf529cb9): ainda precisa de correção

O bloqueante anterior foi resolvido: status duplicado, etiqueta sem cor e restrição legada voltam a salvar. Os três não bloqueantes também foram corrigidos, e o rollback do save está certo. Tenancy ok.

Os dois pontos abaixo já existiam no head anterior e não foram pegos na revisão passada. Os dois funcionam na `develop`.

### Bloqueantes

**1. Excluir de vez uma etiqueta ou status arquivado não apaga nada**
- Onde: `FunnelTag/DeleteFunnelTag.php` (`forceDeleteOmittedConfigurationTags`) e `FunnelStatus/DeleteFunnelStatus.php` (`forceDeleteOmittedConfigurationStatuses`).
- Causa: a `develop` chamava `forceDelete()` direto na query, que ignora o scope de soft delete e apaga também os arquivados. O PR busca com `->get()`, que filtra os arquivados.
- Cenário: arquivar a etiqueta e salvar, reabrir o funil, excluir a etiqueta arquivada e salvar. Retorna 200, mas ela volta ao reabrir. O nome também fica preso: criar outra igual dá 422.
- Correção: `withTrashed()` nas duas consultas, com teste arquivar → salvar → omitir → registro não existe mais.

**2. Reaproveitar o nome de uma etapa no mesmo save dá 422**
- Onde: `StoreFunnelStep::persistConfigurationStep` e `UpdateFunnelStep::persistConfigurationStep` chamam `assertUniqueName` antes de as etapas omitidas serem apagadas, o que só acontece no fim de `SaveProjectFunnelConfiguration`.
- Cenários:
  - remover "Proposta" e criar outra "Proposta";
  - remover "Proposta" e renomear outra etapa para "Proposta";
  - trocar os nomes de duas etapas entre si.
- Correção: o payload traz a lista completa e já é validado com `distinct:ignore_case`. Na checagem, ignorar as etapas omitidas ou que serão renomeadas no mesmo save. Testar os três casos.

### Não bloqueante
- Trocar nome e cor entre dois status no mesmo save agora dá 422, e antes passava.

## 01a29a13-8bdf-718d-9acf-0dd4702ce937

- at: `2026-12-21T19:28:21.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a29a13-81ab-7213-955d-5d7731936671

- at: `2026-12-21T19:28:19.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 4º Correção

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a (worktree sujo até Finalize; branch `feature/DOP-1140-funnel-config-unified-api`) |
| e2e | verificado localmente (ok) — 216 passed |
| tsc | ok |
| lint | ok |
| contraste | ok claro+escuro — banner de total zero no wizard de contratação |
| feedback | loading+erro API ok |
| comportamento | aceite+overlay+clicável ok — quantidades de licença voltam após carregar a assinatura |

**Back**
diff: 5affcf3c..74db51df (+ worktree sujo até Finalize; sem Pint nesta passada)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | ok |
| mutation | 100% no diff; meta 1 pp: sim |
| coverage | 100% no diff; meta 1 pp: sim |
| all test | 16020 passed / 16030 total (10 skipped) |

O save da tela deixa de revalidar unicidade e alvo de item reenviado sem mudança, então funil com dado legado volta a gravar. Item novo ou campo alterado continua 422. Bloqueio novo para etapa de outro funil é recusado; bloqueio legado reenviado permanece. Persist de anexo filtra `frame_id`. Omitir etiqueta/status e recriar o mesmo nome/cor no mesmo save passa. Save recusado desfaz a transação. i18n do toast fica para DOP-1291. Review `6439704147` e comentário `7825508875` marcados `local: resolvido` (Resolve/audit públicos no Finalize Phase B).

## 01a29a13-80c8-7121-8026-a6f5f9ae8742

- at: `2026-12-21T19:28:19.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Decisões — 4º Correção

| decisão | opções | escolha | motivo |
| --- | --- | --- | --- |
| Unicidade e alvo no save da tela | Revalidar todos os itens reenviados; revalidar só item novo ou campo alterado | Revalidar só o novo ou alterado | Dado legado que a tela antiga aceitava precisa continuar salvando; `execute()` REST permanece estrito |
| Bloqueio de etapa de outro funil | Recusar sempre; recusar só bloqueio novo e manter o legado reenviado | Recusar o novo e manter o legado reenviado | Alinha a regra nova ao REST sem impedir save de funil que já tinha o bloqueio |
| i18n de `validation_errors` / chave morta | Traduzir agora; deixar para DOP-1291 | DOP-1291 | O card seguinte troca a UI para REST aninhado; aqui o front fica no mínimo operacional |

## 01a298fc-0bac-710d-8430-0811ba72a277

- at: `2026-12-21T14:23:04.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 79</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a29879-4db7-731b-932e-7035285a8f62

- at: `2026-12-21T12:00:16.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a29877-79d0-71bf-aaf2-6ff6d4c5267b

- at: `2026-12-21T11:58:16.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a29877-6e10-7305-b5d6-99dba359f661

- at: `2026-12-21T11:58:13.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

@Fabrício G. Ferreiraa voltando para correção (2ª validação). As 4 divergências anteriores foram resolvidas. Pendente:
- O save da tela revalida unicidade e alvos de TODOS os itens existentes. Um funil com dado legado (status recriado, etapa só com caixa diferente, restrição para outro funil) passa a dar 422 em todo save. Validar só o novo ou alterado e incluir um teste de "salvar sem mudanças".
- Não bloqueantes: o bloqueio de etapa da tela aceita etapa de outro funil; o update de anexo não filtra por frame_id.
Detalhes no review: https://github.com/olie-ai/api-main/pull/789

## 01a29877-6750-71f3-a89d-c1b84bfca3a1

- at: `2026-12-21T11:58:11.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] [DOP-1140: api-main handoff](https://github.com/olie-ai/api-main/pull/789) recebeu uma revisão 

## Revalidação (head 74db51df) — ainda precisa de correção

As 4 divergências do review anterior foram alinhadas: etiqueta/status em uso, `sort_config`, etiqueta duplicada e alvo de restrição em outro funil. Os cores compartilhados entre `execute()` e o persist da tela resolvem o "uma regra só" nesses pontos. Tenancy ok e CI verde.

### Bloqueante: dado legado pode impedir o funil de salvar pela tela

A cada save, a tela revalida unicidade e alvos de **todos** os itens reenviados no payload, inclusive os que não mudaram:
- `UpdateFunnelStatus::persistConfigurationStatus` → `saveWithUniqueness`
- `UpdateFunnelTag::saveWithUniqueness`
- `UpdateFunnelStep::persistConfigurationStep` → `assertUniqueName`
- `resolveTarget*` para toda restrição reenviada. O `MergePartialProjectFunnelPayload` reenvia as existentes, então o save parcial também é afetado.

A tela antiga aceitava esses dados, então eles podem existir em produção:
- **Status:** `funnel_statuses` não tem índice único e a tela não checava. Status apagado e recriado com mesmo nome/cor → como o check usa `withTrashed`, o funil passa a dar 422 em todo save (mensagem em inglês).
- **Etapas:** nomes que diferem só por maiúscula/minúscula ("Contato"/"contato").
- **Etiquetas:** mesmo nome com cor `null` (o índice único deixa NULL repetir).
- **Restrições:** alvo em outro funil do mesmo frame era aceito. Alvo numérico desconhecido era ignorado (`continue`) e agora lança erro.

Correção sugerida: validar unicidade e alvo só quando o item é novo ou o campo mudou (`isDirty('name', 'color')`, alvo alterado). Incluir teste de caracterização "funil com dado legado + salvar sem alterações = 200".

### Não bloqueantes
- `StoreFunnelStepBlocking::persistConfigurationBlockings` (`:41`) aceita etapa de outro funil do mesmo frame. O `execute()` REST já recusa ("must belong to the same funnel"). Alinhar como foi feito nas restrições.
- `StoreFunnelAttachment::persistConfigurationAttachments` (`:44`) faz o `update` sem `frame_id`. Hoje o controller cobre com `exists`, mas o método é público: somar `where('frame_id', FrameContext::getFrameId())`.
- Apagar a etiqueta X e criar outra X idêntica no mesmo save agora falha, porque a antiga só é removida depois da criação da nova.
- A chave i18n `repeated_tags_are_not_allowed` no front (#856) ficou morta. Etiqueta duplicada, `sort_config` e alvo inválido agora caem no modal genérico de `validation_errors`, com mensagens em inglês.

## 01a28922-727f-7016-b183-48e3869b1c95

- at: `2026-12-18T12:31:05.000000Z`
- by: —
- type: `1`

Campo <b>Changelog (IA)</b> alterada de <s>vazio</s> para <b>Na tela de configuração de funis, as alterações agora seguem as mesmas regras da API e dos agentes de IA, mantendo a experiência atual.</b>. Ação de: Sistema

## 01a28922-4e50-70b2-9172-1dc5e0b143ba

- at: `2026-12-18T12:30:56.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Validação</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a28898-535f-7308-a3ea-cfcd1693acba

- at: `2026-12-18T10:00:13.000000Z`
- by: —
- type: `1`

<u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>, este item precisa de atenção pois resta 1 dia para finalizar o sprint atual.

## 01a28681-861f-722c-81a9-6a96584e9e73

- at: `2026-12-18T00:16:05.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a28681-84e8-71f3-9c46-46b88f95d2ea

- at: `2026-12-18T00:16:04.000000Z`
- by: —
- type: `1`

Marcado o checklist <b>Pull Request criado</b> da etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a28681-7d3f-7207-9fca-8ce0112cfa52

- at: `2026-12-18T00:16:02.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 3º Correção

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a (worktree sujo até Finalize; branch `feature/DOP-1140-funnel-config-unified-api`) |
| e2e | skipped (user) — suite completa adiada; proxy do card em 502 na medição |
| tsc | n/a (change-set só `pt-br.json` + `utilities.js`) |
| lint | n/a (Format no Finalize) |
| contraste | n/a |
| feedback | toast warning para `funnel_tag_in_use` / `funnel_status_in_use` via `FireErrorMessage` |
| comportamento | formulário já encaminhava ao handler; slugs passam a ter cópia em pt-BR |

Arquivos mexidos mas não convertidos para TypeScript | motivo
| --- | --- |
| `packages/ui/src/utils/utilities.js` | utilitário compartilhado já em JS; mudança mínima no mapa `expectedWarning` |

**Back**
diff: 5affcf3c..fe328c63 (+ worktree sujo até Finalize; sem Pint nesta passada)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | ok (Typecheck pass; analyse no container `hc-olie-dop-1140-app-1`) |
| mutation | pass (12/12 skip_sha / ledger) |
| coverage | n/a nesta passada (asserts novos cobertos pelos Pest filtrados) |
| all test | api-main Pest suite pass no manager Tests; e2e skipped (user) |

Bloqueantes Vinicius: (A) tags preservadas após edição pré-duplicata; (B) `assertShape` compartilhado no persist da tela; (C) front mapeia slugs in-use. Review `6351019880` e comentário `7753617714` marcados `local: resolvido` (Resolve/audit públicos no Finalize Phase B).

## 01a28681-7c7b-714e-a8b7-7542b4ca2ab9

- at: `2026-12-18T00:16:02.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Decisões — 3º Correção

| decisão | opções | escolha | motivo |
| --- | --- | --- | --- |
| UX dos slugs `funnel_tag_in_use` / `funnel_status_in_use` | Mapear slugs em `expectedWarning` + pt-BR; só exibir campo humano `error` | Mapear slugs + `request_errors` em pt-BR | Padrão já usado por outros bloqueios de negócio; toast warning estável sem mudar o formulário |
| Validação de forma do `sort_config` na tela | Só `assertUsable`; extrair `assertShape` com as mesmas `rules()` do `execute()` | `assertShape` antes de `assertUsable` em `fillConfigurationStep` | Bloqueante: `[]` e payload malformado devem falhar como no REST |

## 01a28681-6ce3-7303-a586-0bd6a74af548

- at: `2026-12-18T00:15:58.000000Z`
- by: —
- type: `1`

[develop ⬅ feature/DOP-1140-funnel-config-unified-api] [DOP-1140: olie-fronts handoff](https://github.com/olie-ai/olie-fronts/pull/856) foi aberto no GitHub pelo usuário [@fabriciogferreira](https://github.com/fabriciogferreira) no repositório [olie-fronts](https://github.com/olie-ai/olie-fronts)


Conteúdo: Card `DOP-1140`.

Handoff for `olie-fronts` (`feature/DOP-1140-funnel-config-unified-api` → `develop`).

## 01a28681-6c30-7191-82e9-0a726a8de0f3

- at: `2026-12-18T00:15:58.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/789 |</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/789 |
| olie-fronts | https://github.com/olie-ai/olie-fronts/pull/856 |</b>. Ação de: Aplicação n8n olietech

## 01a28586-a035-7341-90ff-36273f16ab4b

- at: `2026-12-17T19:42:02.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a27edb-3de0-71f6-a35a-1d97efb30f88

- at: `2026-12-16T12:37:07.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a27edb-30fe-7120-af57-efb8ecc391a5

- at: `2026-12-16T12:37:03.000000Z`
- by: Vinicius Cruz
- type: `1`

## Bloqueantes

- Maturidade—`SaveProjectFunnelConfigurationExecuteAlignTest.php:30`e`CreateProjectFunnelSaveCharacterizationTest.php:791`verificam o erro de duplicidade, mas não que as etiquetas anteriores permanecem, exigência explícita do caderno. Teste uma edição anterior à duplicata e afirme que o estado persistido foi preservado.
- Requisitos—`StoreFunnelStep.php:136-140`chama apenas`assertUsable`; esse helper retorna sem erro para`[]`. Já`FunnelStepSortConfigRules.php:17-24`exige as chaves no`execute()`. Compartilhe também a validação da forma e cubra payload vazio e malformado.
- Coerência front/back— o save agora pode retornar`funnel_tag_in_use`ou`funnel_status_in_use`.`packages/ui/src/utils/utilities.js:83,86-135,253-264`não mapeia esses slugs nem usa o campo humano`error`; o formulário encaminha a falha ao handler em`ProjectFunnelForm.vue:1106-1110`. Mapeie os slugs ou mostre o erro humano.

## 01a27c15-effc-705f-981b-bdeefe62ed04

- at: `2026-12-15T23:42:22.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a27c15-e718-73f9-a2fc-6252c6e31e8a

- at: `2026-12-15T23:42:19.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 2º Correção

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a (sem mudança no olie-fronts) |
| e2e | verificado localmente (ok) — suite privada + baseline da tela de configuração |
| tsc | n/a |
| lint | n/a |
| contraste | n/a |
| feedback | n/a (toast `validation_errors` já existente) |
| comportamento | n/a (produto management inalterado; asserts alinhados ao contrato REST) |

**Back**
diff: 5affcf3c..ebd241b7 (+ worktree sujo até o Finalize; sem Pint nesta passada)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (tooling ausente → Typecheck empty) |
| mutation | 100% no recorte ExecuteAlign; meta 1 pp: n/a |
| coverage | pass no change-set (in-scope coberto); meta 1 pp: n/a |
| all test | 15954 passed / 10 skipped (api-main); e2e 205 passed + unit 6 passed |

Review `6351019880` (GuiHSilva): `persist*` compartilha núcleos com `execute()` (em uso, unicidade/`validation_errors`, `assertUsable`, same-funnel); Feature + suite privada atualizados; Gap ready / Coverage pass / Mutation pass / Tests pass / Typecheck empty.

## 01a27c15-e657-7102-9609-d74b93cca1c6

- at: `2026-12-15T23:42:19.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Decisões — 1º Correção

| decisão | opções | escolha | motivo |
| --- | --- | --- | --- |
| Semântica da tela vs `execute()` REST | Manter regras frouxas do `persist*`; alinhar aos `execute()` | Alinhar aos `execute()` (núcleo compartilhado) | Review bloqueante: uma regra só (etiqueta em uso, duplicata, `sort_config`, restrição same-funnel) |
| Como unificar sem aninhar Gate/txn | Todo `persist*` chama `execute()` cru; núcleo compartilhado chamado por ambos | Núcleo compartilhado (`createTag`/`assertNotInUse`/`assertUsable`/`resolveTarget*`/`saveWithUniqueness`/`fillConfigurationStep`) | `execute()` é a fachada REST; o monólito da tela continua orquestrando o batch |
| Envelope de etiqueta duplicada | Manter `repeated_tags_are_not_allowed`; adotar `validation_errors` do `execute` | `validation_errors` | Mesma regra do REST; toast genérico do front já cobre |
| Front produto neste card | Ajuste mínimo no management; só asserts e2e | Só suite privada e2e; zero mudança no olie-fronts | Front mínimo operacional; troca de rotas fica no DOP-1291 |
| Orquestração que pode diferir | Forçar 1:1 com REST em omissão/PATCH/`objects_above_limit`; manter orquestração da tela se explícita | Manter omissão no payload, batch e limites do plano | Review: diferença de orquestração ok se testada; regra de negócio não |

## 01a27aa8-fb54-713f-a9cd-33508c62db9c

- at: `2026-12-15T17:03:44.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a279ac-cf10-7184-aead-18bbc69914b1

- at: `2026-12-15T12:28:18.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] [DOP-1140: api-main handoff](https://github.com/olie-ai/api-main/pull/789) recebeu uma revisão 

Segue a revisão bloqueante sobre o que conversamos: O refactor ficou bem testado, mas a tela ainda não passa pelo execute() da API. Os persistConfiguration* repetem as regras do controller antigo, então tela e API continuam divergindo (etiqueta em uso, sort_config, etiqueta duplicada, restrição de outro funil). O objetivo do card é uma regra só. Ajusta para a tela chamar os mesmos execute(). Onde o comportamento precisar ser diferente, deixa explícito e testado.

O mesmo serve para as lógicas que for necessário alterar o comportamento ja escrito nas service, se precisar alterar minimamente o front para seguir o mesmo comportamento, ok. Lembre-se que vamos mexer mais nessa questão do front no próximo card que vc assumiu, então, aqui no front é o mínimo operacional.

## 01a279aa-c19d-72ea-b16c-fc03e7b189d2

- at: `2026-12-15T12:26:03.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a279aa-b068-713e-85ea-e7973dbbc670

- at: `2026-12-15T12:25:59.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

O mesmo serve para as lógicas que for necessário alterar o comportamento ja escrito nas service, se precisar alterar minimamente o front para seguir o mesmo comportamento, ok. Lembre-se que vamos mexer mais nessa questão do front no próximo card que vc assumiu, então, aqui no front é o mínimo operacional.

## 01a279a9-dd3c-700f-ac90-3169e0004840

- at: `2026-12-15T12:25:05.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

Segue a revisão bloqueante sobre o que conversamos: O refactor ficou bem testado, mas a tela ainda não passa pelo execute() da API. Os persistConfiguration* repetem as regras do controller antigo, então tela e API continuam divergindo (etiqueta em uso, sort_config, etiqueta duplicada, restrição de outro funil). O objetivo do card é uma regra só. Ajusta para a tela chamar os mesmos execute(). Onde o comportamento precisar ser diferente, deixa explícito e testado.

## 01a2764d-3a26-72d5-95d2-8daedfe68328

- at: `2026-12-14T20:45:02.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Validação</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a26662-f79f-73d2-a87b-2f64afe7d53d

- at: `2026-12-11T18:34:51.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a26662-f60a-73e2-bf52-fbe3cedde59b

- at: `2026-12-11T18:34:51.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 1º Correção

**Back**
diff: 5affcf3c..435b305b (+ teste de cobertura ainda sujo; o commit e o envio da ponta rebased ficam para o Finalize)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | empty (binário ausente) |
| gap | ready — nenhum teste a adicionar |
| coverage | 100% no diff (FunnelController e Via do save) |
| mutation | 100% no diff |
| all test | 15947 passed / 10 skipped (suite completa api-main) |

Conflito do PR #789 com a `develop` resolvido por rebase local; testes novos de develop mantidos.

## 01a26662-f54c-7334-87e8-171055324161

- at: `2026-12-11T18:34:51.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Decisões — Implementation

| decisão | opções | escolha | motivo |
| --- | --- | --- | --- |
| Exclusão por omissão no save da tela | Manter a exclusão por omissão no orquestrador; o front passa a enviar exclusões explícitas | Manter a omissão no orquestrador, com exclusões explícitas nos serviços | A tela atual omite itens para excluí-los, e o contrato HTTP precisa permanecer o mesmo. |
| Semântica de exclusão da tela | Preservar forceDelete de etiquetas e status omitidos e o soft delete de etapas omitidas; adotar o soft delete dos serviços novos | Preservar a semântica atual da tela | A refatoração não deve mudar o que a tela já grava. |
| Base da branch do card | Partir só do develop; partir do develop atualizado e incorporar as pontas de DOP-1139 e DOP-1306 | Criar a branch a partir do develop atualizado e incorporar as pontas atuais de feature/DOP-1139-step-restrictions e feature/DOP-1306-manage-step-assistants | O save unificado depende das restrições de etapa e dos assistentes dessas entregas. |

## 01a265ea-8f90-718f-95e5-92aedf35cf51

- at: `2026-12-11T16:23:20.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a2657d-5a8c-7177-8163-de72b6b5aed2

- at: `2026-12-11T14:24:03.000000Z`
- by: —
- type: `1`

⚠ <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>: o card saiu de **QA/CR** e voltou para **Corrigir** automaticamente, porque o PR [DOP-1140: api-main handoff](https://github.com/olie-ai/api-main/pull/789) do **api-main** está com **conflito** com a `develop`. Resolva o conflito e devolva o card para QA/CR.

## 01a2657d-57e2-73e1-9f2e-8a972fa4a8c9

- at: `2026-12-11T14:24:03.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: Aplicação n8n olietech

## 01a26577-fc21-7185-b2f0-d3df8fc69392

- at: `2026-12-11T14:18:11.000000Z`
- by: —
- type: `1`

Campo <b>Revisor</b> alterada de <s>Fabrício G. Ferreiraa</s> para <b>Fabrício G. Ferreiraa, Vinicius Cruz</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>. Automação: #5625 - QA/CR e Revisão produção: ao iniciar execução, adicionar quem iniciou como Revisor

## 01a262c9-3e3c-70da-be24-e32474b33c0a

- at: `2026-12-11T01:48:05.000000Z`
- by: —
- type: `1`

Campo <b>Revisor</b> alterada de <s>vazio</s> para <b>Fabrício G. Ferreiraa</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>. Automação: #5625 - QA/CR e Revisão produção: ao iniciar execução, adicionar quem iniciou como Revisor

## 01a262c8-91e5-70a5-a2cf-56389cf12fd3

- at: `2026-12-11T01:47:21.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a262c8-9062-7017-8763-b1ffb1e67713

- at: `2026-12-11T01:47:21.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — Implementation

**Back**
diff: 083e0547..ff4c556f (sem Pint; o trabalho ainda não commitado entra no commit do Finalize)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (binário ausente; typecheck empty) |
| mutation | 100% no diff; meta 1 pp: n/a |
| coverage | 100% no diff; meta 1 pp: n/a |
| all test | 15941 passed / 10 skipped (suite completa api-main) |

## 01a262c8-8f94-708d-960a-276d50b10fb8

- at: `2026-12-11T01:47:20.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Decisões — Implementation

| decisão | opções | escolha | motivo |
| --- | --- | --- | --- |
| Exclusão por omissão no save da tela | Manter a exclusão por omissão no orquestrador; o front passa a enviar exclusões explícitas | Manter a omissão no orquestrador, com exclusões explícitas nos serviços | A tela atual omite itens para excluí-los, e o contrato HTTP precisa permanecer o mesmo. |
| Semântica de exclusão da tela | Preservar forceDelete de etiquetas e status omitidos e o soft delete de etapas omitidas; adotar o soft delete dos serviços novos | Preservar a semântica atual da tela | A refatoração não deve mudar o que a tela já grava. |
| Base da branch do card | Partir só do develop; partir do develop atualizado e incorporar as pontas de DOP-1139 e DOP-1306 | Criar a branch a partir do develop atualizado e incorporar as pontas atuais de feature/DOP-1139-step-restrictions e feature/DOP-1306-manage-step-assistants | O save unificado depende das restrições de etapa e dos assistentes dessas entregas. |

## 01a262c8-8d89-71d1-860f-b67ca0631fd0

- at: `2026-12-11T01:47:20.000000Z`
- by: —
- type: `1`

Campo <b>Precisa atualizar a documentação do api-main no Postman?</b> alterada de <s>vazio</s> para <b>Não</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a262c8-7ed2-73e3-aa0e-cb75de3268b5

- at: `2026-12-11T01:47:16.000000Z`
- by: —
- type: `1`

[develop ⬅ feature/DOP-1140-funnel-config-unified-api] [DOP-1140: api-main handoff](https://github.com/olie-ai/api-main/pull/789) foi aberto no GitHub pelo usuário [@fabriciogferreira](https://github.com/fabriciogferreira) no repositório [api-main](https://github.com/olie-ai/api-main)


Conteúdo: Card `DOP-1140`.

Handoff for `api-main` (`feature/DOP-1140-funnel-config-unified-api` → `develop`).

## 01a262c8-7e34-7079-8664-a00632ba1ec3

- at: `2026-12-11T01:47:16.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>vazio</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/789 |</b>. Ação de: Aplicação n8n olietech

## 01a2615f-c8f3-7291-9a5a-ff37b343e51a

- at: `2026-12-10T19:13:17.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a2505b-d9b0-7323-ba5e-ea49f1404e8f

- at: `2026-12-07T11:55:26.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 78</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a237da-7196-70ce-8a6f-a238f0252002

- at: `2026-12-02T17:43:12.000000Z`
- by: Vinicius Cruz
- type: `1`

O formulário sobre a refatoração foi atualizado!<br>

## 01a23390-e6ad-7366-8594-549e7079dc9c

- at: `2026-12-01T21:44:23.000000Z`
- by: Vinicius Cruz
- type: `1`

## Atualização de escopo / dependências (cards 1.8–1.13)

**Depende de (atualizado):** DOP-1136, DOP-1137, DOP-1138, DOP-1139, DOP-1298, DOP-1299, DOP-1300, DOP-1301, DOP-1302 e DOP-1306.

### Escopo ampliado

Este card é **100% backend** (`FunnelController::CreateProjectFunnel` orquestrando os services e preservando o contrato HTTP atual da tela). Passar a gravar também pelos **services** novos:

- checklists (DOP-1298)
- anexos de etapa — vínculo (DOP-1299)
- anexos de funil (DOP-1300)
- access — service de replace (DOP-1301)
- template_projects — service de replace (DOP-1302)
- assistentes — alinhar ao mesmo service do DOP-1306

### Fora (atualizado)

Troca das chamadas da UI para as rotas REST aninhadas (fica no DOP-1291). Automações (fase 2). Upload de anexo de etapa e rotas operacionais de assistente (execution-logs, execute-manually, index-all) permanecem onde estão.

> Substitui o “Fora” da descrição anterior (“checklists, anexos, assistentes e acessos continuam no orquestrador…”).

## 01a20846-aed0-7169-8f4e-38bf0e6b8e68

- at: `2026-11-23T11:59:39.000000Z`
- by: —
- type: `1`

Campo <b>Branch</b> alterada de <s>vazio</s> para <b>feature/DOP-1140-funnel-config-unified-api</b>. Ação de: Sistema

## 01a20846-ae85-713c-8979-362b23e397f6

- at: `2026-11-23T11:59:39.000000Z`
- by: —
- type: `1`

[Gerador de branch] feature/DOP-1140-funnel-config-unified-api

## 01a20846-6b03-7028-b31c-c48020f939cc

- at: `2026-11-23T11:59:22.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 77</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-6ad4-7130-bd1d-167f5b4cf803

- at: `2026-11-23T11:59:22.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-6aac-73c8-b4e9-b8344f5091ad

- at: `2026-11-23T11:59:22.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20846-4c5b-702f-89c0-e83d6355830f

- at: `2026-11-23T11:59:14.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>3</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a18cba-c414-7229-bf78-e9f67e9e68db

- at: `2026-10-30T12:13:32.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6ad-0870-734c-8dce-0d147166d983

- at: `2026-09-15T20:05:52.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a7-848d-72ba-9db2-d35249daa4fb

- at: `2026-09-15T19:59:51.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-a04e-719d-902b-8efef6000dab

- at: `2026-09-15T19:58:53.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

# DOP-1140 — Tela de configuração de funil passa a usar os mesmos serviços

> Conteúdo consolidado do card (negócio + técnico). Substitui o anexo técnico anterior deste card. As respostas do formulário "Documentação de refatoração" estão preenchidas no card.

Última entrega da fase 1 do épico DOP-1134 (Agentes de IA configurando a Olie via MCP). **Refatoração**: não muda nada do que o usuário vê.

**O que é:** depois que funil, etapas, status, etiquetas e restrições ganharem as suas próprias formas de gravação (entregas anteriores), a tela atual de configuração de funil passa a gravar usando essas mesmas formas.

**Por que importa:** sem esta etapa, a Olie teria duas maneiras diferentes de gravar a mesma configuração: a da tela e a nova, usada pela API e pelos agentes. Com o tempo, as regras das duas iriam divergir, e um funil poderia se comportar de um jeito quando alterado pela tela e de outro quando alterado por um agente.

**O que entrega:** uma única regra de configuração de funil, valendo igualmente para a tela, para a API e para os agentes de IA, sem mudar a experiência de quem usa a tela hoje.

**Depende de:** DOP-1136, DOP-1137, DOP-1138 e DOP-1139.

## Detalhes técnicos

Levantamento de 15/09/2026 sobre o `develop` do api-main.

### Estado atual
- **O save da tela:** `POST /project-funnel` → `FunnelController::CreateProjectFunnel` (`app/Http/Controllers/FunnelController.php:66-870`). São ~800 linhas no controller, com validação inline, `$request`/`Auth::user()` direto e `LogBatch::startBatch()` (`:142`).
- **O payload carrega tudo:** funil, `steps[]` (+ `restrictions[]`, `checklists`, `attachments`, `form`, `assistants`, `automations`), `tags[]`, `funnel_status[]` (+ `funnel_step_blockings`), `access[]`, `template_projects` e `business_area`.
- **Exclusão por omissão:**
  - etapas: soft delete, desvinculando projeto do funil quando era a única etapa (`:505-528`);
  - etiquetas e status: `forceDelete` (`:736`, `:809`);
  - restrições: hard delete (`:644`).
- **Limite de plano mascarado** em `objects_above_limit` (`:190-196`, `:394-400`, `:451-461`).
- **Logs manuais** `LogFunnelEvent(...)` (`:497`, `:526`, `:860`).
- **Automações** também são gravadas por esse save, além do `AutomationController`.

### Objetivo
`CreateProjectFunnel` vira orquestrador dos services de DOP-1136..1139, preservando o contrato HTTP da tela (payload, resposta e `objects_above_limit`, se o front depender dele).

### Passos sugeridos
1. **Testes de caracterização do save atual antes de mexer:**
   - funil completo;
   - edição de cada tipo de item;
   - omissão de cada tipo de item;
   - limite de plano;
   - assistentes e automações por etapa;
   - acesso.
2. Trocar bloco a bloco pelo service correspondente, rodando a caracterização a cada passo.
3. **Decidir com produto:** a tela mantém a exclusão por omissão (diff feito no orquestrador com exclusões explícitas) ou o front passa a enviar exclusões explícitas.
4. Alinhar a divergência entre o `forceDelete` da tela e o soft delete dos services novos.
5. Unificar o log de eventos de funil.

### Riscos
- É o save principal de configuração, usado por todos os clientes.
- Ordem de gravação: restrições e bloqueios que apontam para etapas criadas no mesmo payload.
- Contrato do front (olie-fronts) e logs que dependem do formato atual.

### Fora
Checklists, anexos, assistentes e acessos continuam no orquestrador como hoje, até ganharem service próprio.

## 01a0a6a6-18ab-70a1-af10-1847b313b911

- at: `2026-09-15T19:58:18.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-188d-70fb-9982-6fd515725687

- at: `2026-09-15T19:58:18.000000Z`
- by: —
- type: `1`

Projeto pai <b>Agentes de IA configurando a Olie via MCP: funis e automações</b> vinculado. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a4-1f1b-72ea-861f-642f06937926

- at: `2026-09-15T19:56:08.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

O formulário sobre a refatoração foi atualizado!<br>

## 01a0a6a2-b2ea-711a-a2fa-c3f94f2ce233

- at: `2026-09-15T19:54:35.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

Este item foi marcado como refatoração, a documentação já está disponível na guia Formulários para preencher.&nbsp;

## 01a0a6a2-b258-71d8-8e19-60d7e444527c

- at: `2026-09-15T19:54:35.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Ref</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a2-9bcf-7296-965c-7ae3af03fb5e

- at: `2026-09-15T19:54:29.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>
