### Evidência — 1º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | n/a (falhas de outros cards; gate skipped) |
| tsc | n/a (typecheck empty) |
| lint | ok |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: 10bf0e93..c720f4fd (sem Pint; dirty tests de mutação/cobertura vão no tip do Finalize)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (binário ausente; typecheck empty) |
| mutation | pass (in-scope; skip_sha/equivalent) |
| coverage | pass (in-scope) |
| all test | 15441 passed / 10 skipped (suite completa api-main) |
