# Gap seed — OS-575

- status: `ready`
- measured_at: 2026-12-21T09:44:49
- tip: `d2e2e09ccdd3e4e284be36ae80f5f8cbf964dfde`
- api_main: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-os-575/worktree/api-main`
- worktree: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-os-575/worktree`
- spec_dir: `/home/fabricio/.local/share/workvm/host-cards/olie/olie-os-575/worktree/git/olie/cards/OS-575`

**agent_action:** Compare requirements (project.md excerpt + notebook titles + spec_dir files) with tests[] from every changed repo (Pest, Vitest, Playwright, Cypress, other suite files). Report exactly one exit: **No tests to add** or **Tests to add** (title + description + repo/layer each). Missing front tests are gaps even when Pest is complete. Do not MCP-rebuild the card. Do not implement unless user sends `add`.

## Repos (change-set)

- `api-main` (pest, clean, 0 path(s))
- `olie-fronts` (front, changed, 13 path(s))
  - `packages/management/src/layouts/ExternalContainer.vue`
  - `packages/management/src/locales/content/en.json`
  - `packages/management/src/locales/content/pt-br.json`
  - `packages/management/src/modules/project/views/ProjectDetails.vue`
  - `packages/management/src/modules/project/views/ProjectSharedView.vue`
  - `packages/management/src/modules/project/views/components/details/header/ProjectHeaderInfo.vue`
  - `packages/management/src/modules/project/views/components/funnel_kanban/ProjectCardDropdown.vue`
  - `packages/ui/src/components/forms/pivot_component/PivotAnswersForm.vue`
  - `packages/ui/src/components/forum/BaseForum.vue`
  - `packages/ui/src/components/forum/composables/useForum.js`
  - `packages/ui/src/components/modals/dynamic_modal/DynamicModal.vue`
  - `packages/ui/src/components/modals/dynamic_modal/UnsavedChangesPrompt.vue`
  - `packages/ui/src/composables/useUnsavedChangesPrompt.ts`
- `backoffice` (front, clean, 0 path(s))
- `landing` (front, clean, 0 path(s))
- `websocket` (front, clean, 0 path(s))
- `olie-front-tests` (e2e, changed, 1 path(s))
  - `tests/features/form-unsaved-markdown.spec.ts`

## App files (api-main change-set)

_none_

## Tests (change-set, every repo)

### `olie-front-tests` / `tests/features/form-unsaved-markdown.spec.ts` (playwright)
- **describe:** form unsaved markdown
- **test:** keeps unsaved markdown after a real browser tab switch
- **test:** keeps unsaved markdown after adding a tag
- **test:** warns before leaving the forms tab with unsaved answers
- **test:** warns when markdown is typed immediately after opening the editor
- **test:** keeps immediately typed markdown after a real browser tab switch
- **test:** unsaved prompt stays readable in light and dark theme

## Notebook titles

- Caderno

## project.md excerpt

```markdown
# OS-575 — S: Campos de Texto em formulário sendo "limpos"

_Dumped at 2026-12-21T09:22:33-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `01a1d5d1-c7e8-711a-8beb-eda5352ddb77`
- code: `OS-575`
- parent_id: `None`
- funnel: `286` Dev - Olie Principal

## Branch

- `bugfix/OS-575-prevent-form-text-loss` (from [`media.md`](./media.md) timeline; do not fetch form 394)

## Description

1. Em algumas situações em que está sendo feita uma documentação em componentes de texto livre (md) no Formulário e percorro abas abertas do navegador, quando retorno a aba da Olie onde estava documentando, o texto limpo do componente. Acredito possa vir de algum refresh na tela.

2. A mesma coisa acontece quando adiciona por exemplo uma etiqueta na task, e atualmente é feito um refresh na tela. Se algo ainda não foi salvo no Markdown, também é perdido.

Sugestão: Em qualquer refresh da tela, validar se há conteúdo pendente de persistência, e notificar o usuário.

## Current funnel step

- `1452` QA/CR (catalog: **QA/CR**)

## Tags

_N:N project ↔ funnel tag. Branch `grupo` uses tags whose `project_funnel_id` is this dump's funnel (`286`)._

### Other funnels

- **Bug - Mapeado** (`id` 619, `project_funnel_id` 304)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): Não
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): —
```

