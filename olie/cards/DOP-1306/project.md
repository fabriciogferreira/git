# DOP-1306 — [Config IA] 1.13 Assistentes da etapa

_Dumped at 2026-12-09T10:05:01-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a23373-e538-7004-bb6f-5544170727a7`
- code: `DOP-1306`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite consultar e gerenciar assistentes de uma etapa pelas rotas REST aninhadas no funil e pelo MCP, sem reenviar a configuração inteira.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): ## Nested step assistants

Documentar o CRUD aninhado:

`/project-funnels/{project_funnel}/steps/{step}/assistants`

- `GET` index, `POST` store, `GET` show, `PATCH`/`PUT` update, `DELETE` destroy
- Path params: `project_funnel`, `step`, `assistant`
- Soft-delete / 402 / ownership do funil conforme a implementação

As rotas legadas em `/steps/{step}/assistants` continuam (tela atual até DOP-1291); marcar como supersedidas no Postman se fizer sentido.

### Correção QA/CR

`PATCH`/`edit` que deixar o assistente sem destino de resultado (`result_as_media` falso e `result_as_dynamic_form` vazio) responde **422**.

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
