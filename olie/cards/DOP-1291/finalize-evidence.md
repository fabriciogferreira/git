### Evidência — Implementation

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a (worktree sujo até Finalize; branch `feature/DOP-1291-funnel-config-rest-routes`) |
| e2e | n/a — Playwright pulado a pedido (gate Tests com `finalize-skip-gates`; Vitest unit ok) |
| tsc | ok |
| lint | ok |
| contraste | ok claro+escuro — banner de total zero no wizard de contratação |
| feedback | loading+erro API ok — sem etapas e limite 402 via Swal |
| comportamento | aceite+overlay+clicável ok — save REST na tela de configuração de funil |

**Arquivos mexidos mas não convertidos para TypeScript**
| arquivo | motivo |
| --- | --- |
| `packages/management/src/modules/funnel/services/FunnelServices.js` | fachada legada ainda consumida por telas JS; clientes REST novos já em `.ts` |
| `packages/ui/src/utils/helper.js` | util compartilhado do design system; só ajuste de `objectLimitsAlert` (titleKey) |

**Back**
diff: 5affcf3c..74db51df (+ worktree sujo até Finalize; sem Pint nesta passada)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | ok |
| mutation | pass (19 skip_sha); meta 1 pp: sim |
| coverage | pass (2 medidos + skip_sha); meta 1 pp: sim |
| all test | Pest api-main pass (reuso na árvore); fronts lint/ts-check pass |

A tela de configuração de funil grava por REST aninhado (`project-funnels` + steps/tags/checklists/attachments/assistants/restrictions/blockings). Rotas antigas de save em lote ficam fora do caminho do front. Toast de “adicione pelo menos uma etapa” e alerta de limite de objeto cobertos no fluxo local. Playwright completo ficou de fora deste handoff (OOS / fixture OS-575 ausente neste frame).
