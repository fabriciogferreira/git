### Evidência — 1º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | verificado localmente (ok) |
| tsc | ok |
| lint | ok |
| contraste | ok claro+escuro |
| feedback | loading+erro API ok |
| comportamento | aceite+overlay+clicável ok |

**Back**
diff: c99a25c..bf8b3f1 (sem Pint; testes do revisor ainda no working tree)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | n/a |
| mutation | 100% in-scope no diff; meta 1 pp: n/a |
| coverage | 100% in-scope no diff; meta 1 pp: n/a |
| all test | 1165 passed / 1165 total |
