# Gap seed — DOP-1302

- status: `ready`
- measured_at: 2026-12-06T16:26:51
- tip: `fba4a29e4ada3e855ecd3298c4a69dd379716852`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1302/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1302/worktree/git/olie/cards/DOP-1302`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Http/Controllers/FunnelController.php`
- `app/Http/Controllers/ProjectFunnelTemplateProjectsController.php`
- `app/Http/Requests/ProjectFunnel/ReplaceProjectFunnelTemplateProjectsRequest.php`
- `app/Http/Resources/ProjectFunnel/FunnelTemplateProjectResource.php`
- `app/Mcp/Servers/ManagementServer.php`
- `app/Mcp/Tools/GetProjectFunnelTemplateProjectsTool.php`
- `app/Mcp/Tools/ReplaceProjectFunnelTemplateProjectsTool.php`
- `app/Services/AI/Providers/ToolProvider.php`
- `app/Services/ProjectFunnel/GetProjectFunnelTemplateProjects.php`
- `app/Services/ProjectFunnel/ReplaceProjectFunnelTemplateProjects.php`

## Tests (change-set)

### `tests/Feature/Mcp/Tools/ProjectFunnelTemplateProjectsToolsTest.php`
- **describe:** get-project-funnel-template-projects-tool
- **it:** returns the funnel template projects list
- **it:** returns error when funnel is not found
- **it:** returns error for a funnel of another frame
- **it:** denies access without view permission
- **it:** is registered on ToolProvider and ManagementServer
- **describe:** replace-project-funnel-template-projects-tool
- **it:** replaces the template projects list and returns the updated entries
- **it:** clears all template projects when template_projects is an empty array
- **it:** rejects a non-template project
- **it:** rejects a template project from another frame
- **it:** denies replace without edit permission
- **it:** is registered on ToolProvider and ManagementServer

### `tests/Feature/ProjectFunnel/ProjectFunnelTemplateProjectsTest.php`
- **describe:** GET project-funnels/{funnel}/template-projects
- **it:** returns the linked template projects as a lean list
- **it:** forbids users without view permission
- **it:** answers 404 for a funnel of another frame
- **it:** answers 404 for a funnel id that does not exist
- **describe:** PUT project-funnels/{funnel}/template-projects
- **it:** replaces the template projects list and returns the updated entries
- **it:** clears all template projects when template_projects is an empty array
- **it:** rejects a non-template project with 422
- **it:** rejects a template project from another frame with 422
- **it:** rejects a non existent project id with 422
- **it:** forbids users without edit permission
- **it:** answers 404 for a funnel of another frame
- **describe:** FunnelController CreateProjectFunnel template_projects sync
- **it:** links template projects through the monolítico save path

## Notebook titles

- Caderno — index
- notebook_id: `01a22d7e-2e44-72a8-85df-24b405759dd7`
- default_page_id: `11826`
- pages: **2**
- [Página principal](./11826-p-gina-principal.md) (`11826`)
- [Detalhes técnicos](./11836-detalhes-t-cnicos.md) (`11836`)

## project.md excerpt

```markdown
# DOP-1302 — [Config IA] 1.12 Modelos de projeto do funil

_Dumped at 2026-12-06T16:13:07-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a22d7d-f254-71b6-a53d-cfd1cb4fee36`
- code: `DOP-1302`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite consultar e substituir a lista de modelos de projeto (template_projects) de um funil de forma isolada.

## Current funnel step

- `1449` Não iniciado (catalog: **Não iniciado**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): —
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): —

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

