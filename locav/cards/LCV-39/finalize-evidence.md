### Evidência — Implementation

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
diff: cb68f2e..working tree (sem Pint; commit ainda não criado)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | n/a |
| mutation | 100% no diff; meta 1 pp: sim |
| coverage | 100% no diff; meta 1 pp: sim |
| all test | 1144 passed / 1144 total |

### Evidência — 1º Correção

**Back**
diff: working tree (comentários de import + rule; sem Pint)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | n/a |
| mutation | n/a (só comentários) |
| coverage | n/a (só comentários) |
| all test | 13 passed / 13 total (UserPaymentMethodsTest via sandbox) |
