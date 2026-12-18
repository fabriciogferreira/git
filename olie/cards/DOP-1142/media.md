# Media — DOP-1142

_filter=default · 34 items_

## 01a28898-53c3-717a-af88-7ff4f88e7d74

- at: `2026-12-18T10:00:14.000000Z`
- by: —
- type: `1`

<u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>, este item precisa de atenção pois resta 1 dia para finalizar o sprint atual.

## 01a28460-70f1-7094-bce8-d6303bdfa02c

- at: `2026-12-17T14:20:42.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a27ba0-3efd-7313-85d6-2a3c6ee5084b

- at: `2026-12-15T21:33:49.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a279ad-7512-72b6-8806-83c86d81156c

- at: `2026-12-15T12:29:00.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a279ad-6c6a-71e9-96c0-6373e4ea89bf

- at: `2026-12-15T12:28:58.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

<u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz> voltou para correção. Os pontos detalhados estão no review do PR:
- Um PATCH de componente só com variant pula toda a validação, e um variant inválido devolve 500.
- O create de componente com id existente sobrescreve o componente: o trigger vira ação.
- As relations do trigger aceitam qualquer model, e a index-automations-tool devolve dados de outro frame.

PR: https://github.com/olie-ai/api-main/pull/790

## 01a279ad-5510-7145-92f3-4e95e8be26cf

