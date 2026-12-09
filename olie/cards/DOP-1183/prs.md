# PRs do card

_Dumped at 2026-12-09T10:19:56-03:00 · 3 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/api-main#765

- title: DOP-1183: api-main handoff
- state: `MERGED`
- reviewDecision: `—`
- branch: `bugfix/DOP-1183-interrupted-automation-state`
- url: https://github.com/olie-ai/api-main/pull/765
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Reviews

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-12-04T11:42:19Z · review `6188310834`
- local: `resolvido` — Causer da cascata: StepMovedListener ignora Auth de conta de sistema (sem id) e cai no causer da automação pai. Testes de regressão em FireProjectStepMovedAutomationTest (causer sob conta de sistema, sem automação, cascata real de 2 saltos).

Peço correção de **um único ponto**. O resto da revisão não bloqueia e não volta numa nova rodada.

**Em cascata, o card perde quem o moveu**

- `StepMovedListener::resolveAutomationCauser` verifica primeiro `Auth::user() instanceof User`.
- Dentro do `FireProjectStepMovedAutomation`, `activateSystemAccount()` põe em `Auth` um `new User` sem id. No worker, essa verificação é sempre verdadeira e devolve `['user', '']`. O ramo que lê o causer da automação pai (`getCurrent()`) nunca roda.
- Cenário: o usuário move o card para a etapa A. A automação de A move o card para "Em progresso". A automação de "Em progresso" atribui `{{user.id}}` vazio, e ninguém é atribuído. `TRIGGER_CAUSER` também termina em `user_not_found`. Antes do #726, isso funcionava.
- O teste "propagates the parent automation causer when Auth is not a User" usa `actAsApplication()`. Esse cenário não acontece no worker.

**Sugestão:** ler `getCurrent()` antes do `Auth`, ou ignorar o `Auth` quando ele for a conta de sistema ou não tiver id. Para testar, rode uma cascata real de 2 saltos com o job ativo (conta de sistema ligada) e confira que a 2ª automação atribui quem moveu.

- **GuiHSilva** · `APPROVED` · 2026-12-07T18:11:02Z · review `6226974429`
- local: `aberto`

Aprovado. A cascata de 2 saltos agora atribui quem moveu o card: o listener deixou de parar na conta de sistema do worker. O teste com usuário real cobre o caso.

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## olie-ai/api-main#726

- title: DOP-1183 Fix interrupted automation leaving inconsistent project state
- state: `MERGED`
- reviewDecision: `—`
- branch: `bugfix/DOP-1183-interrupted-automation-state`
- url: https://github.com/olie-ai/api-main/pull/726
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Reviews

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-11-19T13:33:36Z · review `5975979983`
- local: `resolvido` — Bloqueantes 1-3 corrigidos em fd13eb59/a16072dd (cache por evento, cycle guard entre jobs, sem reexecução de ações). Não bloqueantes: dry-run padrão, --frame, supervisor-bulk resolvidos; o resto fora de escopo, proposto como card.

Validação do DOP-1183: voltando para correção. A atomicidade do move, o log RUNNING/INTERRUPTED, o lease nas schedules e o comando de reparo estão bons. A cascata enfileirada tem três problemas que impedem o merge.

## Bloqueantes

**1. O cache de conclusão pula automações legítimas por 1h** (`app/Jobs/FireProjectStepMovedAutomation.php:73`, `:117`, `:209`)
A chave `automation:step-moved-cascade:{project}:{step}` identifica o card e a etapa, não o evento. Ela fica 1h no cache e nunca é removida. Por isso, se o card entra de novo na mesma etapa em menos de 1h, as automações de "movido para a etapa" não rodam. Só sai um `Log::info`, sem erro e sem AutomationLog.
Exemplo: o card vai para X e dispara o WhatsApp. Ele volta e vai de novo para X 10 min depois, e o WhatsApp não sai. Isso explica o vídeo de 17/11 ("a ação de mover de etapa não está funcionando"): o card se move, mas a automação seguinte não roda.
Sugestão: chave por evento, com um UUID gerado no `StepMovedListener` e passado ao job.

