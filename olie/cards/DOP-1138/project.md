# DOP-1138 — [Config IA] 1.4 Status e etiquetas do funil, com bloqueios por etapa

_Dumped at 2026-12-07T09:41:53-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a0a6a1-d791-7052-b975-542bba68fc03`
- code: `DOP-1138`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite gerenciar status e etiquetas do funil e definir em quais etapas eles bloqueiam o card.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): ## Novas rotas REST aninhadas em `project-funnels/{project_funnel}` (management)

Prefixo: `/api/management/project-funnels/{project_funnel}`

### Etiquetas (funnel tags)
- `GET /tags` — listar
- `POST /tags` — criar (`name`, `color` hex)
- `GET /tags/{funnel_tag}` — detalhe
- `PATCH /tags/{funnel_tag}` — atualização parcial
- `DELETE /tags/{funnel_tag}` — soft-delete (bloqueado se em uso: projetos, step restrictions, automações); remove `FunnelStepBlocking` próprios no sucesso
- `POST /tags/{funnel_tag_id}/restore` — restaurar soft-deleted

### Status (funnel statuses)
- `GET /statuses` — listar
- `POST /statuses` — criar (`name`, `color` hex, `is_conclusive`)
- `GET /statuses/{funnel_status}` — detalhe
- `PATCH /statuses/{funnel_status}` — atualização parcial
- `DELETE /statuses/{funnel_status}` — soft-delete (mesma regra de uso)
- `POST /statuses/{funnel_status_id}/restore` — restaurar

### Bloqueios por etapa (step-blockings)
- `GET|POST /tags/{funnel_tag}/step-blockings`
- `DELETE /tags/{funnel_tag}/step-blockings/{funnel_step_blocking}` (hard delete)
- `GET|POST /statuses/{funnel_status}/step-blockings`
- `DELETE /statuses/{funnel_status}/step-blockings/{funnel_step_blocking}` (hard delete)

Body de create blocking: `funnel_step_id` (mesmo funil), `automation_bypass` opcional.

### Notas
- Param de rota de tag é `{funnel_tag}` (não `{tag}` — binding global de `Tag`).
- Sem rotas de reorder (sem coluna `order`).
- Permissões: reutiliza `project_funnels.view*` / `project_funnels.edit.{id}`.
- MCP: tools equivalentes registrados no `ManagementServer` (mesmos services).

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
