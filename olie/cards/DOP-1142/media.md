# Media — DOP-1142

_filter=default · 24 items_

## 01a27465-ba33-7000-8dd2-5459b8757acf

- at: `2026-12-14T11:52:33.000000Z`
- by: —
- type: `1`

Campo <b>Revisor</b> alterada de <s>vazio</s> para <b>Fabrício G. Ferreiraa</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>. Automação: #5625 - QA/CR e Revisão produção: ao iniciar execução, adicionar quem iniciou como Revisor

## 01a26655-aae3-71b2-8273-73fc7b6764d3

- at: `2026-12-11T18:20:20.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a26655-9568-70b8-9768-76169274524f

- at: `2026-12-11T18:20:14.000000Z`
- by: —
- type: `1`

Campo <b>Precisa atualizar a documentação do api-main no Postman?</b> alterada de <s>vazio</s> para <b>Sim</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a26655-6f2f-70cf-b86b-3826d89f93bd

- at: `2026-12-11T18:20:04.000000Z`
- by: —
- type: `1`

Marcado o checklist <b>Pull Request criado</b> da etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a26560-8959-72b5-8bb5-4c538bcbc2cc

- at: `2026-12-11T13:52:35.000000Z`
- by: —
- type: `1`

[feature/DOP-1141-automation-catalog ⬅ feature/DOP-1142-mcp-manage-automations] [feat(automations): DOP-1142 paginação da listagem e labels das tools](https://github.com/olie-ai/olie-fronts/pull/848) foi aberto no GitHub pelo usuário [@viniciusrvcruz](https://github.com/viniciusrvcruz) no repositório [olie-fronts](https://github.com/olie-ai/olie-fronts)


Conteúdo: ## Summary
- A listagem de automações da empresa passa a usar paginação do servidor (`page`/`perPage` + meta da API).
- Inclui traduções pt-BR/en das tools de leitura de automação usadas pelos agentes (index, details, logs).

## Test plan
- [ ] Abrir Configurações → Automações e navegar páginas / mudar itens por página
- [ ] Filtrar por status ou gatilho e confirmar que volta para a página 1
- [ ] No Studio/agente, conferir labels e descrições das tools de listar/detalhar/logs de automação

Base: `feature/DOP-1141-automation-catalog` (PR #846). Card: DOP-1142.

## 01a26560-8850-72fb-a6fd-f2d82e3fe15a

- at: `2026-12-11T13:52:34.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/790 |</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/790 |
| olie-fronts | https://github.com/olie-ai/olie-fronts/pull/848 |</b>. Ação de: Aplicação n8n olietech

## 01a26560-7b2e-730d-81a7-fc15aac81153

- at: `2026-12-11T13:52:31.000000Z`
- by: —
- type: `1`

