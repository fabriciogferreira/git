### Evidência — 3º Correção

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a (worktree sujo até Finalize; branch `feature/DOP-1140-funnel-config-unified-api`) |
| e2e | n/a (só mapa de slug + i18n; sem fluxo novo) |
| tsc | n/a |
| lint | n/a (Format no Finalize) |
| contraste | n/a |
| feedback | toast warning para `funnel_tag_in_use` / `funnel_status_in_use` via `FireErrorMessage` |
| comportamento | formulário já encaminhava ao handler; slugs passam a ter cópia em pt-BR |

Arquivos mexidos mas não convertidos para TypeScript | motivo
| --- | --- |
| `packages/ui/src/utils/utilities.js` | utilitário compartilhado já em JS; mudança mínima no mapa `expectedWarning` |

**Back**
diff: fe328c63..worktree (sujo até o Finalize; sem Pint nesta passada)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (tooling ausente → Typecheck empty) |
| mutation | n/a nesta passada (recorte ExecuteAlign + Characterization; gates no validation) |
| coverage | n/a nesta passada (asserts novos + assertShape cobertos pelos Pest filtrados) |
| all test | filtrados: duplicate-tag 2 passed; sort_config shape 3 passed |

Bloqueantes Vinicius: (A) tags preservadas após edição pré-duplicata; (B) `assertShape` compartilhado no persist da tela; (C) front mapeia slugs in-use. Review `6351019880` e comentário `7753617714` marcados `local: resolvido` (Resolve/audit públicos no Finalize Phase B).