- at: `2026-12-15T12:28:52.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] [feat(automation): DOP-1142 gerenciar automações por partes via REST e MCP](https://github.com/olie-ai/api-main/pull/790) recebeu uma revisão 

Revisão do DOP-1142 (delta ba70a50f..25bcb65d). Todos os pontos abaixo precisam ser corrigidos antes do merge. O centro do card é o agente editar automações; ele vai mandar patch parcial e payload caótico, e o erro tem que aparecer **ao salvar**, não na execução.

### 1. Trocar só o `variant` pula toda a validação
- **Onde:** `UpdateAutomationComponent.php:80-82` e `:106`.
- **Cenário:** `edit-automation-component-tool {component_id, variant: "webhook_dispatch_action"}` sem `config`/`relations`. Como `$payload === []`, `validateConfigs` e `validateRelations` não rodam, e o componente é salvo com as configs e relations da variante antiga.
- **Valor inexistente dá 500:** `variant: "xyz"` (ou um `conditional_case` inválido) vira `ValueError` no cast do enum e cai em 500 `unknown_error`, não em 422.
- **Testes:** os testes D5 sempre mandam `config` junto.
- **Correção esperada:**
  - Ao mudar o variant, validar o estado mesclado (o gravado mais o enviado) ou exigir `config`/`relations`.
  - Validar os enums no request.
  - Testar o patch só com `variant`.

### 2. A criação de componente sobrescreve componente existente
- **Onde:** `StoreAutomationComponent.php:76` e `:96-104`, junto com `UpsertAutomationComponents.php:43-46`.
- **Mesma automação:** um `create` com o `id` do trigger e `type: "action"` passa, porque o grafo mesclado ainda tem o trigger antigo. O `updateOrCreate` então converte o trigger em ação, e a automação fica sem trigger. Isso contorna `typeChangeForbidden` e `triggerDeleteForbidden`.
- **Outra automação:** um `id` que pertence a outra automação dá PK duplicada e 500.
- **Schema enganoso:** a tool descreve `id` como "Optional permanent component UUID", mas `id` não está no `$fillable`.
- **Correção esperada:** não aceitar `id` na criação, ou recusar um `id` que já existe.

### 3. O `type` não é conferido contra a `variant`
- **Onde:** `ComponentValidator.php:153-154`.
- **Cenário:** `create-automation-component-tool {type: "action", variant: "project_step_moved_trigger"}` é salvo, e toda execução dá `variant_class_not_found`.
- **Correção esperada:** comparar com `ComponentDefinitionRegistry::get($variant)->type()` em todas as vias de escrita.

### 4. Leitura de dados de outro frame pelas relations do trigger
- **Onde:**
  - `AbstractComponentDefinition.php:85`: retorna cedo para TRIGGER.
  - `ProjectContentAddedTriggerDefinition`: não tem `validateRelations`.
  - `ComponentValidator.php:161`: `model_type` aceita qualquer string.
  - `IndexAutomations.php:29` e `AutomationResource.php:41`: serializam `$relation->model` inteiro.
- **Cenário:**
  1. `create-automation-tool` com trigger `project_content_added_trigger` e `relations: [{model_type: "App\\Models\\FormAnswer", model_id: 123}]`.
  2. `index-automations-tool` devolve o registro inteiro, de qualquer frame.
  - O id é inteiro, então dá para enumerar.
- **Correção esperada:** recusar relations não declaradas em `relations()` da definition, com teste cross-frame.

### 5. Validar depois do `save()` infla o contador de uso
- **Onde:** `StoreAutomation.php:63-69`.
- **Problema:** `UsageLimitObserver::creating` incrementa o contador no Redis antes de `validateConfigs`/`validateRelations`. O 422 faz rollback no banco, mas o cache fica com +1. Um agente que erra e tenta de novo chega a um 402 falso.
- **Correção esperada:** validar antes do `save()`.

### 6. `project_scope` filtrado com filtro vazio
- **Onde:** `ComponentValidator.php:130` (a regra virou `!filterWasProvided && !hasStored`).
- **Problema:** `{scope: filtered, filter: []}` agora é aceito em todas as vias, inclusive na tela pelo `SetupAutomation`. O `Persist` zera o filtro e mantém `filtered`, então a ação nunca roda e ninguém é avisado.
- **Correção esperada:** recusar, ou exigir a troca de escopo ao limpar o filtro.

### 7. Corrida em exclusões paralelas
- **Onde:** `DeleteAutomationComponent.php:60-84`. Não há `lockForUpdate` na automação.
- **Cenário:** dois deletes em paralelo, cada um para uma das duas únicas ações, passam no `validateMinimumGraph`. A automação fica só com o trigger.
- **Correção esperada:** travar a automação na transação.

### 8. Ordem de deploy
- **Problema:** a listagem agora é paginada. Se a API subir antes do olie-fronts #848, a tela mostra só 30 automações.
- **Correção esperada:** garantir o deploy conjunto, ou manter compatibilidade.

Os pontos do DOP-1141 (#787) também valem aqui, porque este PR está empilhado sobre ele.

## 01a2761f-9bc8-7183-a45b-4d8aa80685d6

- at: `2026-12-14T19:55:12.000000Z`
- by: —
- type: `1`

[[olie-fronts](https://github.com/olie-ai/olie-fronts)] O PR [feat(automations): DOP-1142 paginação da listagem e labels das tools](https://github.com/olie-ai/olie-fronts/pull/848) foi aprovado por [fabriciogferreira](https://github.com/fabriciogferreira): Colleague review Pass.

## 01a2761f-98b5-710c-850c-5bfa0d8529f3

- at: `2026-12-14T19:55:11.000000Z`
- by: —
- type: `1`

[[api-main](https://github.com/olie-ai/api-main)] O PR [feat(automation): DOP-1142 gerenciar automações por partes via REST e MCP](https://github.com/olie-ai/api-main/pull/790) foi aprovado por [fabriciogferreira](https://github.com/fabriciogferreira): Colleague review Pass.

## 01a2761f-9124-714a-816e-a1e2f86c4645

- at: `2026-12-14T19:55:09.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Validação</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a2761f-8c08-72a7-abb1-4200239e2b3b

- at: `2026-12-14T19:55:08.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 1º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | verificado localmente (ok) — 194 passed, 10 flaky, 15 skipped |
| tsc | ok (vue-tsc) |
| lint | ok |
| contraste | n/a (só labels de tools / paginação) |
| feedback | n/a |
| comportamento | n/a |

**Back**
diff: 5affcf3c..ba70a50f (sem Pint)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (binário ausente no typecheck local; CI run-phpstan SUCCESS) |
| mutation | ok (pass; 21 skip_sha no tip; meta 1 pp: sim) |
| coverage | needs_work (5 passed, 2 failed skipped pelo revisor — código morto mantido); meta 1 pp: parcial |
| all test | 16141 passed / 10 skipped (api-main); e2e ok |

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
