# Media — DOP-1141

_filter=default · 33 items_

## 01a26617-5e47-73cd-a47a-713082662177

- at: `2026-12-11T17:12:17.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a26617-5b3f-72ea-9289-d48631a23bfd

- at: `2026-12-11T17:12:16.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a26598-cfaf-701c-8318-f62ab0c17fd0

- at: `2026-12-11T14:54:03.000000Z`
- by: —
- type: `1`

⚠ <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>: o card saiu de **QA/CR** e voltou para **Corrigir** automaticamente, porque o PR [feat(automation): DOP-1141 catálogo de componentes de automação](https://github.com/olie-ai/api-main/pull/787) do **api-main** está com **conflito** com a `develop`. Resolva o conflito e devolva o card para QA/CR.

## 01a26598-ce93-73b2-8868-44528b1cb40d

- at: `2026-12-11T14:54:02.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: Aplicação n8n olietech

## 01a26530-87dd-7162-a338-a95f90776e2e

- at: `2026-12-11T13:00:09.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a261bf-9a40-7154-83a4-5b2a9c49abc4

- at: `2026-12-10T20:57:56.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a2615a-e2ec-7229-b08e-db6feced02ff

- at: `2026-12-10T19:07:56.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Corrigir</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a2615a-e073-72a9-8458-13ae4a30ec99

- at: `2026-12-10T19:07:55.000000Z`
- by: —
- type: `1`

Campo <b>Revisor</b> alterada de <s>vazio</s> para <b>Fabrício G. Ferreiraa</b>. Ação de: <u@5703274c-91df-4a99-b84a-218a94815380:Fabrício G. Ferreiraa>

## 01a2615a-de54-73b9-ad8c-4302d01b294f

- at: `2026-12-10T19:07:54.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

### Evidência — 1º QA/CR pelo Fabrício G. Ferreiraa

**Front**
| check | resultado |
| --- | --- |
| deploy | n/a |
| e2e | falhou (192 passed, 11 failed, 3 flaky, 13 skipped) |
| tsc | ok (vue-tsc no lint do management) |
| lint | ok (warnings pré-existentes; exit 0) |
| contraste | ok claro+escuro |
| feedback | n/a (só rótulos da tool) |
| comportamento | aceite+overlay+clicável ok |

**Back**
diff: 10bf0e93..7438f47e (sem Pint)

| check | resultado |
| --- | --- |
| pint | n/a (Format no Finalize) |
| phpstan | n/a (binário ausente; typecheck empty) |
| mutation | needs_work (3 passed, 7 failed, 1 skipped_sha); meta 1 pp: não |
| coverage | needs_work (4 passed, 6 failed, 51 sem teste relacionado); meta 1 pp: não |
| all test | 14900 passed / 10 skipped (suite completa api-main); e2e falhou |

## 01a2612f-2a3a-71ac-9f4b-9ab0d03bcf13

- at: `2026-12-10T18:20:10.000000Z`
- by: Fabrício G. Ferreiraa
- type: `1`

Revisão do catálogo de automações

O catálogo (`GET /automations/catalog` e a tool de consulta) precisa informar o que cada gatilho, condição e ação exige. Em alguns componentes a lista não descreve obrigatoriedades condicionais que o salvamento recusa, então quem monta a automação a partir do catálogo envia uma configuração incompleta.

1. Na ação de gerenciar canal do projeto, `audience`, `channel_name` e `new_name` aparecem como opcionais e sem `required_if`. Ao criar um canal sem `audience`, o salvamento responde que `audience` é obrigatório. Criar sem `channel_name` também falha. Renomear sem `channel_name` e `new_name` falha. `audience` e `counterpart_input` são enums na validação, mas o catálogo não lista os valores aceitos.

2. Na ação de atualizar campo de data, `offset` é obrigatório quando a operação relativa é `add_days` ou `sub_days`, e `trigger_date_fallback` é obrigatório quando o tipo relativo é `funnel_forecast`. O catálogo não informa esses `required_if`. Sem `offset`, o salvamento falha.

3. Na ação de controlar execução do projeto, `advanced_syntax_message` é obrigatório quando `target_user_source` é `advanced_syntax`. O catálogo marca o campo como opcional, sem `required_if`. Sem a mensagem, o salvamento falha.

4. Na ação de criar projeto, o catálogo marca `name` como sempre obrigatório. O salvamento aceita `project` com nome, impacto e descrição quando `name` não vem preenchido.

5. No gatilho de projeto parado na etapa e na ação de desvincular o projeto da etapa, as relações dizem que a etapa é obrigatória a menos que `config.any_step` seja verdadeiro. Essa chave não entra na configuração publicada. Enviar `any_step` no gatilho de projeto parado é recusado como opção indisponível. Sem etapas e sem essa chave, o salvamento exige as relações.

6. Nas ações de criar cliente e criar contato, o catálogo descreve `customer` e `contact` só como array. O salvamento exige campos internos, como `customer.name`, `customer.customer_type` e `customer.document_type`. O exemplo do cliente ajuda, mas a obrigatoriedade desses campos não aparece na lista.

O restante conferido segue o pedido: o catálogo cobre as variantes, exige a permissão de listar automações, publica variáveis por contexto, e a tool de agente aparece traduzida em português e em inglês no formulário.

## 01a26009-068a-7054-bca8-e2af082123bc

- at: `2026-12-10T12:58:53.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a25bf7-7502-7262-89ca-3b341ba202d9

- at: `2026-12-09T18:01:13.000000Z`
- by: —
- type: `1`

Campo <b>Precisa atualizar a documentação do api-main no Postman?</b> alterada de <s>vazio</s> para <b>Sim</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a25bf7-4975-70c4-aca3-01473fcde40d

- at: `2026-12-09T18:01:02.000000Z`
- by: —
- type: `1`

Marcado o checklist <b>Pull Request criado</b> da etapa <b>QA/CR</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a25b8a-d039-722c-b7c9-bcf7372320fb

- at: `2026-12-09T16:02:33.000000Z`
- by: —
- type: `1`

[develop ⬅ feature/DOP-1141-automation-catalog] [feat(ai-agents): DOP-1141 tradução da tool de catálogo de automações](https://github.com/olie-ai/olie-fronts/pull/846) foi aberto no GitHub pelo usuário [@viniciusrvcruz](https://github.com/viniciusrvcruz) no repositório [olie-fronts](https://github.com/olie-ai/olie-fronts)


Conteúdo: ## Summary
Adiciona as chaves de i18n (`pt-BR` e `en`) para `get-automation-catalog-tool` no seletor de ferramentas dos agentes de IA, alinhado ao registro da tool no `ToolProvider` / MCP do api-main.

Sem isso, a tool aparece com o nome cru no formulário do agente.

## Test plan
- [ ] Abrir formulário de agente IA e localizar a tool “Ver catálogo de automações” / “View automation catalog”
- [ ] Conferir tooltip/descrição da tool em pt-BR e en
- [ ] PR irmão: https://github.com/olie-ai/api-main/pull/787

## 01a25b8a-cf83-723d-9f9e-562c0168996d

- at: `2026-12-09T16:02:33.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/787 |</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/787 |
| olie-fronts | https://github.com/olie-ai/olie-fronts/pull/846 |</b>. Ação de: Aplicação n8n olietech

## 01a25b87-ea71-71a5-8a74-894e2376705b

- at: `2026-12-09T15:59:23.000000Z`
- by: —
- type: `1`

[develop ⬅ feature/DOP-1141-automation-catalog] [feat(automation): DOP-1141 catálogo de componentes de automação](https://github.com/olie-ai/api-main/pull/787) foi aberto no GitHub pelo usuário [@viniciusrvcruz](https://github.com/viniciusrvcruz) no repositório [api-main](https://github.com/olie-ai/api-main)


Conteúdo: ## Summary
Cada variante de automação passa a ter a própria definition (config, relations e payload do catálogo). O `ComponentValidator`, o `GET /automations/catalog` e a tool MCP `get-automation-catalog` leem a mesma fonte — não há mais regras espelhadas em classes “god” separadas.

Isso libera o front e o MCP a descobrir triggers, conditions e actions com campos, slots, variáveis e metadados do grafo sem hardcode. Também reforça a suíte de validação (config obrigatória, cross-frame e triggers) para travar regressão quando alguém mexer numa definition.

## Test plan
- [ ] `GET /automations/catalog` autentica com `automations.index` e devolve as variantes esperadas
- [ ] Tool MCP `get-automation-catalog` responde o mesmo catálogo (read-only)
- [ ] Criar/salvar automação ainda valida config e relations via as definitions (casos felizes e inválidos)
- [ ] Rodar a suíte Automation/Catalog + Validations + GetAutomationCatalogTool

## 01a25b87-e9c0-7286-b0cb-79ad17482799

- at: `2026-12-09T15:59:23.000000Z`
- by: —
- type: `1`

Campo <b>Pull Requests por repositório</b> alterada de <s>vazio</s> para <b>|  | prs |
| --- | --- |
| api-main | https://github.com/olie-ai/api-main/pull/787 |</b>. Ação de: Aplicação n8n olietech

## 01a25b13-17a8-702f-82d0-63b44b6175a9

- at: `2026-12-09T13:51:47.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Em progresso</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@848bd6a4-9813-4e2f-a3bb-feea54117284:Vinicius Cruz>

## 01a2505b-d90e-7073-ba3b-832be959e39c

- at: `2026-12-07T11:55:26.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 78</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20846-b4a1-7235-8ca8-80f3f14cf4af

- at: `2026-11-23T11:59:41.000000Z`
- by: —
- type: `1`

Campo <b>Branch</b> alterada de <s>vazio</s> para <b>feature/DOP-1141-automation-catalog</b>. Ação de: Sistema

## 01a20846-b3ed-72ec-8dde-e0abd40d6499

- at: `2026-11-23T11:59:41.000000Z`
- by: —
- type: `1`

[Gerador de branch] feature/DOP-1141-automation-catalog

## 01a20846-6c1f-70a6-b434-0d4379a3f4e7

- at: `2026-11-23T11:59:22.000000Z`
- by: —
- type: `1`

Vinculada ao grupo <b>[OLIE] Sprint 77</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-6bf2-70f9-8299-a197f3eb9dc8

- at: `2026-11-23T11:59:22.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>. Automação: #453 - [OLIE DEV] entrada em não iniciado

## 01a20846-6bc9-723e-9341-fae3ce37db53

- at: `2026-11-23T11:59:22.000000Z`
- by: —
- type: `1`

Movido para a etapa <b>Não iniciado</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a20846-4c89-7176-b287-630c6d300b14

- at: `2026-11-23T11:59:14.000000Z`
- by: —
- type: `1`

Campo <b>Story Point</b> alterada de <s>vazio</s> para <b>3</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a18cba-c43a-720e-9e5e-a8e1edcc02af

- at: `2026-10-30T12:13:32.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6ad-0cb5-70ed-b276-533aee4c6039

- at: `2026-09-15T20:05:53.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a7-878d-73e6-9f6d-36c8a10e8a83

- at: `2026-09-15T19:59:52.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-dea4-7140-a5b9-d219c41bb67c

- at: `2026-09-15T19:59:08.000000Z`
- by: Guilherme Henrique da Silva
- type: `1`

# DOP-1141 — Catálogo de automações: gatilhos, condições, ações e variáveis

> Conteúdo consolidado do card (negócio + técnico). Substitui o anexo técnico anterior deste card.

Primeira entrega da fase 2 do épico DOP-1134 (Agentes de IA configurando a Olie via MCP).

**O que é:** uma lista consultável de tudo o que uma automação pode ter (os gatilhos que a disparam, as condições que avalia e as ações que executa) e do que cada opção precisa para funcionar. Inclui as variáveis que podem ser usadas nos textos, como o nome do projeto.

**Por que importa:** hoje essa informação só existe dentro do código e da tela. Um agente de IA não tem como saber quais opções existem nem como preenchê-las, e acabaria montando automações por tentativa e erro. Algumas opções ainda aceitam configurações incompletas que só falham quando a automação dispara de verdade.

**O que entrega:**
- O catálogo de gatilhos, condições e ações, com o que cada um exige, disponível para o usuário e para o agente.
- O catálogo das variáveis de texto disponíveis.
- Validação completa ao salvar: nenhuma opção aceita configuração inválida, e referências a integrações de outro ambiente são recusadas já no momento de salvar.

**Depende de:** DOP-1135 (padrão definido na fundação).

## Detalhes técnicos

Levantamento de 15/09/2026 sobre o `develop` do api-main.

### Estado atual
- **Modelo:** `Automation` (`app/Models/Automate/Automation.php`) só guarda `title`/`active`/`frame_id`. A lógica é um grafo de `AutomationComponent` (`app/Models/Automate/AutomationComponent.php:34-49`), com:
  - `type` e `variant`;
  - `parent_id` e `conditional_case`;
  - `order` e `project_scope`.

  Os parâmetros ficam em `AutomationComponentConfig` (key/value) e os vínculos em `AutomationComponentRelation` (polimórfica).
- **Tipos e variantes:** `app/Enums/Automation/ComponentTypeEnum.php:11-13` e `ComponentVariantEnum.php:12-50` (~34 variantes).
- **Schema preso na validação:**
  - config: `match` em `ComponentValidator::getConfigRules()` (`app/Services/Automation/Validator/ComponentValidator.php:770-981`);
  - relations: `switch` (`:56-621`);
  - estrutura: `validateComponentsStructure` (`:734-755`).
- **Brecha 1:** `default => []` (`:977`), então variante sem regra aceita qualquer config.
- **Brecha 2:** `integration_id` de `project_content_add_action` só é validado como `uuid` (`:850`); o frame só é checado na execução (`ProjectContentAddAction.php:91-92`).
- **Classe resolvida por convenção** (`AutomationComponentFactory::resolveComponentClass`, `app/Services/Automation/Factories/AutomationComponentFactory.php:33-39`).
- **Variáveis de template:** vêm dos `DataProviders` (`app/Services/TemplateEngine/DataProviders/**`), sem catálogo.
- **Rotas:** só `apiResource('automations')` + `logs` (`routes/applications/management.php:467-468`). O front tem o catálogo hardcoded.
- **Insumo:** `docs/concepts/automation-project-scope.md`.

### Escopo
1. **Catálogo** em REST e tool MCP `#[IsReadOnly]`, por variante:
   - tipo e descrição de negócio;
   - config (chaves, tipos, obrigatoriedade, `required_if`, enums);
   - relations;
   - suporte a `project_scope` e `block_flow`;
   - posição no grafo.
2. **Uma única fonte:** o catálogo é gerado da MESMA definição que valida (o `ComponentValidator` passa a ler dela). Sem lista paralela.
3. **Catálogo de variáveis** por contexto, gerado dos `DataProviders`.
4. **Fechar o `default => []`**, com teste que falha se surgir variante sem regra.
5. **`integration_id` validado contra o frame no save** (`existsRule`).
6. **Testes:**
   - catálogo cobre 100% do enum;
   - catálogo e validador concordam (payload mínimo gerado do catálogo passa; faltando obrigatório falha);
   - integração de outro frame é recusada;
   - sem permissão.

### Fora
CRUD de automação via MCP (DOP-1142).

## 01a0a6a6-192b-708b-bb2f-a98d5dd4bca6

- at: `2026-09-15T19:58:18.000000Z`
- by: —
- type: `1`

Projeto atualizado, disponível em registro de alterações. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a6-1901-70d0-8af8-386d59e00d37

- at: `2026-09-15T19:58:18.000000Z`
- by: —
- type: `1`

Projeto pai <b>Agentes de IA configurando a Olie via MCP: funis e automações</b> vinculado. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a3-1edb-7284-8cf7-ff7e6634f894

- at: `2026-09-15T19:55:03.000000Z`
- by: —
- type: `1`

Adicionada a etiqueta <b>História</b> do funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>

## 01a0a6a3-0ed8-723b-ae15-090742b7b103

- at: `2026-09-15T19:54:59.000000Z`
- by: —
- type: `1`

Vinculado ao funil <b>Dev - Olie Principal</b>. Ação de: <u@78be4cc7-8b9b-4351-b280-4669c7f3901f:Guilherme Henrique da Silva>
