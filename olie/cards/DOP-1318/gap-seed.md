# Gap seed — DOP-1318

- status: `ready`
- measured_at: 2026-12-09T09:39:14
- tip: `57f094b0ea605e8c7a757ac81e06d62505fab6f8`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1318/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1318/worktree/git/olie/cards/DOP-1318`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Exceptions/Services/Billing/PaymentFailedException.php`
- `app/Http/Controllers/Billing/InvoiceController.php`
- `app/Models/Billing/PaymentIntent.php`
- `app/Services/Billing/PaymentService.php`

## Tests (change-set)

### `tests/Feature/Billing/PayInvoiceMissingBillingDataTest.php`
- **it:** answers missing_frame_billing_data without calling the gateway when the frame has no billing data
- **it:** keeps the invoice payable after the billing data is filled in
- **it:** keeps the generic payment_failed slug for gateway failures when billing data exists
- **it:** does not let a frame pay an invoice of another frame

## Notebook titles

- Caderno — index
- notebook_id: `01a25a8f-f3d1-7081-9078-1a01b4d05d2e`
- default_page_id: `12222`
- pages: **2**
- [Página principal](./12222-p-gina-principal.md) (`12222`)
- [Detalhes técnicos](./12223-detalhes-t-cnicos.md) (`12223`)

## project.md excerpt

```markdown
# DOP-1318 — Como cliente, quero preencher meus dados de cobrança na hora de pagar qualquer fatura

_Dumped at 2026-12-09T09:35:27-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a2567f-ec74-7017-aea6-ba678c7db270`
- code: `DOP-1318`
- parent_id: `None`
- funnel: `286` Dev - Olie Principal

## Description

Antes de pagar qualquer fatura (cartão, Pix ou boleto), se faltam dados de cobrança, o formulário aparece no próprio fluxo; o Pix/boleto mostra o código para pagar.

## Current funnel step

- `1452` QA/CR (catalog: **QA/CR**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): POST /api/management/billing/invoices/{invoice}/pay: novo erro 422 com message missing\_frame\_billing\_data quando a empresa não tem dados de cobrança (antes era payment\_failed).
```

