### Evidência — 1º QA/CR pelo Fabricio

**Disclaimer (revisão excepcional):** card DL-102 reuniu LCV-40/33/35/37/36/41/42/38/30/14, DL-235 e DL-102 num único pacote fora do fluxo card a card. Core de produto **não** foi executado. O revisor não se responsabiliza por regressões de negócio; o retorno a Corrigir lista dívida de gates/PRs.

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | n/a |
| tsc | empty (skipped — nada para checar tipo neste repo) |
| lint | skipped (Tests — repo não alterado pelo card) |
| contraste | n/a |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: branch `feature/DL-102-locav-cards` (tip origin `183e23a`; working tree dirty com migração Pest validada em `preview` `c99a25c` e reaplicada na branch do card — ainda sem commit)
| check | resultado |
| --- | --- |
| pint | pending (Finalize) |
| phpstan | empty (skipped — nada para checar tipo neste repo) |
| mutation | pass em `preview` (88 pass / 0 fail / 3 skip_sha / 0 blocked) |
| coverage | falhou — needs_work em `preview --all` (10 pass / 27 fail / 111 skip_sha / 10 no_related_test); longe de 100% → **não** foram adicionados tests só para fechar Coverage |
| all test | pass em `preview` com Pest (1186 passed / 2 skipped); revalidação na tip limpa da DL-102 após commit da migração ainda pendente |
| gap | seed ready (manager) |

## Testes esperados

1. Commitar a migração Pest + fixes de baseline (`CompensationUpdateTest` stock_material_id; `AutomaticChargeTest` cache array) na `feature/DL-102-locav-cards` — esperado: tip limpo sem working tree sujo.
2. Reexecutar Tests / Mutation no tip commitado da DL-102 — esperado: pass.
3. Cobrir controllers/modelos com Coverage fail (Auth, User, Vehicle*, Stock, Material, Kit, ConstructionSite, Occurrence, Order, Payment, Charge, Compensation, Devolution, PickingList, Permission, Reports, MailService, ChargeMontlyJob, OrderSimple, CompensationFull, DateTimeService, StatusService, Payment model) — esperado: Coverage pass por arquivo **ou** decisão explícita de dívida aceita pelo autor.
4. Criar Vias para `no_related_test`: SystemController, ReportDayByDay/Financial/Rented/RentedDetail, ItselfFull, PasswordResetCode, QueryBuilder, ApiResponseTrait, Manufacturable — esperado: sem `no_related_test`.
5. Resolver conflitos de merge nos PRs do card — esperado: PRs mergeáveis.
6. Reexecutar Coverage no tip corrigido — esperado: `status=pass` se a equipe optar por fechar a dívida; caso contrário documentar aceite da dívida no card.
