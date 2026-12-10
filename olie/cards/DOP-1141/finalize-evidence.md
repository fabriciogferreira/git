### Evidência — 1º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | falhou (192 passed, 11 failed, 3 flaky, 13 skipped) |
| tsc | ok (vue-tsc no lint do management) |
| lint | ok (warnings pré-existentes; exit 0) |
| contraste | ok claro+escuro |
| feedback | n/a (só rótulos da tool) |
| comportamento | aceite+overlay+clicável ok |

**Back**
diff: 10bf0e93..7438f47e (sem Pint)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (binário ausente; typecheck empty) |
| mutation | needs_work (3 passed, 7 failed, 1 skipped_sha); meta 1 pp: não |
| coverage | needs_work (4 passed, 6 failed, 51 sem teste relacionado); meta 1 pp: não |
| all test | 14900 passed / 10 skipped (suite completa api-main); e2e falhou |
