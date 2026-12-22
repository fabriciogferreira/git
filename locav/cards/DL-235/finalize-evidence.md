### Evidência — 1º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | n/a (manager Tests cobre lint; suíte e2e do autor no PR) |
| tsc | ok |
| lint | ok |
| contraste | ok (código e prints do card; sessão ao vivo indisponível neste host-card) |
| feedback | ok (loading e erro com retry no código da tela) |
| comportamento | ok (duas tabelas, seletor mês/ano, totais e admin-only no código e nos prints) |

**Back**
diff: c99a25c..16f846c (sem Pint)
| check | resultado |
| --- | --- |
| pint | pending (Finalize) |
| phpstan | n/a (nada para checar tipo neste repo) |
| mutation | 100% no diff; meta 1 pp: sim |
| coverage | 100% no diff; meta 1 pp: sim |
| all test | 1156 passed / 1156 total |
| gap | sem testes a acrescentar |
