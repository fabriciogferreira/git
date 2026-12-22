### Evidência — 1º QA/CR pelo Fabrício

O card pede incluir **indenização** no relatório de **pagamentos a receber**, no mesmo espírito do mensal de clientes.

Na branch revisada (`feature/DL-102-locav-cards`) a tela **Pagamentos a receber e recebidos** lista indenização pela data de criação e o saldo em aberto. Isso **não está em `preview`**: lá não existe `/dashboard/reports/payments-monthly`. Os PRs de junho deste card (#205 / #303) alteraram só o mensal de clientes. O handoff “Já estava adicionado no código mesmo o card não sendo marcado como finalizado” não confere com o que está mergeado.

Os PRs abertos ligados no histórico do card (`LocavApi#222` e `LocavFront#326`) estão com conflito de merge e não entram em `preview` até isso ser resolvido.

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | n/a (não verificado localmente nesta revisão) |
| tsc | ok (4 erros fora do change-set) |
| lint | ok (0 errors) |
| contraste | n/a (stack do card sem UI no ar) |
| feedback | n/a (stack do card sem UI no ar) |
| comportamento | falhou — em `preview` a rota do relatório mensal de pagamentos a receber não existe |

**Back**
diff: 5c6bb58..183e23a (sem Pint)
| check | resultado |
| --- | --- |
| pint | n/a |
| phpstan | skipped (nada para checar tipo neste repo) |
| mutation | falhou — needs_work (8 pass / 6 fail / 0 skip_sha / 1 blocked) |
| coverage | falhou — needs_work (20 pass / 6 fail / 22 skip_sha / 13 no_related_test) |
| all test | 1273 passed |
| gap | ok — nenhum teste a acrescentar para o requisito do card |

## Achados

1. Em `preview`, o relatório **Pagamentos a receber** (mês) não existe; o usuário não consegue ver indenização nessa tela.
2. A afirmação de que a indenização já estava no código não se confirma no que está mergeado em `preview`. Os PRs de junho só cobriram o mensal de clientes.
3. A entrega atual está nos PRs da branch `feature/DL-102-locav-cards`, que não mergeiam por conflito.

## Testes esperados

1. Em `preview` (depois do merge), abrir **Pagamentos a receber** do mês corrente com uma indenização pendente criada nesse mês — esperado: a linha aparece como **Indenização**, com valor cobrado, pago e a receber.
2. Indenização cancelada ou criada no mês seguinte — esperado: não entra no a receber daquele mês.
3. Indenização parcialmente paga no mês — esperado: permanece o saldo em aberto; quitada some da lista de a receber.
4. Relatório mensal de clientes continua mostrando indenização como no DL-237 — esperado: passa, sem regressão.
5. Resolver os conflitos de `LocavApi#222` e `LocavFront#326` — esperado: PRs mergeáveis em `preview`.
6. Coverage: `Order.php` (File raw 66.1% vs ratchet 100%), `StockReplacementService.php` (linhas 33, 80, 107), `PaymentFull.php` (95.0%), `CustomerPaymentProfileService.php` (97..102, 133, 137, 187, 190), `ChargeMontlyJob.php` (129, 169), `OrderSimple.php` (81.5%) — esperado: Coverage `pass` nesses arquivos.
7. Coverage `no_related_test`: `FinancialProcessTypeEnum`, `ChargeController`, `DevolutionController`, `PaymentController`, `StockController`, `CustomerFinancialDueDateRequest`, `ReportFinancial`, `CustomerFinancialPolicy`, `AppServiceProvider`, `ChargeService`, `CustomerMonthlyReportService`, `PaymentService`, `StockMaterialAdjustmentService` — esperado: cada um com Via e Coverage medido.
8. Mutation: `CustomerPaymentProfileTest` (L46, L47), `MonthlyUsageTest` (L68, L79, L92, L121, L122 e demais in-scope), `ReportsConsistencyTest` (L46, L47), `StockReplacementTest` (L105, L112, L122, L123 e demais), `CustomerPaymentMethodsTest` (L29), `UserPaymentMethodsTest` (L278, L29) — esperado: mutantes in-scope mortos ou equivalentes justificados.
9. Mutation: `AutomaticChargeTest` com suíte inicial vermelha — esperado: suíte verde e Mutation `pass`.
10. Depois do merge/correção, reexecutar Coverage, Mutation, Tests e Typecheck no tip novo — esperado: gates `pass` (ou dívida explicitamente aceita no card).
