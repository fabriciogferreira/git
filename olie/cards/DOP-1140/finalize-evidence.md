### Evidência — 5º Correção

**Back**
diff: cf529cb9..worktree sujo até Finalize (sem Pint nesta passada)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (gates depois de implementation-validation) |
| mutation | n/a (gates depois de implementation-validation) |
| coverage | n/a (gates depois de implementation-validation) |
| all test | Pest filtrado dos três findings: passou (suíte completa nos gates) |

Excluir de vez etiqueta ou status arquivado passa a apagar a linha (`withTrashed` na omissão) e libera o nome/cor. Reusar nome de etapa no mesmo save (omitir e recriar, omitir e renomear, ou trocar nomes) volta a 200. Trocar nome e cor entre dois status no mesmo save volta a 200. REST `execute()` permanece estrito. Review `6450572258` e comentário `7923925387` marcados `local: resolvido` (Resolve/audit públicos no Finalize Phase B). i18n do toast fica para DOP-1291.
