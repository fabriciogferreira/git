# PRs do card

_Dumped at 2026-12-10T11:40:43-03:00 · 3 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## TelevisaoHope/televisao-api#111

- title: feat: morph support chat for clinic and doctor owners (TV-41)
- state: `CLOSED`
- reviewDecision: `—`
- branch: `feature/tv-41-support-chat-doctor-x-super`
- url: https://github.com/TelevisaoHope/televisao-api/pull/111
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

_nenhum check_

### Reviews

- **HenriqueAngelo** · `COMMENTED` · 2026-11-25T22:22:29Z · review `6065809483`
- local: `resolvido` — 1º Correção — achados P1–P3 tratados ou confirmados na base

Validação por leitura do diff, workflow, policies e testes existentes. A execução local do Pest continua indisponível porque este checkout não tem `vendor/autoload.php`; os comentários não pressupõem que a suíte tenha sido executada nesta revalidação.

### Threads inline

#### thread `4701568281` · `phpunit.xml:42` · outdated

- local: `resolvido` — P1: phpunit sem force; CI usa test_database; guard _test ausente na base

**HenriqueAngelo** · 2026-11-25T22:22:30Z

**[P1] Alinhar o banco forçado pelo PHPUnit com o banco criado pelo CI.**

`force="true"` faz o Pest usar `db_televisao_test`, mas `.github/workflows/tests.yml:20` provisiona `POSTGRES_DB: test_database` e a linha 52 configura `.env.testing` com esse mesmo nome. Não há etapa criando `db_televisao_test`; assim, ao acessar o banco, a suíte aponta para um banco inexistente, mesmo que o setup anterior tenha funcionado com `test_database`.

É necessário alinhar o nome no workflow e na configuração de testes. Remover somente o `force` também exige ajustar a solução: `tests/TestCase.php:41` rejeita `test_database` porque aceita apenas nomes terminados em `_test` ou `_test_<n>`. Preservar a proteção do banco local, mas usar um nome consistente nas três partes.

#### thread `4701568287` · `app/Services/SupportChatService.php:697`

- local: `resolvido` — P2: advanceReadCursor com transaction + lockForUpdate + firstOrCreate

**HenriqueAngelo** · 2026-11-25T22:22:30Z

**[P2] Tornar atômico o avanço do cursor de leitura.**

A comparação com o cursor atual e este `save()` usam o estado lido por `firstOrNew()` sem lock nem condição no UPDATE. Um interleaving possível para o mesmo chat/usuário: A e B leem M0; A pretende marcar M1, B pretende marcar M2 (M0 < M1 < M2); B grava M2 e confirma; A grava M1 com base na comparação antiga. O cursor retrocede e mensagens já lidas voltam a contar como não lidas. A transação de `Controller::try()` não impede isso, pois o SELECT não bloqueia a linha. Se ainda não existir cursor, duas chamadas também podem passar pelo `firstOrNew()` e uma falhar na restrição única `(support_chat_id, user_id)`.

Serializar a leitura/comparação/gravação para esse par, inclusive sua criação, ou usar uma operação atômica que só avance o cursor. Os testes atuais verificam a proteção contra mensagens antigas em sequência, mas não esse caso concorrente.

#### thread `4701568291` · `app/Http/Controllers/SupportChatController.php:288`

- local: `resolvido` — P3: docblocks resolve/reopen/delete alinhados às policies; Scribe regenerado

**HenriqueAngelo** · 2026-11-25T22:22:30Z

**[P3] Documentar no Scribe as permissões que a API realmente aplica.**

Aqui e na linha 315, `resolve/reopen` estão descritos como `SUPER_ADMIN only`, mas `SupportChatPolicy::resolve()` e `reopen()` delegam a `view()`, permitindo também o usuário da clínica/médico dono do chat. Isso é exercitado em `SupportChatResolveTest.php` pelos cenários com a clínica e o médico proprietários. Há a mesma divergência na exclusão: a linha 261 diz `Only the author can delete`, enquanto `SupportMessagePolicy::delete()` permite ao SUPER_ADMIN excluir mensagens de outro autor; `SupportChatMessagesTest.php` cobre explicitamente essa exclusão.

