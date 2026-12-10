### Evidência — 1º Correção

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | n/a |
| tsc | n/a |
| lint | n/a |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: 224bcba..448d804 (sem Pint; a correção do workflow, do compose, do health e do User ainda não está commitada)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | n/a |
| mutation | n/a |
| coverage | n/a |
| all test | CI Unit testing falhou com 1116 failed, 1 passed; credencial do Postgres do Actions conferida localmente (sail/password autentica, root não). A suite não rodou de novo porque a mudança ainda não foi enviada. O compose padrão lista frontend, api e pgsql. |
