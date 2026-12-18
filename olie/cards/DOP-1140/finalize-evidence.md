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