As restrições incorretas também aparecem em `.scribe/endpoints/01.yaml` e na página gerada. Ajustar as anotações para refletir as policies e regenerar o Scribe, para que consumidores não implementem restrições incompatíveis com a API. Este achado é sobre o contrato documentado; não pressupõe que as permissões implementadas estejam erradas.

### Comentários gerais

_nenhum_

## TelevisaoHope/televisao-api#124

- title: TV-41: televisao-api handoff
- state: `OPEN`
- reviewDecision: `APPROVED`
- branch: `feature/tv-41-support-chat-doctor-x-super`
- url: https://github.com/TelevisaoHope/televisao-api/pull/124
- mergeable: `MERGEABLE`
- mergeStateStatus: `UNSTABLE`

### Checks

- **Laravel Tests** · workflow `Tests` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/48362503753/job/149099892277
  - motivo:
    - step: Run tests
    - FAILED  Tests\Feature\Job\BroadcastImminentConsultationsTest > it routes…
    - 2 linhas FAILED no log
    - ##[error]Process completed with exit code 2.
    - 2026-12-10 11:06:06.982 UTC [770] ERROR:  duplicate key value violates unique constraint "consultation_completion_requests_pending_unique"
    - 2026-12-10 11:06:22.622 UTC [925] ERROR:  duplicate key value violates unique constraint "doctor_face_embeddings_current_unique"
    - 2026-12-10 11:07:19.215 UTC [1494] ERROR:  new row for relation "collaborators" violates check constraint "collaborators_exactly_one_organization"
    - 2026-12-10 11:07:19.315 UTC [1495] ERROR:  new row for relation "collaborators" violates check constraint "collaborators_exactly_one_organization"
    - 2026-12-10 11:07:59.319 UTC [1932] ERROR:  duplicate key value violates unique constraint "balances_owner_type_owner_id_unique"
    - 2026-12-10 11:07:59.641 UTC [1935] ERROR:  duplicate key value violates unique constraint "financial_transactions_consultation_balance_type_unique"
    - Tests:    2 failed, 1745 passed (8640 assertions)

- **lint-fix** · workflow `Lint (PHP CS Fixer) - auto fix` · status `COMPLETED` · conclusion `SKIPPED`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/48362503779/job/149099911893

### Reviews

- **HenriqueAngelo** · `APPROVED` · 2026-12-09T11:23:32Z · review `6259212545`
- local: `resolvido` — 2º Correção — aprovação LGTM; testes de broadcast iminente voltaram a esperar a conexão redis

LGTM

### Threads inline

_nenhuma_

### Comentários gerais

**fabriciogferreira** · 2026-12-09T00:45:31Z · comment `7536221561`

- local: `resolvido` — 2º Correção — auditoria da 1ª correção; falha atual era BROADCAST_QUEUE_CONNECTION=sync no phpunit

## Auditoria — 1º Correção

- ✅ P1 phpunit/CI alinhado à base (sem `force` indevido)
- ✅ P2 cursor de leitura atômico (`transaction` + `lockForUpdate` + `firstOrCreate`)
- ✅ P3 docblocks resolve/reopen/delete + Scribe regenerado
- ✅ Tipagem PHPStan / Pest paralelo (throttle) verdes no gate

SHA: `1da260be9c6f20bf1b8688064df96bd2c1afee70`

## TelevisaoHope/televisao-front#140

- title: feat: doctor support chat UI and nav access (TV-41)
- state: `OPEN`
- reviewDecision: `APPROVED`
- branch: `feature/tv-41-support-chat-doctor-x-super`
- url: https://github.com/TelevisaoHope/televisao-front/pull/140
- mergeable: `MERGEABLE`
- mergeStateStatus: `UNSTABLE`

### Checks

