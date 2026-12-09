# DOP-1183 — Automação interrompida no meio deixa o projeto em estado inconsistente

_Dumped at 2026-12-09T10:19:56-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a0f77c-7378-7189-8c8f-d061a3ded52f`
- code: `DOP-1183`
- parent_id: `None`
- funnel: `286` Dev - Olie Principal

## Description

Quando uma automação é interrompida no meio, o projeto fica pela metade e a automação para de funcionar sem avisar.

## Current funnel step

- `1454` Revisão produção (catalog: **Revisão produção**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): Endpoint `GET api/management/automations/{automation}/logs`: o campo `status` dos logs pode agora ser `running` (execução em andamento, gravada logo no início) ou `interrupted` (execução que parou no meio e foi marcada na recuperação), além de `completed` e `failed`. O formato da resposta não muda, não há campos novos nem removidos, e o limite de 20 logs continua. Atualizar a documentação e os exemplos de status do log de automação no Postman.
