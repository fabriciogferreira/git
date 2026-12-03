# DOP-1136 — [Config IA] 1.2 Funil: criar, editar, arquivar e reordenar

_Dumped at 2026-12-03T19:58:06-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a0a6a1-05d6-73b8-bf5d-30901df08f36`
- code: `DOP-1136`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite criar, editar, arquivar e reordenar funis individualmente, pela API e pelo MCP.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): Documentar no Postman/API docs: POST /management/project-funnels (criar funil); PATCH/update existente; endpoints/fluxos de arquivar, restaurar e reordenar; e as tools MCP Create/Edit/Archive/Restore/ReorderProjectFunnel (inputs, erros de frame, permissão e validação).

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