- **Bun Tests** · workflow `Tests` · status `COMPLETED` · conclusion `FAILURE`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/48363468484/job/149232514160
  - motivo:
    - step: Run tests
    - (pass) prescription signature realtime > accepts and dispatches the FAILED terminal event [0.07ms]
    - 8 linhas FAILED no log
    - error: expect(received).toContain(expected)
    - ##[error]Expected to contain: "pending-consultation-card-22222222-2222-4222-8222-222222222222"
    - ##[error]Expected to contain: "Acesso rápido"
    - ##[error]
    - ##[error]Process completed with exit code 1.

- **lint-fix** · workflow `Lint (Biome) - auto fix` · status `COMPLETED` · conclusion `SKIPPED`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/48363468405/job/149232518772

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/48363468496/job/149232513582

### Reviews

- **HenriqueAngelo** · `COMMENTED` · 2026-11-25T22:27:17Z · review `6065853107`
- local: `resolvido` — 1º Correção — standards + paginação + fixtures já ok na base TV-16

Validação: 154 testes Bun aprovados com variáveis locais de teste; Biome aprovado. A checagem TypeScript, repetida com configuração temporária excluindo `.next`, reproduziu somente os 3 erros nas fixtures apontadas nos comentários.

- **HenriqueAngelo** · `APPROVED` · 2026-12-09T11:24:48Z · review `6259229651`
- local: `resolvido` — 2º Correção — aprovação OK; suíte Bun passa independente da ordem dos arquivos

OK

### Threads inline

#### thread `4701607393` · `components/ui/bubble.tsx:6` · outdated

- local: `resolvido` — P3: bubble/marker/message recebem props na assinatura

**HenriqueAngelo** · 2026-11-25T22:27:17Z

**[P3][Standards] Receber `props` na assinatura dos componentes novos**

O `AGENTS.md`, seção 6, exige explicitamente não desestruturar props na assinatura. `BubbleGroup`, `Bubble` e `BubbleContent` usam esse padrão; ele também aparece nos componentes novos de `marker.tsx` e `message.tsx` (12 componentes ao todo). Receba `props` na assinatura e, se necessário, desestruture dentro do corpo. É um ajuste à convenção documentada, sem alegação de falha funcional.

#### thread `4701607403` · `hooks/support-chats/queries/use-mine-support-chat.ts:26` · outdated

- local: `resolvido` — P3: retornos tipados nos hooks/helpers de support-chat e useIsSuperAdmin

**HenriqueAngelo** · 2026-11-25T22:27:17Z

**[P3][Standards] Anotar os retornos públicos dos hooks e helpers novos**

O `AGENTS.md`, seção 2, exige tipagem explícita dos retornos públicos. Este hook retorna diretamente `useQuery` sem anotação; o mesmo acontece nos demais hooks novos de suporte, em `useIsSuperAdmin` e nos helpers públicos de `lib/support-chat/mark-read.ts` e `status-mutation.ts`. Declare os tipos de retorno dessas interfaces públicas. A inferência atual do TanStack é segura; o ponto aqui é cumprir a convenção explícita do projeto.

#### thread `4701607409` · `app/(private)/dashboard/support-chat/_components/support-chat-inbox.tsx:12` · outdated

- local: `resolvido` — P3: import default de Skeleton

**HenriqueAngelo** · 2026-11-25T22:27:17Z

**[P3][Standards] Usar o default export disponível de `Skeleton`**

`components/ui/skeleton.tsx` exporta `Skeleton` como default, e o `AGENTS.md`, seção 3, orienta preferir esse formato quando disponível. Troque por `import Skeleton from "@/components/ui/skeleton"`. Os imports novos de `support-chat-message-list.tsx` e `support-chat-page.tsx` precisam do mesmo ajuste. É uma observação de padronização.

#### thread `4701607415` · `components/ui/marker.tsx:13` · outdated

- local: `resolvido` — P3: separator usa gap-3 sem margins nas linhas

**HenriqueAngelo** · 2026-11-25T22:27:17Z

**[P3][Standards] Concentrar o espaçamento do separador em `gap`**

O container do marcador já é flex com `gap-2`, mas a variante `separator` adiciona `before:mr-1` e `after:ml-1` para afastar as linhas do conteúdo. A seção 5 do `AGENTS.md` pede evitar margins quando a composição resolve o espaçamento. Use, por exemplo, `gap-3` nessa variante e remova essas duas margins para manter o afastamento atual.

