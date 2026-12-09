# PRs do card

_Dumped at 2026-12-09T13:37:48-03:00 · 1 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/api-main#779

- title: DOP-1306: api-main handoff
- state: `OPEN`
- reviewDecision: `CHANGES_REQUESTED`
- branch: `feature/DOP-1306-manage-step-assistants`
- url: https://github.com/olie-ai/api-main/pull/779
- mergeable: `CONFLICTING`
- mergeStateStatus: `DIRTY`
- **merge conflict: yes** — OPEN PR cannot merge into base until conflicts are resolved (mandatory correction finding; correction.md §2).

### Reviews

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-12-07T18:12:52Z · review `6227002196`
- local: `resolvido` — F1 UpdateStepAssistant merged destination 422; F2 MCP schema text; F3 DELETE 200 kept (epic); F4/F5 PR body+rebase at finalize

Revisão do DOP-1306. Há um bloqueante; o resto segue o contrato REST do épico (rotas aninhadas, Resource, Service por ação, tools MCP sobre os mesmos Services, cross-frame correto).

## Bloqueante: o PATCH deixa o assistente sem destino de resultado

No create, `result_as_media` ou `result_as_dynamic_form` é obrigatório (`required_without`). No PATCH as regras são `sometimes` e o `fill` aplica sem checar o estado final:
- `app/Services/ProjectFunnel/StepAssistant/UpdateStepAssistant.php:39-40` e `:77`
- `app/Http/Requests/ProjectFunnel/UpdateProjectFunnelStepAssistantRequest.php:40-41`

Exemplo: um assistente com só formulário recebe `{"result_as_dynamic_form": null}`, ou um com só mídia recebe `{"result_as_media": false}`. A API responde 200, e o assistente continua ativo. Ele roda o agente e gasta crédito de IA. Depois o `StepAssistantResultTreaterJob` não grava o resultado em lugar nenhum, e o log fica como sucesso. Pelo MCP, um agente chega a esse estado com facilidade.

O teste `tests/Feature/Mcp/Tools/StepAssistantToolsTest.php:701` cria exatamente esse estado (media=false + form=null) e o trata como esperado.

Correção sugerida: validar no Service a regra sobre o estado mesclado (atual + payload). Se os dois destinos ficarem vazios, responder 422. Ajustar o teste para cobrir o 422 no REST e no MCP.

## Não bloqueantes (não voltam sozinhos)
- A descrição da tool diz que `result_as_dynamic_form` é exclusivo com `result_as_media`, mas o código aceita os dois. Ajustar o texto.
- O DELETE responde 200 com o recurso; a rota antiga respondia 204. Vale alinhar com os PRs irmãos.
- Descrição do PR: hoje está só "handoff". Pelo CLAUDE.md, ela deve estar em pt-BR e explicar o que mudou e por quê.
- Ordem de merge: este PR deve entrar depois do #751 (DOP-1137), com rebase. Os conflitos com os irmãos são simples (listas de tools e rotas, `StepAssistantResource` idêntico).

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
