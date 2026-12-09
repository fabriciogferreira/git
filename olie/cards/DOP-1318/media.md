# Media — DOP-1318

_filter=default · 22 items_

## 01a25ac1-8d00-716c-b8e9-d20face1a19f

- at: `2026-12-09T12:22:43.000000Z`
- by: —
- type: `1`

Campo <b>Revisor</b> alterada de <s>vazio</s> para <b>Fabrício G. Ferreiraa</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>. Automação: #5625 - QA/CR e Revisão produção: ao iniciar execução, adicionar quem iniciou como Revisor

## 01a25a90-32cd-70b5-b2a9-ee5921cf06cc

- at: `2026-12-09T11:28:49.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a25a90-319a-722e-8d99-ce8b7a9bf98a

- at: `2026-12-09T11:28:49.000000Z`
- by: —
- type: `1`

Campo <b>Precisa atualizar a documentação do api-main no Postman?</b> alterada de <s>vazio</s> para <b>Sim</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a25a90-3102-706a-a8ba-426a9a8da662

- at: `2026-12-09T11:28:48.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

Documentação no Caderno: Página principal (especificação) e Detalhes técnicos.

Entrega:
- api-main #784 (mergeado): o pagamento sem dados de cobrança responde missing_frame_billing_data em vez do erro genérico.
- olie-fronts #842 (mergeado): o formulário de dados de cobrança aparece dentro do pagamento de qualquer fatura e, ao salvar, o pagamento segue.
- Correção anterior no mesmo tema: olie-fronts #839 (o QR do Pix e o boleto passam a aparecer na tela).
- Releases: api-main #785 e olie-fronts #843.

CI: olie-fronts verde. No api-main, os testes novos e a suíte de Billing/Créditos passaram (858). Dois shards falharam em 7 testes de Studio (StudioAccessControlTest) e 1 de ProjectFunnel, que falham da mesma forma na develop sem esta mudança.

## 01a25a8e-c38c-71dd-b7cf-5bb25e1b1611

- at: `2026-12-09T11:27:15.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] [[b6454d0](https://github.com/olie-ai/api-main/commit/b6454d0141baffdefc92b5205b573504721d31a1)] (develop ⬅ bugfix/DOP-1318-pix-boleto-payment-billing) Merge pull request #784 from olie-ai/bugfix/DOP-1318-pix-boleto-payment-billing

fix(billing): DOP-1318 responder missing_frame_billing_data ao pagar sem dados de cobrança

## 01a25a8e-b228-70a6-bc15-8745013618cb

- at: `2026-12-09T11:27:10.000000Z`
- by: —
- type: `1`

[[olie-fronts](https://github.com/olie-ai/olie-fronts)] [[433e9f5](https://github.com/olie-ai/olie-fronts/commit/433e9f5de3dc684c66ede099f2309aab339da8f0)] (develop ⬅ bugfix/DOP-1318-pix-boleto-payment-billing) Merge pull request #842 from olie-ai/bugfix/DOP-1318-pix-boleto-payment-billing

fix(billing): DOP-1318 pedir os dados de cobrança dentro do pagamento da fatura

## 01a25a84-564e-7057-a19e-8e832aa2d123

- at: `2026-12-09T11:15:52.000000Z`
- by: —
- type: `1`

[develop ⬅ bugfix/DOP-1318-pix-boleto-payment-billing] [fix(billing): DOP-1318 pedir os dados de cobrança dentro do pagamento da fatura](https://github.com/olie-ai/olie-fronts/pull/842) foi aberto no GitHub pelo usuário [@GuiHSilva](https://github.com/GuiHSilva) no repositório [olie-fronts](https://github.com/olie-ai/olie-fronts)


Conteúdo: Card: DOP-1318.

Qualquer pagamento de fatura (cartão, Pix ou boleto) precisa dos dados de cobrança da empresa. Sem eles, o cliente recebia um erro genérico e não sabia onde corrigir.

O que muda:
- O `InvoicePayWizard`, usado por todos os fluxos de pagamento (compra de créditos, tela da fatura, assinatura), confere os dados de cobrança antes de mostrar os meios de pagamento.
- Se faltarem, o formulário de dados de cobrança aparece ali mesmo, no lugar dos meios de pagamento, com uma explicação curta e o botão "Salvar e continuar para o pagamento". Ao salvar, o fluxo segue para o pagamento. No Pix, o código já é gerado em seguida. Em workspace pessoal, o documento já vem como CPF.
- Nada é cobrado e nenhum Pix ou boleto é gerado antes de os dados existirem.
- Usuário sem permissão para editar os dados de cobrança vê um aviso para pedir a um administrador.
- Se a checagem antecipada não puder rodar (por exemplo, por falta de permissão de leitura), o retorno `missing_frame_billing_data` da API (PR no api-main) também abre o formulário.

Validação: eslint e vue-tsc passaram sem erros. Testei localmente um frame sem dados de cobrança na compra de créditos. O formulário apareceu e foi preenchido. Ao salvar, o fluxo seguiu para os meios de pagamento, e o Pix foi gerado e confirmado.

## 01a25a84-55d6-7252-9d93-9e111c4158bb

- at: `2026-12-09T11:15:51.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/784 |</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/784 |
| olie-fronts | https://github.com/olie-ai/olie-fronts/pull/842 |</b>. Ação de: Aplicação n8n olietech

