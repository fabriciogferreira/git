# DOP-1291 — [Config IA] 1.14 Front da configuração de funil passa a usar as rotas REST e as rotas antigas ficam obsoletas

_Dumped at 2026-12-26T14:40:55-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `01a20f24-f83d-71ff-8766-c76e2a7e3238`
- code: `DOP-1291`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Branch

- `feature/DOP-1291-funnel-config-rest-routes` (from [`media.md`](./media.md) timeline; do not fetch form 394)

## Description

Troca as chamadas antigas da tela de configuração de funil pelas novas rotas REST e marca as antigas como obsoletas.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Tags

_N:N project ↔ funnel tag. Branch `grupo` uses tags whose `project_funnel_id` is this dump's funnel (`286`)._

### This funnel (`286` Dev - Olie Principal)

- **Ref** (`id` 749, `project_funnel_id` 286)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Sim
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): Documentar as rotas REST de configuração de funil no management (`project-funnels` e nested: steps, tags, statuses, checklists, attachments, assistants, restrictions, blockings, reorder/archive/restore) e marcar as rotas legadas de save/get em lote como obsoletas na coleção Postman.

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
