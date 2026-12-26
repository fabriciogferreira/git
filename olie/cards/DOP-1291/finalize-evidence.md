### Evidência — 1º Correção

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a (worktree sujo até Finalize; branch `feature/DOP-1291-funnel-config-rest-routes`) |
| e2e | falhou — Playwright: 215 passed, 1 failed em salvar regras de negócio das configurações da empresa; 4 flaky passaram no retry. Correção pulada a pedido |
| tsc | ok |
| lint | ok |
| contraste | ok claro+escuro — toast de funil sem etapa e save REST legíveis nos dois temas |
| feedback | loading+erro API ok — save parcial abre a edição do funil já criado; limite 402 permanece no alerta |
| comportamento | aceite+overlay+clicável ok — etiqueta sem cor grava; edição de etapa salva; card do projeto aparece na coluna |

**Arquivos mexidos mas não convertidos para TypeScript**
| arquivo | motivo |
| --- | --- |
| `packages/management/src/modules/funnel/services/FunnelServices.js` | fachada legada ainda consumida por telas JS; o save REST novo permanece em `.ts` |

**Vue mexidos mas não convertidos para Composition**
| arquivo | motivo |
| --- | --- |
| `packages/management/src/modules/funnel/views/project_funnel/forms/ProjectFunnelForm.vue` | formulário Options API já existente; a correção só ajusta o save |
| `packages/management/src/modules/funnel/views/project_funnel/forms/components/StepRestrictionModal.vue` | modal Options API já existente; só o filtro de alvos do funil atual |
| `packages/management/src/modules/funnel/views/project_funnel/components/StepAssistantModal.vue` | modal Options API já existente; só a validação de destino |
| `packages/management/src/modules/project/views/ProjectFunnelKanban.vue` | kanban Options API já existente; só o match de id da etapa |

**Back**
diff: 5affcf3c..b2021d1f (+ worktree sujo até Finalize; sem Pint nesta passada)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | ok |
| mutation | pass (29 skip_sha); meta 1 pp: sim |
| coverage | pass (2 medidos + 54 skip_sha); meta 1 pp: sim |
| all test | Pest api-main: 16125 passed, 10 skipped; fronts lint ok; Vitest: 108 passed |

A última etapa não sai mais com `allow_last`. Bloqueio só aceita etapa do mesmo funil. Nome de etapa legado repetido não trava PATCH se o nome não mudou. Automação respeita `active`. Quem cria o funil recebe `view` e `edit` daquele funil. Assistente legado sem destino continua editável se o destino não muda. Escrita aninhada de funil, etapa ou filho de outro frame responde 404 antes da validação. Etiqueta e status aceitam `color` nulo. No editor, save de funil novo que falha no meio abre a edição; editar sempre grava o cabeçalho; o kanban associa o card à etapa mesmo quando o id vem como string.
