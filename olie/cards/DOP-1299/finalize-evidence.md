### Evidência — 1º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | verificado localmente (ok) |
| tsc | n/a (typecheck empty) |
| lint | ok |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: d10e25b2..3f62633d (sem Pint; dirty tests de mutação/cobertura vão no tip do Finalize)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (binário ausente; typecheck empty) |
| mutation | 100% no diff; meta 1 pp: n/a |
| coverage | 100% no diff; meta 1 pp: n/a |
| all test | 15238 passed / 10 skipped (suite completa api-main) |