**2. O cycle guard se perde entre jobs** (`StepMovedListener.php:65` → `AutomationExecutionManager::runningAutomationIds()`)
Os ids bloqueados que o job recebe (`blockAutomationIds`) não entram em `runningAutomationIds()`, então o job seguinte não os recebe.
Exemplo de ping-pong: a automação A move S1→S2 e a B move S2→S1. O J1 roda A. O J2 roda B com skip=[A]. O J3 recebe só skip=[B] e roda A de novo. O limite de profundidade (`count() > 5`) também deixa de valer, porque cada salto começa num processo novo.
Hoje o laço só para por causa do cache do item 1. Se só o item 1 for corrigido, o laço fica infinito. É preciso propagar os ids bloqueados e testar a cadeia A→B→A entre jobs.

**3. Retry sem idempotência duplica ações externas** (`FireProjectStepMovedAutomation.php:44`, `:143-151`)
O `tries = 3` mais o replay no `failed()` dão até 4 execuções. Cada uma roda `dispatchEvent()` para todas as automações da etapa, inclusive as que já terminaram. O cache só é gravado no fim, então não protege uma execução parcial.
Exemplo: a automação X envia o webhook e o job estoura o tempo na Y. Na nova tentativa, X envia o webhook de novo. O card pede retry "sem duplicar ações", e antes do PR cada automação rodava uma vez só.
O `repairMissedCascades` tem o mesmo efeito: reexecuta a etapa inteira, com `previousSteps = []`, o que também quebra as condições de "veio da etapa X".

## Não bloqueantes (vale tratar junto)
- O comando de reparo sem `--dry-run`/`--only` roda tudo em todos os frames e dispara eventos e automações em massa. O `missed-cascades` não tem limite de idade. Sugiro dry-run como padrão.
- O `--frame` não limita os grupos `incomplete-logs` e `stale-leases` (`RepairInterruptedAutomationState.php:64-67`).
- A cascata roda como system account, então o usuário que moveu o card some do contexto (`{{user.*}}`, causer).
- A fila `automation` está no `supervisor-bulk`, então a automação seguinte pode atrasar minutos. Os comentários citam "supervisor-critical", que não existe mais depois do DOP-1285.
- O `convergeAlreadyLinkedStep` não chama `CheckForRequirements` nem `CheckStepBlockings`.
- No `TriggerAutomationDateJob`, uma exceção que não seja timeout libera o lease com `triggered=false`, e o scanner tenta de novo para sempre.
- Nenhum comando novo foi agendado no Kernel. Os logs RUNNING órfãos só são limpos à mão.
- Muita formatação do Pint em arquivos sem relação com o card dificulta a revisão.

Testes que faltam: dois moves seguidos para a mesma etapa, a cadeia A→B→A entre jobs, e um retry após execução parcial que não duplique a ação já feita.

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-11-24T18:56:57Z · review `6045438040`
- local: `resolvido` — Bloqueantes 1-3 cobertos por testes (6+ irmãs, FAILED sem retry, missed-cascades pula COMPLETED). Não bloqueantes: causer da cascata corrigido nesta rodada; o resto fora de escopo, proposto como card.

Dois bloqueantes da rodada de 19/11 foram corrigidos: o cache agora é por evento e o bloqueio de ciclo passa de um job para o outro. Mas a correção trouxe problemas novos.

**Bloqueantes**

1. **Etapa com 6 ou mais automações falha sempre.** Em `FireProjectStepMovedAutomation`, cada automação concluída entra em `$blockIds` e vai para `blockAutomationIds()`. Em `AutomationExecutionManager::count()`, o contador soma `runningInstances` e `blockedAutomationIds`. O limite em `AutomationRunInstance.php:160` (`count() > 5`) então é atingido na 6ª automação da mesma etapa. As novas tentativas falham igual. Uma cadeia legítima com várias automações irmãs também passa do limite. As automações bloqueadas não devem contar como profundidade.
2. **Automação FAILED roda de novo inteira.** Qualquer automação que não termina COMPLETED vai para `$incompleteAutomationIds`, e o job lança `RuntimeException`. Com `tries=3`, a automação roda de novo desde a primeira ação. Webhook e WhatsApp que já tinham saído são enviados de novo. Antes ela rodava uma vez só. Sugestão: só tentar de novo quando a execução foi interrompida (não iniciou ou ficou RUNNING), não quando terminou FAILED.
3. **Resto do bloqueante 3 de 19/11.** O `missed-cascades` do comando de reparo reexecuta as automações irmãs que tinham terminado antes da que foi interrompida. Ele deve pular as automações que já têm log COMPLETED para o mesmo evento.

