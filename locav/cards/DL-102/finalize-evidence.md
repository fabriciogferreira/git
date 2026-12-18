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
diff: tip `41b1fab` (branch `feature/DL-102-locav-cards`; working tree dirty: correções de `CompensationUpdateTest` / `AutomaticChargeTest` / `CoverageGapsTest` + `WorkvmCachedRefreshDatabase` local)
| check | resultado |
| --- | --- |
| pint | pending (Finalize) |
| phpstan | empty (skipped — nada para checar tipo neste repo) |
| mutation | pass (110 pass / 0 fail / 0 skip_sha / 0 blocked) — `CompensationUpdateTest` 100% |
| coverage | falhou — needs_work (35 pass / 18 fail / 1 skip_sha / 7 no_related_test) |
| all test | pass (LocavApi pest 1315 passed / 2 skipped; locav-front skipped) |
| gap | seed ready (manager); dívida de cobertura listada abaixo |

## Testes esperados

1. Cobrir `StockReplacement*` (ActionEnum, Controller, IndexRequest, Service, Model) — esperado: Coverage pass nesses arquivos.
2. Cobrir `StockController` e `StockMaterialAdjustmentService` — esperado: Coverage pass.
3. Cobrir `CustomerPaymentProfileController` e `CustomerPaymentProfileService` — esperado: Coverage pass.
4. Cobrir ramos restantes de `CompensationService`, `PaymentController`, `PaymentService`, `ChargeService`, `DevolutionController` — esperado: Coverage pass.
5. Fechar falhas de ratchet em `OrderSimple`, `ChargeController`, `ChargeMontlyJob`, `MonthlyPaymentsReportService` — esperado: Coverage pass.
6. Criar Vias para `no_related_test`: `FinancialProcessTypeEnum`, `CustomerFinancialDueDateRequest`, `ReportFinancial`, `CustomerFinancialPolicy`, `FinancialReportPolicy`, `AppServiceProvider`, `CustomerMonthlyReportService` — esperado: sem `no_related_test`.
7. Commitar no tip as correções locais de baseline (`CompensationUpdateTest` stock_material_id; `AutomaticChargeTest` cache array) — esperado: tip limpo e gates re-medidos no commit.
8. Resolver conflitos de merge nos PRs do card — esperado: PRs mergeáveis.
9. Reexecutar Coverage no tip corrigido até `status=pass`.
