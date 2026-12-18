# PRs do card

_Dumped at 2026-12-17T21:21:21-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/api-main#790

- title: feat(automation): DOP-1142 gerenciar automações por partes via REST e MCP
- state: `OPEN`
- reviewDecision: `CHANGES_REQUESTED`
- branch: `feature/DOP-1142-mcp-manage-automations`
- url: https://github.com/olie-ai/api-main/pull/790
- mergeable: `MERGEABLE`
- mergeStateStatus: `BLOCKED`

### Checks

- **lint-commits** · workflow `Conventional Commits` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50067419672/job/154353695048

- **tests (shard 1/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50067419697/job/154353696415

- **tests (shard 2/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50067419697/job/154353696315

- **tests (shard 3/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50067419697/job/154353696201

- **tests (shard 4/4)** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50067419697/job/154353696262

- **run-phpstan** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50067419697/job/154353695764

- **complete-tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/api-main/actions/runs/50067419697/job/154360866481

- **security/snyk (guilherme22001)** · workflow `—` · status `SUCCESS` · conclusion `SUCCESS`
  - url: https://app.snyk.io/org/guilherme22001/pr-checks/0b4f5603-0b15-40f6-9d22-9a2af4f921b0

### Reviews

- **fabriciogferreira** · `APPROVED` · 2026-12-14T19:55:06Z · review `6338445438`
- local: `aberto`

Colleague review Pass.

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-12-15T12:28:49Z · review `6351030167`
- local: `aberto`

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

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## olie-ai/olie-fronts#848

- title: feat(automations): DOP-1142 paginação da listagem e labels das tools
- state: `OPEN`
- reviewDecision: `—`
- branch: `feature/DOP-1142-mcp-manage-automations`
- url: https://github.com/olie-ai/olie-fronts/pull/848
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **Lint** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/50073493665/job/154374904875

- **Lint commit messages** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/50073493665/job/154374905628

### Reviews

- **fabriciogferreira** · `APPROVED` · 2026-12-14T19:55:08Z · review `6338445858`
- local: `aberto`

Colleague review Pass.

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
