# OS-575 — S: Campos de Texto em formulário sendo "limpos"

_Dumped at 2026-12-22T14:12:28-03:00_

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
