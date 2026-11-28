# Media — DOP-1138

_filter=default · 16 items_

## 01a218fd-16e5-7191-9ffb-dfa12ac99035

- at: `2026-11-26T17:52:49.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a20f25-927c-7074-8569-1391533ac24c

- at: `2026-11-24T20:00:50.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

Ajuste de escopo 24/11 (padrão REST do épico DOP-1134) no Caderno, página "Padrão REST (ajuste 24/11)": rotas aninhadas para tags, statuses e bloqueios, incluindo GET de lista e item, e respostas via API Resource.

## 01a20846-ac86-718e-a757-2e8d66f14569

- at: `2026-11-23T11:59:39.000000Z`
- by: —
- type: `1`

Campo <b>Branch</b> alterada de <s>vazio</s> para <b>feature/DOP-1138-funnel-status-tags-step-blocking</b>. Ação de: Sistema

## 01a20846-ac3b-712e-ab3d-40d2bf5c9dc8

- at: `2026-11-23T11:59:39.000000Z`
- by: —
- type: `1`

[Gerador de branch] feature/DOP-1138-funnel-status-tags-step-blocking

## 01a20846-68c1-726f-8dca-93a564f84ddb

- at: `2026-11-23T11:59:21.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 77</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-6892-70f1-90b2-57ac52f2b9b9

- at: `2026-11-23T11:59:21.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-686a-701a-8fd1-060f256a08aa

- at: `2026-11-23T11:59:21.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20846-4bdc-729c-865e-e34c9f144710

- at: `2026-11-23T11:59:14.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>3</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a18cba-c3c6-7133-912a-a8c5231c8fc5

- at: `2026-10-30T12:13:32.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6ad-0056-7119-bbf9-bbc30592a1bb

- at: `2026-09-15T20:05:50.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a7-5524-7254-960b-b9327d0d17a6

- at: `2026-09-15T19:59:39.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-17d2-725e-b90f-25d6d5d931fc

- at: `2026-09-15T19:58:18.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-17ac-7009-b12e-f475cf650fa9

- at: `2026-09-15T19:58:18.000000Z`
- by: —
- type: `1`

Projeto pai <b>Agentes de IA configurando a Olie via MCP: funis e automações</b> vinculado. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-0883-7009-a178-1f054770c5a5

- at: `2026-09-15T19:58:14.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

# DOP-1138 — Status e etiquetas do funil, com bloqueios por etapa

> Conteúdo consolidado do card (negócio + técnico). Substitui o anexo técnico anterior deste card.

Entrega da fase 1 do épico DOP-1134 (Agentes de IA configurando a Olie via MCP).

**O que é:** permite criar, editar e remover os status e as etiquetas de um funil, e definir em quais etapas um card com aquele status ou etiqueta fica bloqueado. Tudo pela API e por um agente de IA via MCP.

**Por que importa:** hoje status e etiquetas só podem ser alterados salvando o funil inteiro. O que não é enviado junto é apagado de forma definitiva, sem possibilidade de recuperar. Para um agente, isso é um risco alto.

**O que entrega:**
- Criar, editar e remover status do funil, incluindo marcar se um status significa conclusão.
- Criar, editar e remover etiquetas do funil, com nome e cor validados.
- Remoção que pode ser recuperada, em vez de apagar para sempre.
- Aviso claro ao tentar remover um status ou etiqueta que ainda está em uso.
- Configurar em quais etapas cada status ou etiqueta bloqueia o card.
- Tudo disponível para o agente via MCP, respeitando as mesmas permissões do usuário.

**Depende de:** DOP-1135 (fundação).

## Detalhes técnicos

Levantamento de 15/09/2026 sobre o `develop` do api-main.

### Modelos
- **`FunnelStatus`** (`app/Models/FunnelStatus.php`), com `is_conclusive`.
- **`FunnelTag`** (`app/Models/FunnelTag.php`): a etiqueta de funil real. Não confundir com `Tag`/`Taggable` (genérico) nem com `ProjectTag` (pivot).
- **`FunnelStepBlocking`**: bloqueio etapa × etiqueta/status.

### Estado atual
- **Etiquetas:** só via `tags[]` do `FunnelController::CreateProjectFunnel` (`app/Http/Controllers/FunnelController.php:648-738`). Omitidas → `forceDelete()` (`:736-738`), apesar de `SoftDeletes`.
- **Status:** só via `funnel_status[]` (`:741-811`). Omitidos → `forceDelete()` (`:809-811`).
- **Unicidade** `name + color + project_funnel_id` só pelo banco, via `QueryException` (`:697-705`). Cor é string livre.
- **Bloqueios:** dentro de `tags[].funnel_step_blockings` (`:707-733`) e `funnel_status[].funnel_step_blockings` (`:778-804`), com frame validado por `whereHas` (`:712-716`, `:783-787`).
- **Já é service:** aplicar/remover etiqueta em projeto (`ToggleProjectFunnelTag`).
- **Permissão:** sem Policy própria; herda do funil pai.
- **Convenção de exclusão** (`docs/concepts/soft-delete-and-cascade.md`): status e etiqueta são *Reference* para projetos, restrições e automações.

### Escopo
1. **CRUD de status** (`name`, `color`, `is_conclusive`) com soft delete e restore.
2. **CRUD de etiquetas** (`name`, `color`) com soft delete e restore; cor validada (hex); unicidade como erro de validação (422).
3. **Exclusão de item em uso:** exceção de domínio listando:
   - projetos marcados;
   - restrições com `target_tag_id`/`target_status_id`;
   - bloqueios;
   - automações que referenciam via `AutomationComponentRelation`.

   Definir a regra e documentar.
4. **CRUD de bloqueios** por etapa, validando mesmo funil e frame.
5. **Tools MCP** equivalentes.
6. **Testes:**
   - happy path;
   - sem permissão, cross-frame e item de outro funil;
   - cor inválida;
   - duplicado;
   - exclusão em uso;
   - restore;
   - bloqueio com etapa de outro funil.

### Atenção
Até o DOP-1140, a tela continua usando `forceDelete`, e as duas vias terão exclusão diferente.

## 01a0a6a1-e649-718a-ab2b-510ed787be9a

- at: `2026-09-15T19:53:43.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>História</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a1-d814-7018-b73d-64fe8d57783b

- at: `2026-09-15T19:53:39.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>
