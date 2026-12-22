# PRs do card

_Dumped at 2026-12-22T14:12:28-03:00 · 1 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/olie-fronts#855

- title: OS-575 S: Campos de Texto em formulário sendo "limpos"
- state: `OPEN`
- reviewDecision: `CHANGES_REQUESTED`
- branch: `bugfix/OS-575-prevent-form-text-loss`
- url: https://github.com/olie-ai/olie-fronts/pull/855
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **Lint** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/51084641092/job/157738474931

- **Lint commit messages** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/51084641092/job/157738474387

### Reviews

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-12-22T00:01:48Z · review `6450700891`
- local: `aberto`

## Validação (head 54f8c038): precisa de correção

O ponto do QA anterior melhorou: ao digitar e trocar de aba do projeto, o aviso apareceu nas 91 tentativas em que o texto entrou no editor. Adicionar etiqueta e voltar de outra aba do navegador mantêm o texto, e não há aviso falso quando nada mudou.

Os dois pontos abaixo foram reproduzidos na tela, 2 de 2 vezes cada.

### Bloqueantes

**1. Marcar um item do checklist apaga o texto não salvo, sem aviso**
- Cenário: aba Formulários, em etapa com checklist. Editar o Markdown sem salvar e marcar um item. O formulário fecha e o texto se perde.
- Causa: `StepChecklists.vue:120` chama `updateProjectHandler(true)`, que zera o projeto em `ProjectDetails.vue` e desmonta o formulário. É o mesmo problema que foi corrigido na etiqueta.
- Pelo código, avançar ou voltar etapa (`ProjectFunnelDetailsSection.vue:78`) faz a mesma chamada. Esse caso não foi testado na tela.
- Correção: usar `false` no checklist. Ao mudar de etapa, confirmar as alterações pendentes antes de mover.

**2. Voltar à aba do navegador com erro na busca das respostas derruba o editor**
- Cenário: editar o Markdown sem salvar, ir para outra aba e voltar com a API respondendo erro. O editor vira alerta. Se a próxima busca der certo, o texto volta, mas trocar de aba do projeto não avisa mais e ele se perde.
- Causa: `v-if="isError"` em `PivotAnswersForm.vue` vale mesmo durante a edição.
- Correção: não trocar o formulário pelo alerta enquanto `isEditing`, e manter o rastreio das alterações.
- Pode ser a causa do relato original do cliente, mas isso não foi comprovado.

### Não bloqueante
- Ao digitar até uns 100 ms depois de abrir a edição, o foco pula para o botão Negrito e algumas teclas se perdem. Focar direto a área de texto resolve.

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
