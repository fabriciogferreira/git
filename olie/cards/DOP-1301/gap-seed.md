# Gap seed — DOP-1301

- status: `ready`
- measured_at: 2026-12-05T16:17:51
- tip: `fba4a29e4ada3e855ecd3298c4a69dd379716852`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1301/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1301/worktree/git/olie/cards/DOP-1301`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Http/Controllers/FunnelController.php`
- `app/Http/Controllers/ProjectFunnelAccessController.php`
- `app/Http/Requests/ProjectFunnel/ReplaceProjectFunnelAccessRequest.php`
- `app/Http/Resources/ProjectFunnel/FunnelAccessEntryResource.php`
- `app/Mcp/Servers/ManagementServer.php`
- `app/Mcp/Tools/GetProjectFunnelAccessTool.php`
- `app/Mcp/Tools/ReplaceProjectFunnelAccessTool.php`
- `app/Services/AI/Providers/ToolProvider.php`
- `app/Services/ProjectFunnel/GetProjectFunnelAccess.php`
- `app/Services/ProjectFunnel/GetProjectFunnelConfiguration.php`
- `app/Services/ProjectFunnel/ReplaceProjectFunnelAccess.php`

## Tests (change-set)

### `tests/Feature/Mcp/Tools/ProjectFunnelAccessToolsTest.php`
- **describe:** get-project-funnel-access-tool
- **it:** returns the funnel access list
- **it:** returns error when funnel is not found
- **it:** returns error for a funnel of another frame
- **it:** denies access without view permission
- **it:** is registered on ToolProvider and ManagementServer
- **describe:** replace-project-funnel-access-tool
- **it:** replaces the access list and returns the updated entries
- **it:** clears all access when access is an empty array
- **it:** rejects access for a user from another frame
- **it:** denies replace without edit permission
- **it:** is registered on ToolProvider and ManagementServer

### `tests/Feature/Mcp/Tools/ToolAnnotationsTest.php`
- **describe:** mcp tool contract
- **it:** builds every registered tool on the shared BaseTool
- **describe:** mcp tool annotations
- **it:** declares every behavior hint explicitly on all management server tools
- **it:** annotates each tool consistently with its actual behavior

### `tests/Feature/ProjectFunnel/ProjectFunnelAccessTest.php`
- **describe:** GET project-funnels/{funnel}/access
- **it:** returns the same access shape as get-project-funnels configuration
- **it:** forbids users without view permission
- **it:** answers 404 for a funnel of another frame
- **it:** answers 404 for a funnel id that does not exist
- **describe:** PUT project-funnels/{funnel}/access
- **it:** replaces the access list and returns the updated entries
- **it:** clears all access when access is an empty array
- **it:** rejects access for a user from another frame with 422
- **it:** rejects a non existent user id with 422
- **it:** rejects a non-boolean step_change with 422
- **it:** forbids users without edit permission
- **it:** answers 404 for a funnel of another frame
- **it:** does not revoke the same funnel permission name on a foreign-frame relationship

## Notebook titles

- Caderno — index
- notebook_id: `01a22d6f-5cca-7289-b3fb-61b425647e87`
- default_page_id: `11824`
- pages: **2**
- [Página principal](./11824-p-gina-principal.md) (`11824`)
- [Detalhes técnicos](./11825-detalhes-t-cnicos.md) (`11825`)

## project.md excerpt

```markdown
# DOP-1301 — [Config IA] 1.11 Acesso ao funil

_Dumped at 2026-12-05T15:17:20-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a22d6f-356d-7127-97bd-b140bbbbaf7f`
- code: `DOP-1301`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite consultar e substituir a lista de acesso de um funil de forma isolada, sem reenviar a configuração inteira.

## Current funnel step

- `1450` Em progresso (catalog: **Em progresso**)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): —
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): —

## Parent

- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- Card Spec also dumps the parent folder when `--with-parent` (default).
```

