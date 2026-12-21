# DOP-1134 — Configuração de funis reorganizada por partes no padrão REST (base para agentes de IA)

_Dumped at 2026-12-21T18:41:55-03:00_

Agent source of truth for board identity: [`project.slim.json`](./project.slim.json) (id, code, name, description, parent_id, children, current step, tags, docs form).

## Meta

- id: `01a0a6a0-3912-72a7-a3f7-4fd66d89a9c9`
- code: `DOP-1134`
- parent_id: `None`
- funnel: `286` Dev - Olie Principal

## Branch

- `feature/DOP-1134-ai-agents-mcp-setup` (from [`media.md`](./media.md) timeline; do not fetch form 394)

## Description

Reorganiza a configuração de funis por partes, no padrão REST, para que cada item seja alterado sozinho e agentes de IA também possam configurar a Olie.

## Current funnel step

- `1449` Não iniciado (catalog: **Não iniciado**)

## Tags

_N:N project ↔ funnel tag. Branch `grupo` uses tags whose `project_funnel_id` is this dump's funnel (`286`)._

### This funnel (`286` Dev - Olie Principal)

- **História** (`id` 584, `project_funnel_id` 286)

## Docs form (Finalize)

### [Olie] [Desenvolvimento] Documentação da api (`form_id` 762)

- **Precisa atualizar a documentação do api-main no Postman?** (`4163`): —
- **Adicione informações sobre o que precisa ser atualizado** (`4164`): —

## Children

- Card Spec also dumps each direct child when `--with-children` (default).

- `DOP-1135` — [Config IA] 1.1 Fundação: padrão da API de configuração e leitura completa do funil (id `01a0a6a0-7006-7194-8076-affe8ec875b7`)
- `DOP-1136` — [Config IA] 1.2 Funil: criar, editar, arquivar e reordenar (id `01a0a6a1-05d6-73b8-bf5d-30901df08f36`)
- `DOP-1137` — [Config IA] 1.3 Etapas: criar, editar, reordenar e excluir com segurança (id `01a0a6a1-707e-7003-9a46-3fa10245ad99`)
- `DOP-1138` — [Config IA] 1.4 Status e etiquetas do funil, com bloqueios por etapa (id `01a0a6a1-d791-7052-b975-542bba68fc03`)
- `DOP-1139` — [Config IA] 1.5 Restrições de etapa (id `01a0a6a2-3ef0-72d4-bd27-be58e1da56cc`)
- `DOP-1140` — [Config IA] 1.6 Tela de configuração de funil passa a usar os mesmos serviços (id `01a0a6a2-9b4c-7017-830c-428c80df4ede`)
- `DOP-1141` — [Config IA] 2.1 Catálogo de automações: gatilhos, condições, ações e variáveis (id `01a0a6a3-0e6a-73b1-b304-09f0d3be43a5`)
- `DOP-1142` — [Config IA] 2.2 Automações configuráveis pelo MCP (id `01a0a6a3-7f5b-73af-9aef-7ecc9c2c9460`)
- `DOP-1143` — [Config IA] Corrigir permissão para abrir uma automação (id `01a0a6a3-f053-7076-aeae-5fb5a18307ae`)
- `DOP-1291` — [Config IA] 1.14 Front da configuração de funil passa a usar as rotas REST e as rotas antigas ficam obsoletas (id `01a20f24-f83d-71ff-8766-c76e2a7e3238`)
- `DOP-1298` — [Config IA] 1.8 Checklists da etapa (id `01a22cce-4cfb-70c0-855c-0a748abfb101`)
- `DOP-1299` — [Config IA] 1.9 Anexos da etapa (id `01a22d49-e4ce-734e-a9fd-fb842a054fa3`)
- `DOP-1300` — [Config IA] 1.10 Anexos do funil (id `01a22d5d-b6fe-7072-9a86-0d58eac237a2`)
- `DOP-1301` — [Config IA] 1.11 Acesso ao funil (id `01a22d6f-356d-7127-97bd-b140bbbbaf7f`)
- `DOP-1302` — [Config IA] 1.12 Modelos de projeto do funil (id `01a22d7d-f254-71b6-a53d-cfd1cb4fee36`)
- `DOP-1306` — [Config IA] 1.13 Assistentes da etapa (id `01a23373-e538-7004-bb6f-5544170727a7`)
- `DOP-1329` — [Config IA] 1.15 Polimento: padronização e limpeza da configuração de funis (id `01a29911-8e9f-70cb-93c4-1601e54b4ed0`)