[feature/DOP-1141-automation-catalog ⬅ feature/DOP-1142-mcp-manage-automations] [feat(automation): DOP-1142 gerenciar automações por partes via REST e MCP](https://github.com/olie-ai/api-main/pull/790) foi aberto no GitHub pelo usuário [@viniciusrvcruz](https://github.com/viniciusrvcruz) no repositório [api-main](https://github.com/olie-ai/api-main)


Conteúdo: ## Summary
- Expõe CRUD de automação por partes (casca + componentes) em REST e no Management MCP, sem depender do replace completo do SetupAutomation.
- No ToolProvider dos agentes ficam só as tools de leitura (catálogo, index, details, logs); create/edit/activate/delete ficam no ManagementServer.
- Index passa a devolver meta paginado; ativação valida o grafo mínimo e o limite do plano responde 402.

## Test plan
- [ ] Rodar `php artisan test --compact --filter=AutomationParts`
- [ ] Criar automação via POST `/automations` com grafo mínimo e ativar; conferir 402 ao estourar limite
- [ ] Adicionar/editar/remover componente via REST e via MCP Management; tentar apagar trigger e receber erro de negócio
- [ ] Conferir que o agente (ToolProvider) não lista tools de escrita de automação
- [ ] Listar automações com `page`/`perPage` e validar envelope `meta` + `automations`

Base: `feature/DOP-1141-automation-catalog` (PR #787). Card: DOP-1142.

## 01a26560-7a68-7083-b0a7-c4cbfda5f44d

- at: `2026-12-11T13:52:31.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>vazio</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/790 |</b>. Ação de: Aplicação n8n olietech

## 01a26032-8dbb-7044-83d4-145469836bca

- at: `2026-12-10T13:44:15.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a2505b-d870-7125-afd3-225d2c5926d5

- at: `2026-12-07T11:55:26.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 78</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20846-b6d4-71c2-b83f-8ce75959efe3

- at: `2026-11-23T11:59:41.000000Z`
- by: —
- type: `1`

Campo <b>Branch</b> alterada de <s>vazio</s> para <b>feature/DOP-1142-mcp-manage-automations</b>. Ação de: Sistema

## 01a20846-b687-73cc-a448-21e3929d9bcc

- at: `2026-11-23T11:59:41.000000Z`
- by: —
- type: `1`

[Gerador de branch] feature/DOP-1142-mcp-manage-automations

## 01a20846-6d3d-707a-8bb1-f5a5adcba77c

- at: `2026-11-23T11:59:22.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 77</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-6d10-718a-b7ec-944928c31dca

- at: `2026-11-23T11:59:22.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-6ce7-7395-96c7-2a0947b08ff7

- at: `2026-11-23T11:59:22.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20846-4cb6-7143-a482-16d5c450a027

- at: `2026-11-23T11:59:14.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>3</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a18cba-c45f-7099-a8d6-c4f550141c5a

- at: `2026-10-30T12:13:32.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6ad-1109-72cb-8838-da76475a0767

- at: `2026-09-15T20:05:55.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a7-8abb-7335-a2e1-b8d943f71c0b

- at: `2026-09-15T19:59:53.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a7-1476-7236-b1b6-2bda7448ce68

- at: `2026-09-15T19:59:22.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

# DOP-1142 — Automações configuráveis pelo MCP

> Conteúdo consolidado do card (negócio + técnico). Substitui o anexo técnico anterior deste card.

Entrega da fase 2 do épico DOP-1134 (Agentes de IA configurando a Olie via MCP).

**O que é:** permite que um agente de IA crie, edite, ative, desative e exclua automações, usando o catálogo de opções como guia, e consulte as últimas execuções de uma automação para conferir se ela está funcionando.

**Por que importa:** as automações são o que dá vida aos fluxos da Olie. Sem isso, o agente consegue montar o funil, mas não o comportamento automático dele.

**O que entrega:**
- Listar e ler uma automação completa (gatilho, condições e ações).
- Criar e editar automações escolhendo as opções a partir do catálogo.
- Ativar, desativar e excluir automações.
- Consultar as últimas execuções de uma automação.
- Aviso claro quando o limite do plano é atingido.
- Mesmo comportamento da tela, respeitando as mesmas permissões do usuário.

**Depende de:** DOP-1141 (catálogo de automações).

## Detalhes técnicos

Levantamento de 15/09/2026 sobre o `develop` do api-main.

### Estado atual
- **CRUD HTTP:** `apiResource('automations', AutomationController::class)` + `GET automations/{automation}/logs` (`routes/applications/management.php:467-468`).
- **Service reutilizável:** `SetupAutomation` (`app/Services/Automation/SetupAutomation.php`). Não há `FormRequest`: o controller repassa `$request->all()` (`app/Http/Controllers/AutomationController.php:61-65`, `:91-95`). `rules()` só valida `id`/`frame_id`/`title`/`active` (`SetupAutomation.php:28-36`); os componentes são validados no `ComponentValidator`.
- **Estado inicial:** cria com `active=false` e ativa em seguida. Com `FrameMaxLimitException`, fica inativa com aviso só em `objects_above_limit` (`AutomationController.php:55-73`).
- **Update é substituição total:** componentes e relations omitidos são apagados (`SetupAutomation.php:140-143`, `:191-192`).
- **Logs:** 20 últimos `AutomationLog` (Mongo) com `flow_logs` (`AutomationController.php:119-133`).
- **Proteções de execução:**
  - sem reentrada da mesma automação (`AutomationExecutionManager.php:52-78`);
  - profundidade máxima 5 (`AutomationRunInstance.php:140-148`);
  - erro num componente não aborta o fluxo;
  - `block_flow` opt-in.
- **Permissões:** `automations.index/create/edit/delete` (`PermissionsSeeder.php:104-107`). `automations.view` inexistente (bug em DOP-1143).
- **Auditoria:** `AutomationComponent` sem `LogsActivity` (risco registrado, fora do escopo).
- **Duas vias de escrita:** o save do funil também grava automações por etapa.

### Escopo
1. **Tools MCP** com os mesmos services do HTTP:
   - listar (paginado);
   - ler o grafo completo;
   - criar;
   - editar;
   - ativar/desativar;
   - excluir;
   - ler as últimas execuções.
2. **Semântica de edição (decidir e registrar):**
   - (a) substituição total com leitura prévia obrigatória e detecção de concorrência; ou
   - (b) operações por componente.
3. **Agente = usuário:** mesmo comportamento da tela ao criar e ativar.
4. **Limite de plano** como erro explícito.
5. **Descrições das tools** apontando para o catálogo (DOP-1141).
6. **Testes:**
   - happy path de cada tool;
   - sem permissão e cross-frame;
   - payload inválido com erro estruturado;
   - preservação de componentes (se a opção b);
   - limite de plano;
   - leitura de logs.

## 01a0a6a6-1984-722f-a183-a690367d0982

- at: `2026-09-15T19:58:18.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-1969-707a-9a68-820bd000017b

- at: `2026-09-15T19:58:18.000000Z`
- by: —
- type: `1`

Projeto pai <b>Agentes de IA configurando a Olie via MCP: funis e automações</b> vinculado. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a3-9224-7356-9fbf-c5a19cd5a630

- at: `2026-09-15T19:55:32.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>História</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a3-7fd3-71e7-939f-8065b3bba9e9

- at: `2026-09-15T19:55:28.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>
