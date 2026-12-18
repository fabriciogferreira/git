### Evidência — 2º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | skipped (user) — ver depois |
| tsc | ok (vue-tsc) |
| lint | ok |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: 5affcf3c..5390ef1b (sem Pint)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | ok |
| mutation | ok (pass; 27 passed, 8 skip_sha); meta 1 pp: sim |
| coverage | ok (pass; 9 passed, 87 skip_sha); meta 1 pp: sim |
| all test | 16381 passed / 10 skipped (api-main); e2e skipped (user) |