#### thread `4701607420` · `app/(private)/dashboard/support-chat/_components/support-chat-message-list.tsx:348` · outdated

- local: `resolvido` — P2: list-error helper; lista preservada + retry de página

**HenriqueAngelo** · 2026-11-25T22:27:17Z

**[P2][Spec] Preservar os dados carregados quando somente a próxima página falhar**

Depois de carregar mensagens, se a busca por mensagens antigas falhar após as tentativas automáticas, o TanStack mantém as páginas anteriores em `data`, mas define `isError=true` e `isFetchNextPageError=true`. Este retorno então substitui todo o histórico por `ErrorAlert`, impedindo consultar mensagens que já estavam disponíveis. Reproduzi esse estado com `InfiniteQueryObserver` na versão instalada. A inbox repete o problema ao renderizar chamados apenas quando `!index.isError`.

Restrinja o erro bloqueante à ausência de dados e trate a falha de paginação junto à lista preservada, com repetição de `fetchNextPage()`. Isso mantém utilizável o chat de suporte previsto na TV-41 mesmo quando uma página adicional falha.

#### thread `4701607427` · `tests/support-chat/advance-read-on-event.test.ts:38`

- local: `resolvido` — P2: fixture WS já completa na base TV-16

**HenriqueAngelo** · 2026-11-25T22:27:18Z

**[P2][Validação] Construir a fixture com o envelope WebSocket tipado completo**

Esta fixture usa `event` em vez de `eventType` e não fornece `eventId`, `supportable_type`, `supportable_id`, `clinic_id` e `doctor_id`. O cast no fim do objeto não é aceito pelo TypeScript: `tsc --noEmit` acusa TS2352 neste trecho. O problema continua ao excluir os artefatos gerados de `.next` da checagem.

Monte um objeto válido de `MessageForEvent<"SUPPORT_CHAT.CHANGED">` (ou use `satisfies` com esse tipo), incluindo os campos obrigatórios, em vez de forçar a asserção. O teste Bun passa porque não faz a checagem de tipos, mas a checagem TypeScript do projeto fica quebrada.

#### thread `4701607434` · `tests/support-chat/owner-label.test.ts:14` · outdated

- local: `resolvido` — P2: timestamps Date já na base TV-16

**HenriqueAngelo** · 2026-11-25T22:27:18Z

**[P2][Validação] Usar `Date` nos timestamps da fixture `SupportChat`**

`SupportChat` é inferido do schema Zod com `z.coerce.date()`, portanto seu tipo de saída exige `Date` em `created_at` e `updated_at`. As strings aqui geram dois erros TS2322 em `tsc --noEmit`, inclusive sem os artefatos gerados de `.next`.

Use `new Date("2026-11-17T12:00:00.000000Z")` nos dois campos ou obtenha a fixture por `supportChatSchema.parse(...)`. Assim os testes também respeitam o contrato de dados já validado que os helpers recebem.

### Comentários gerais

**fabriciogferreira** · 2026-12-09T00:45:32Z · comment `7536222024`

- local: `resolvido` — 2º Correção — auditoria da 1ª correção; mocks de módulo do Bun ficaram isolados entre arquivos

## Auditoria — 1º Correção

- ✅ P3 props bubble/marker/message; retornos tipados; Skeleton default; Marker gap
- ✅ P2 list-error (lista preservada quando só fetchNextPage falha)
- ✅ P2 fixtures WS/Date já ok na base
- ✅ InfiniteData nos hooks de index; Typecheck verde

SHA: `ba6bfaaa0f2d86e8ce599f6a619e85d4b75b27`

**fabriciogferreira** · 2026-12-09T00:45:43Z · comment `7536225648`

- local: `resolvido` — 2º Correção — nota de SHA da auditoria da 1ª correção

Correção do SHA na auditoria: `ba6bfaaa0f2d86e8e2ce599f6a619e85d4b75b27`.
