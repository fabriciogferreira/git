### Evidência — 2º QA/CR pelo Fabricio

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | verificado localmente (ok) |
| tsc | ok |
| lint | ok |
| contraste | ok (tokens do tema da aplicação na tela do relatório) |
| feedback | loading+erro API ok |
| comportamento | aceite+overlay+clicável ok |

**Back**
diff: c99a25c..f33a881 (sem Pint; o teste do gate ainda está no working tree para o Finalize)
| check | resultado |
| --- | --- |
| pint | pending (Finalize) |
| phpstan | skipped (nada para checar tipo neste repo) |
| mutation | 100% no diff; meta 1 pp: sim |
| coverage | 100% no diff; meta 1 pp: sim |
| all test | 1155 passed / 1155 total |
| gap | No tests to add |