## 01a25a84-4c2b-7154-ba44-1bdb4c45d605

- at: `2026-12-09T11:15:49.000000Z`
- by: —
- type: `1`

[develop ⬅ bugfix/DOP-1318-pix-boleto-payment-billing] [fix(billing): DOP-1318 responder missing_frame_billing_data ao pagar sem dados de cobrança](https://github.com/olie-ai/api-main/pull/784) foi aberto no GitHub pelo usuário [@GuiHSilva](https://github.com/GuiHSilva) no repositório [api-main](https://github.com/olie-ai/api-main)


Conteúdo: Card: DOP-1318.

Nenhuma fatura pode ser paga sem os dados de cobrança da empresa, porque o cliente no gateway é montado a partir deles. Até agora, o endpoint de pagamento transformava esse caso no erro genérico `payment_failed`. O cliente via "não foi possível processar o pagamento", tentava de novo, trocava de Pix para boleto, e nunca descobria o que faltava. Isso aconteceu em produção com clientes reais nos últimos dias.

Agora o pagamento responde 422 com `message: missing_frame_billing_data`, que é o mesmo slug que fica gravado na tentativa de pagamento. O front usa esse retorno para abrir o formulário de dados de cobrança dentro do próprio fluxo de pagamento (PR no olie-fronts). As outras falhas continuam como `payment_failed`.

Testes novos em `PayInvoiceMissingBillingDataTest`:
- Pix, boleto e cartão sem dados de cobrança devolvem o slug novo, sem chamar o gateway.
- A fatura continua pagável depois.
- Uma falha do gateway com dados preenchidos continua `payment_failed`.
- Uma fatura de outro frame responde 404.

Validei com mutação no controller e no `PaymentIntent`. A suíte de Billing e Créditos de IA passou: 858 testes.

## 01a25a84-4b93-73cc-b237-c06d385543dd

- at: `2026-12-09T11:15:49.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>vazio</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/784 |</b>. Ação de: Aplicação n8n olietech

## 01a25680-d2bc-7017-9a64-61527c9afdf8

- at: `2026-12-08T16:33:32.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a25680-624b-7184-8744-085548c821ec

- at: `2026-12-08T16:33:04.000000Z`
- by: —
- type: `1`

Campo <b>Branch</b> alterada de <s>vazio</s> para <b>bugfix/DOP-1318-pix-boleto-payment-billing</b>. Ação de: Sistema

## 01a25680-617b-712c-8a7d-af6127bbcfd4

- at: `2026-12-08T16:33:03.000000Z`
- by: —
- type: `1`

[Gerador de branch] bugfix/DOP-1318-pix-boleto-payment-billing

## 01a25680-5430-7231-93e1-079e3f10953b

- at: `2026-12-08T16:33:00.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a25680-4186-703b-8ced-f1c5b1544721

- at: `2026-12-08T16:32:55.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 78</b>. Ação de: Sistema. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a25680-40e5-701c-84ca-4dfcc1e62b4e

- at: `2026-12-08T16:32:55.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: Sistema. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a25680-3fa6-734d-9c26-7ffd5ef3d233

- at: `2026-12-08T16:32:55.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a25680-27f1-7317-9828-f3e85c5e91ff

- at: `2026-12-08T16:32:49.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>3</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a2567f-fa7c-7386-b93b-3515f579ee58

- at: `2026-12-08T16:32:37.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: Sistema. Automação: #465 - Dev - Olie Principal-Backlog

## 01a2567f-eec4-7000-b9f6-cbd608b0fe8e

- at: `2026-12-08T16:32:34.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Backlog</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a2567f-ee21-7333-be99-64a2501bc135

- at: `2026-12-08T16:32:34.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>Bug</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a2567f-ed21-7177-9df1-de73f85b178b

- at: `2026-12-08T16:32:34.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>
