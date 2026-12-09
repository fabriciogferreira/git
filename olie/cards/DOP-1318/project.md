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
