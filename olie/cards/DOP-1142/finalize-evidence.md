### Evidência — 1º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | verificado localmente (ok) — 194 passed, 10 flaky, 15 skipped |
| tsc | ok (vue-tsc) |
| lint | ok |
| contraste | n/a (só labels de tools / paginação) |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: 5affcf3c..ba70a50f (sem Pint)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (binário ausente no typecheck local; CI run-phpstan SUCCESS) |
| mutation | ok (pass; 21 skip_sha no tip; meta 1 pp: sim) |
| coverage | needs_work (5 passed, 2 failed skipped pelo revisor — código morto mantido); meta 1 pp: parcial |
| all test | 16141 passed / 10 skipped (api-main); e2e ok |
