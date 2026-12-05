# Gap seed — DOP-1300

- status: `ready`
- measured_at: 2026-12-04T21:12:45
- tip: `fba4a29e4ada3e855ecd3298c4a69dd379716852`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1300/worktree/api-main`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-dop-1300/worktree/git/olie/cards/DOP-1300`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[]. Report exactly one exit: **No tests to add** or **Tests to add** (title + description each). Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## App files (change-set)

- `app/Http/Controllers/ProjectFunnelAttachmentController.php`
- `app/Http/Requests/ProjectFunnel/StoreProjectFunnelAttachmentRequest.php`
- `app/Http/Requests/ProjectFunnel/UpdateProjectFunnelAttachmentRequest.php`
- `app/Http/Resources/ProjectFunnel/FunnelAttachmentResource.php`
- `app/Mcp/Servers/ManagementServer.php`
- `app/Mcp/Tools/CreateFunnelAttachmentTool.php`
- `app/Mcp/Tools/DeleteFunnelAttachmentTool.php`
- `app/Mcp/Tools/EditFunnelAttachmentTool.php`
- `app/Mcp/Tools/IndexFunnelAttachmentsTool.php`
- `app/Services/AI/Providers/ToolProvider.php`
- `app/Services/ProjectFunnel/FunnelAttachment/DeleteFunnelAttachment.php`
- `app/Services/ProjectFunnel/FunnelAttachment/IndexFunnelAttachments.php`
- `app/Services/ProjectFunnel/FunnelAttachment/StoreFunnelAttachment.php`
- `app/Services/ProjectFunnel/FunnelAttachment/UpdateFunnelAttachment.php`

## Tests (change-set)

### `tests/Feature/Mcp/Tools/FunnelAttachmentToolsTest.php`
- **it:** registers funnel attachment tools on the management server
- **it:** publishes only the index tool in the agent ToolProvider catalogue
- **it:** creates a url attachment and lists it like the nested http route
- **it:** links an orphan attachment via the create tool
- **it:** edits and soft-deletes a url attachment via tools
- **it:** rejects linking an already-linked or foreign-frame attachment
- **it:** does not find a funnel of another frame on index
- **it:** denies create without project_funnels.edit via tester3

### `tests/Feature/ProjectFunnel/FunnelAttachment/ProjectFunnelAttachmentCrudTest.php`
- **it:** lists creates updates and soft-deletes nested funnel attachments
- **it:** links an orphan attachment to the funnel via nested post
- **it:** rejects linking an attachment that is already linked or from another frame
- **it:** returns 404 when the attachment belongs to another funnel or the funnel is from another frame
- **it:** rejects updating a non-url attachment
- **it:** rejects mutually exclusive or incomplete store payloads
- **it:** denies mutate without project_funnels.edit and index without view
- **it:** keeps the flat funnel-attachments route working

## Notebook titles

- Caderno — index
- notebook_id: `01a22d5e-4397-7259-910b-f566112dcf95`
- default_page_id: `11821`
- pages: **2**
- [Página principal](./11821-p-gina-principal.md) (`11821`)
- [Detalhes técnicos](./11822-detalhes-t-cnicos.md) (`11822`)

## project.md excerpt

```markdown
# DOP-1300 — [Config IA] 1.10 Anexos do funil

_Dumped at 2026-12-04T17:28:52-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, current step, docs form).

## Meta

- id: `01a22d5d-b6fe-7072-9a86-0d58eac237a2`
- code: `DOP-1300`
- parent_id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- funnel: `286` Dev - Olie Principal

## Description

Permite vincular e gerenciar anexos do funil pelas rotas REST aninhadas, sem reenviar a configuração inteira.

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