**Faltam testes para**
- etapa com 6 ou mais automações;
- automação FAILED depois de uma ação externa já executada (não pode repetir a ação);
- reparo em que a automação irmã terminou antes da interrompida.

**Não bloqueantes**
- A cascata roda com a conta do sistema. O histórico perde quem moveu o card, e `{{user.*}}` sai vazio.
- O job não confere se o card ainda está na etapa antes de rodar. Se o usuário mover o card de novo logo depois, uma automação pode tirá-lo da etapa nova.
- O TTL de 1h pode expirar com a fila congestionada antes do retry.
- `dual-steps` dispara o evento sem `FrameContext::withFrame`.
- `missed-cascades` não tem limite de idade e filtra o frame em PHP.
- O retry infinito de `TriggerAutomationDateJob` continua.
- O comando de reparo não está agendado.

- **GuiHSilva** · `APPROVED` · 2026-11-26T16:13:55Z · review `6077358476`
- local: `resolvido` — Ressalva de profundidade: StepMovedListener propaga count() e os testes de 5 saltos (passa) e 6 (falha) existem em FireProjectStepMovedAutomationTest.

Aprovado. N1, N2 e B3 foram corrigidos e têm testes.

Ressalva para corrigir em seguida (correção de uma linha):
- O `StepMovedListener` despacha com `nextCascadeDepth()`, que dá 1 mesmo quando o movimento vem de HTTP, sem nenhuma automação rodando.
- Com isso, uma cadeia de 5 movimentos (A→B→C→D→E), que hoje roda na develop, falha no 5º.
- Sugestão: propagar `count()` em vez de `cascadeDepth + 1`, e testar uma cadeia de 5 saltos que passa e uma de 6 que falha.

### Threads inline

_nenhuma_

### Comentários gerais

**fabriciogferreira** · 2026-11-20T12:58:00Z · comment `7040124058`

- local: `resolvido` — Auditoria de 19/11 conferida no código: itens 1-3 cobertos por testes (A→B→A, cache por evento, retry idempotente). Itens fora de escopo listados como candidatos a card.

## Auditoria — review de @GuiHSilva (2026-11-19)

Tip auditado: `a16072dd` (`bugfix/DOP-1183-interrupted-automation-state`).

### Bloqueantes

1. **Cache de conclusão por etapa (1h) pulava reentrada** — ✅
   - Chave agora escopada por `cascadeEventId` (UUID gerado no `StepMovedListener` e passado ao job). Reentrada na mesma etapa em &lt;1h dispara de novo.
   - Evidência: `fd13eb59` (`FireProjectStepMovedAutomation` / `StepMovedListener`); testes em `a16072dd`.

2. **Cycle guard se perdia entre jobs** — ✅
   - `AutomationExecutionManager::runningAutomationIds()` / `blockAutomationIds()` propagam a cadeia; profundidade e skip A→B→A entre jobs cobertos.
   - Evidência: `fd13eb59`; teste A→B→A em `a16072dd`.

3. **Retry sem idempotência duplicava ações externas** — ✅
   - Cache por automação concluída no evento; retries/falhas parciais pulam ids já feitos; soft-fail deixa de engolir erro sem marcar conclusão.
   - `repairMissedCascades` não reexecuta chaves já cobertas por dual-step no mesmo run (`excludeCascadeKeys`) e preserva `previousSteps` quando aplicável.
   - Evidência: `fd13eb59` + `a16072dd`.

### Não bloqueantes (tratados no mesmo tip)

- Dry-run padrão no repair (`--force` para persistir) — ✅ `fd13eb59`
- `--frame` limitado a todos os grupos — ✅ `fd13eb59`
- Comentários Horizon: `supervisor-critical` → `supervisor-bulk` — ✅ `fd13eb59`
- Cascata como system account / fila bulk / Kernel schedule / lease em exceção não-timeout — ⬜ fora do escopo deste retorno (sem mudança de produto pedida no card)
- `convergeAlreadyLinkedStep` sem CheckForRequirements/CheckStepBlockings — ⬜ fora do escopo deste retorno
- Ruído de Pint em arquivos não relacionados — ✅ tip atual só toca paths do card

Sem threads inline abertas neste review (só body). Não houve dismiss da review.

## olie-ai/api-main#758

- title: Deploy
- state: `MERGED`
- reviewDecision: `—`
- branch: `develop`
- url: https://github.com/olie-ai/api-main/pull/758
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
