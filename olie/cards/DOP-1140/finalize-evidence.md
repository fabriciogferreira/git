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
