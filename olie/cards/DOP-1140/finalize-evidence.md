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
