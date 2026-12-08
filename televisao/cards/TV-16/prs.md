# PRs do card

_Dumped at 2026-12-08T19:43:38-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## TelevisaoHope/televisao-api#91

- title: feat: clinic support chat API (TV-16)
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `feature/tv-16-clinic-support-chat`
- url: https://github.com/TelevisaoHope/televisao-api/pull/91

### Reviews

- **HenriqueAngelo** · `COMMENTED` · 2026-11-12T13:47:37Z · review `5875512797`
- local: `resolvido`

Revisei os achados e deixei dois comentários nas linhas afetadas, com o cenário que produz o problema e sugestões de correção.

**Pendência de aceite — documentação da API:** o [card TV-16](https://esolie.olie.ai/projects/019d7372-8498-7206-8381-ad26ddbd621a/details/overview) pede explicitamente a atualização dos inputs, respostas e status HTTP de `support-chats` e `support-messages`. Os endpoints novos ainda não aparecem na documentação pública/Scribe versionada. Como esses artefatos já estavam desatualizados antes desta branch, este ponto fica como pendência de entrega do card. Para concluí-la, vale documentar os contratos e exemplos de resposta, incluindo os erros aplicáveis (403/404/409/422), e regenerar o Scribe; apenas inferir os parâmetros dos FormRequests pode deixar as respostas incompletas.

- **HenriqueAngelo** · `APPROVED` · 2026-12-03T16:52:56Z · review `6174355320`
- local: `resolvido`

OK

### Threads inline

#### thread `4551253181` · `app/Services/SupportChatService.php:530` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T13:47:38Z

**[P2] Preservar o cursor quando a mensagem lida foi excluída**

O `find()` aplica o escopo de soft delete. Se a mensagem do cursor foi excluída, `$current` fica `null` e a comparação abaixo é pulada, permitindo que uma marcação antiga faça o cursor retroceder.

Exemplo: o super envia A < B < C, a clínica lê até C e o super exclui C. Se uma requisição atrasada ou outro dispositivo marcar A como lida, B volta a contar como não lida. A contagem em `scopeUnreadFor()` já considera o cursor excluído no join; esta consulta precisa preservar a mesma referência para comparar a ordem das mensagens.

A alteração abaixo resolve esse cenário:

```suggestion
      $current = SupportMessage::withTrashed()->find($read->last_read_message_id);
```

Sugiro também um teste de regressão com horários distintos para A/B/C, verificando que o cursor continua em C e que B não volta ao contador após a marcação de A.

#### thread `4551253226` · `app/Http/Resources/SupportChat/SupportChatResource.php:22` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T13:47:38Z

**[P2] Carregar a última mensagem e o remetente em lote na listagem**

No `index`, `queryForUser()` carrega antecipadamente a clínica e a contagem de não lidas, mas não a última mensagem. Por isso, cada item executa uma consulta em `latestMessage()` e depois consultas para o remetente e a foto. Uma página com 15 conversas pode acrescentar até 45 consultas; o custo cresce com o número de conversas retornadas.

Sugiro preparar esses dados em lote na consulta do serviço e deixar o resource apenas serializar o resultado. Uma opção é uma relação dedicada à última mensagem, com eager loading limitado a uma mensagem por conversa, ordenada por `created_at DESC, id DESC`, incluindo `sender.profilePicture`. Assim preservamos o desempate atual e evitamos carregar o histórico inteiro.

Como o projeto usa UUID no PostgreSQL, convém evitar uma solução baseada em `MAX(id)`/`latestOfMany()` com UUID. Também é melhor usar uma relação dedicada do que carregar `messages` com uma coleção truncada, para não mudar silenciosamente a semântica dessa relação. Um teste comparando a quantidade de consultas com uma e várias conversas ajuda a prevenir a volta do N+1.

### Comentários gerais

_nenhum_

## TelevisaoHope/televisao-front#118

- title: feat: clinic support chat dashboard (TV-16)
- state: `OPEN`
- reviewDecision: `APPROVED`
- branch: `feature/tv-16-clinic-support-chat`
- url: https://github.com/TelevisaoHope/televisao-front/pull/118
- mergeable: `CONFLICTING`
- mergeStateStatus: `DIRTY`
- **merge conflict: yes** — OPEN PR cannot merge into base until conflicts are resolved (mandatory correction finding; correction.md §2).

### Reviews

- **HenriqueAngelo** · `COMMENTED` · 2026-11-12T14:09:11Z · review `5875836582`
- local: `resolvido`

## Code review: TV-16 (chat de suporte clínica × super)

Bom trabalho no geral. A separação entre thread da clínica e inbox compartilhada do super está clara, os hooks seguem a convenção `queries/` e `mutations/`, os schemas Zod batem com o payload, e o tratamento de tempo real com `shouldAdvanceSupportChatReadOnEvent` como função pura e testada ficou muito bom.

Revisei contra a `preview` em dois eixos: os padrões do repo (`AGENTS.md` e `.cursor/rules`) e o que o card pede, a partir dos áudios do Davi e das notas de QA. Os achados foram conferidos no código antes de virarem comentário. Cada comentário tem um prefixo:

- **[Bug] / [Risco]**: comportamento errado ou com chance real de regressão. São os que eu priorizaria:
  - mudança global no `ScrollArea`;
  - erro do `showSelected` não tratado;
  - não lidas ao voltar para a aba;
  - inbox limitada a 50 chamados.
- **[Padrão]**: quebra de regra documentada no `AGENTS.md` ou nas `.cursor/rules`. A maioria tem sugestão pronta para aplicar.
- **[Spec]**: diferença em relação ao que o card descreve.
- **[Sugestão] / [Nit]**: melhorias de design e legibilidade, sem bloqueio.

Ficaram de fora de propósito:
- props desestruturadas em `components/ui/*`, porque é o padrão shadcn seguido pelo resto da pasta;
- import nomeado do `Skeleton`, porque é a convenção usada na prática no repo;
- `showTopLoading` nas dependências do efeito, porque é um gatilho intencional.

Um ponto para alinhar com o PO, sem ação de código por enquanto: o card diz *"visualização de mensagem, quem que visualizou? Não acho necessário"*. A infraestrutura de leitura (cursor, contadores, badge) não é exatamente "quem visualizou", então acho que está ok, mas vale confirmar que o badge de não lidas é desejado. O mesmo vale para editar e excluir mensagens, que não foram pedidos explicitamente.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

- **HenriqueAngelo** · `APPROVED` · 2026-12-03T16:53:23Z · review `6174363140`
- local: `resolvido`

OK, só ver esse teste falhando do CI.

### Threads inline

#### thread `4551508547` · `app/(private)/dashboard/support-chat/_components/support-chat-message-item.tsx:153`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:11Z

**[Padrão] Botão sem `id`.** O AGENTS.md §4 e o `accessibility-buttons.mdc` pedem `id` e `type` em todo botão. O `id` estável ajuda nos testes E2E e no rastreio de eventos, e fica no mesmo padrão do botão de ações logo abaixo (`support-chat-message-actions-${id}`).

```suggestion
              id={`support-chat-message-save-${props.message.id}`}
              type="button"
```

#### thread `4551508601` · `app/(private)/dashboard/support-chat/_components/support-chat-message-item.tsx:164`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:11Z

**[Padrão] Botão sem `id`.** Mesmo caso do "Salvar edição" acima.

```suggestion
              id={`support-chat-message-cancel-${props.message.id}`}
              type="button"
```

#### thread `4551508617` · `app/(private)/dashboard/support-chat/_components/support-chat-message-item.tsx:116` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:11Z

**[Padrão] Margem negativa para ajustar espaçamento.** O `layout-style-conventions.mdc` pede para evitar `margin` quando a composição de layout resolve. Aqui o `mt-[-0.25rem]` só existe para desfazer parte do `gap-2` do `MessageGroup`. Como a margem vale para toda mensagem que não é a primeira do grupo, o resultado é igual a um `gap-1` no grupo. Assim quem controla o espaçamento é o container, e a mensagem não precisa saber onde está.

```suggestion
      className={cn(isDeleted && "opacity-50")}
```

Veja a sugestão complementar em `support-chat-message-list.tsx:401`.

#### thread `4551508631` · `app/(private)/dashboard/support-chat/_components/support-chat-message-list.tsx:401` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:11Z

Complemento do comentário sobre o `mt-[-0.25rem]` em `support-chat-message-item.tsx`: com o espaçamento definido aqui, o item não precisa mais compensar com margem negativa.

```suggestion
                  <MessageGroup key={group[0]?.id} className="gap-1">
```

#### thread `4551508639` · `app/(private)/dashboard/support-chat/_components/support-chat-message-item.tsx:195` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Padrão] `mb-1` para alinhar o horário com a base da bolha.** Mesma regra do `layout-style-conventions.mdc`. O mesmo acontece no `mb-0.5` do botão de ações (linha 215). Como o container já usa `items-end`, um `pb-1` aqui tem o mesmo efeito visual sem usar margem. No botão, dá para colocar o deslocamento no container (por exemplo `pb-0.5` num wrapper) ou aceitar o alinhamento do `items-end`.

```suggestion
            <span className="flex shrink-0 items-baseline gap-1 pb-1 text-xs text-muted-foreground">
```

#### thread `4551508650` · `app/(private)/dashboard/support-chat/_components/support-chat-composer.tsx:9` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Padrão] Import default do `Button`.** O `ui-imports-icons.mdc` pede import default quando existe. `components/ui/button.tsx` exporta `default Button`, e o resto do repo usa `import Button from` (57 ocorrências contra 12). O `Skeleton` pode ficar como está, porque o repo usa o import nomeado dele na prática.

```suggestion
import Button from "@/components/ui/button";
```

#### thread `4551508658` · `app/(private)/dashboard/support-chat/_components/support-chat-message-item.tsx:17` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

Mesmo ponto do `support-chat-composer.tsx:9` (import default do `Button`).

```suggestion
import Button from "@/components/ui/button";
```

#### thread `4551508674` · `app/(private)/dashboard/support-chat/_components/support-chat-inbox.tsx:9` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

Mesmo ponto do `support-chat-composer.tsx:9` (import default do `Button`).

```suggestion
import Button from "@/components/ui/button";
```

#### thread `4551508689` · `app/(private)/dashboard/support-chat/_components/support-chat-message-list.tsx:16` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

Mesmo ponto do `support-chat-composer.tsx:9` (import default do `Button`).

```suggestion
import Button from "@/components/ui/button";
```

#### thread `4551508700` · `app/(private)/dashboard/support-chat/_components/support-chat-thread.tsx:10` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

Mesmo ponto do `support-chat-composer.tsx:9` (import default do `Button`).

```suggestion
import Button from "@/components/ui/button";
```

#### thread `4551508705` · `app/(private)/dashboard/support-chat/_components/support-chat-page.tsx:62`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Padrão] Reaproveitar o `ErrorAlert`.** O `async-states-and-query-keys.mdc` pede para usar os componentes de loading/erro/vazio do projeto. O `ErrorAlert` (`@/components/alert`) já tem ícone, texto padrão e `onRetry`. Esse último é o que mais falta aqui: hoje, se a busca falha, o usuário precisa recarregar a página inteira.

```suggestion
  if (mine.isError) {
    return (
      <ErrorAlert
        entityName="chat de suporte"
        onRetry={() => void mine.refetch()}
      />
    );
  }
```

Ao aplicar, adicione `import { ErrorAlert } from "@/components/alert";` e remova o `AlertCircleIcon`, que fica sem uso.

#### thread `4551508714` · `app/(private)/dashboard/support-chat/_components/support-chat-inbox.tsx:169`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Padrão] Estados de erro e vazio montados à mão.** Mesma regra do `async-states-and-query-keys.mdc`. Neste caso há um atrito real: `ErrorAlert` e `EmptyAlert` foram feitos para áreas grandes (`py-12`, CTA) e a coluna do inbox é estreita. Vejo duas saídas, ambas melhores que duplicar o markup:
1. usar os componentes com `className` para compactar;
2. se não couber, criar uma variante `compact` neles, assim outras listas laterais também se beneficiam.

Também vale passar `onRetry={() => void index.refetch()}` no estado de erro.

#### thread `4551508726` · `app/(private)/dashboard/support-chat/_components/support-chat-inbox.tsx:234`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Bug] Erro do `showSelected` não é tratado.** Quando o chamado vem por URL (deep link) e a busca falha (404, 403, rede), a tela cai em "Selecione um chamado para responder.", e o usuário não fica sabendo que algo deu errado. Basta mais um ramo antes do `isPending`:

```suggestion
          ) : selectedId && showSelected.isError ? (
            <ErrorAlert
              entityName="chamado"
              onRetry={() => void showSelected.refetch()}
            />
          ) : selectedId && showSelected.isPending ? (
```

#### thread `4551508746` · `app/(private)/dashboard/support-chat/_components/support-chat-inbox.tsx:38` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Spec] Inbox limitada a 50 chamados, sem paginação.** O card diz que *qualquer super admin pode responder* qualquer chamado, mas a partir do 51º (ordenado por `updated_at`) os chamados mais antigos somem da lista sem nenhum aviso. Isso tende a acontecer cedo, porque chamados resolvidos também entram no filtro "Todos".

Sugestão: trocar para `useInfiniteQuery` com "carregar mais" ou scroll infinito, como já é feito na lista de mensagens (`useIndexSupportChatMessages`). Se ficar fora do escopo deste PR, vale pelo menos abrir um card de follow-up.

#### thread `4551508755` · `app/(private)/dashboard/support-chat/_components/support-chat-inbox.tsx:112` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Sugestão] Ternário aninhado para rótulo.** Um mapa deixa a leitura direta e falha na tipagem se alguém adicionar um status novo sem rótulo:

```ts
const STATUS_FILTER_LABEL: Record<(typeof STATUS_FILTERS)[number], string> = {
  OPEN: "Abertos",
  RESOLVED: "Resolvidos",
  ALL: "Todos",
};
```

```suggestion
                  {STATUS_FILTER_LABEL[status]}
```

#### thread `4551508767` · `schemas/support-chat.ts:14` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Padrão] Código morto.** `SupportChatStatus` (aqui), `SupportChatSender` (linha 22) e `SupportChatClinic` (linha 40) não são importados em nenhum lugar. O `imports-and-clean-code.mdc` pede remover o que não é usado. Quem precisar do tipo no futuro deriva com `z.infer` na hora, sem custo. Se a ideia é manter como contrato público do schema, use os tipos onde hoje aparece string solta, por exemplo `status === "RESOLVED"` em `support-chat-thread.tsx`.

#### thread `4551508769` · `app/(private)/dashboard/support-chat/_components/support-chat-empty-state.tsx:10` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Padrão] Prop sem uso.** Nenhum chamador passa `onSent` para o `SupportChatEmptyState` (o único uso, em `support-chat-page.tsx:82`, não passa nada). Hoje a prop só existe para repassar ao composer. Se não houver um caso planejado, remova as duas pontas. A invalidação da query `MINE` no `useStoreSupportChatMessage` já faz a tela trocar para a thread sozinha.

#### thread `4551508778` · `hooks/support-chats/queries/use-unread-support-chat-count.ts:25` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Sugestão] Parâmetro especulativo.** O único chamador (`support-chat-nav-badge.tsx`) não passa `enabled`. Até haver um caso real, a assinatura mais simples comunica melhor:

```suggestion
export function useUnreadSupportChatCount() {
```

#### thread `4551508791` · `components/dashboard/sidebar/config/get-sidebar-nav-for-role.ts:67` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Sugestão] Reusar o helper novo.** Este PR criou `isSuperAdminRole` em `utils/role-getter.ts` exatamente para essa regra. Usar o helper aqui deixa a regra "suporte é só SUPER_ADMIN" num único lugar: se o PO liberar o `SUPER_COLLABORATOR` depois, muda-se uma função só.

```suggestion
      isSuperAdminRole(role)
```

Ao aplicar, adicione `isSuperAdminRole` ao import de `@/utils/role-getter`. O import de `roleEnum` da linha 19 deixa de ser necessário (veja o comentário lá).

#### thread `4551508802` · `components/dashboard/sidebar/config/get-sidebar-nav-for-role.ts:19` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Padrão] Import de valor na seção de types.** O `roleEnum` é import de valor, mas ficou embaixo do `//* Types imports` (o `imports-and-clean-code.mdc` pede agrupar por seção). Se a sugestão da linha 67 for aceita, ele nem é mais necessário:

```suggestion

```

#### thread `4551508812` · `hooks/support-chats/mutations/use-reopen-support-chat.ts:8`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:12Z

**[Sugestão] Duplicação com `use-resolve-support-chat.ts`.** Os dois arquivos só mudam no nome e no sufixo da URL. Manter os dois hooks públicos segue a convenção `hooks/<entity>/mutations/use-<action>-<entity>.ts`, mas a parte de request e invalidação pode ser compartilhada, por exemplo com um `supportChatStatusMutationOptions(action: "resolve" | "reopen")` em `lib/support-chat`.

Aproveitando: nenhum dos dois invalida `UNREAD_COUNT`. O evento de WebSocket cobre isso logo depois, mas se o socket estiver desconectado o badge fica desatualizado. Centralizar a lista de keys (veja o comentário em `mark-read.ts`) resolveria as duas coisas.

#### thread `4551508823` · `lib/support-chat/mark-read.ts:45` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:13Z

**[Sugestão] Lista de query keys repetida em vários lugares.** Esse conjunto (ALL, MINE, UNREAD_COUNT, SINGLE e às vezes MESSAGES) aparece com pequenas variações no store, update, destroy, resolve e reopen, aqui e em `getSupportChatCacheKeys` (`lib/websocket/cache-invalidation.ts`). Quando surgir uma query nova, alguém vai esquecer um dos lugares; resolve e reopen já esqueceram `UNREAD_COUNT`.

Sugestão: um único `getSupportChatQueryKeys(supportChatId, { includeMessages })` usado por todos. O `async-states-and-query-keys.mdc` já aponta nessa direção de centralizar keys.

Um ponto relacionado: quando um evento `MESSAGE_CREATED` chega na thread aberta, o listener invalida tudo e em seguida o mark-read invalida ALL, MINE e SINGLE de novo. Isso gera buscas repetidas. Só o `UNREAD_COUNT` precisa ser refeito depois do mark-read.

#### thread `4551508831` · `app/(private)/dashboard/support-chat/_components/support-chat-inbox-item.tsx:55` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:13Z

**[Sugestão] Regra do "99+" duplicada.** A mesma regra está em `support-chat-nav-badge.tsx:23`. Um helper em `utils` (ex.: `formatBadgeCount(count: number): string`) garante que o badge da sidebar e o do inbox nunca divirjam.

#### thread `4551508838` · `app/(private)/dashboard/support-chat/_components/support-chat-message-list.tsx:110` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:13Z

**[Sugestão] Derivação de papel duplicada.** `roles[0]?.name` + `isSuperAdminRole` também aparece em `support-chat-page.tsx:21-23`. Um hook pequeno, como `useIsSuperAdmin()` ou `useCurrentRole()`, evita que as duas telas divirjam se a regra de papel mudar.

#### thread `4551508850` · `lib/support-chat/message-actions.ts:4` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:13Z

**[Sugestão] Função que só repassa.** `supportChatMessageActionsAllowed` hoje só retorna `!isResolved`, então o nome esconde mais do que mostra. Ela também é chamada dentro do `map` (`support-chat-message-list.tsx:404`), embora o valor não dependa da mensagem. Duas opções:
1. calcular `const actionsAllowed = !props.isResolved;` uma vez, fora do loop, e remover o arquivo junto com o teste;
2. manter, se houver plano de a regra crescer (ex.: janela de tempo para editar). Nesse caso, receber a mensagem como parâmetro para fazer sentido.

#### thread `4551508860` · `tests/support-chat/inbox-preview-classes.test.ts:13` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:13Z

**[Sugestão] Teste acoplado ao texto do código-fonte.** Ler o `.tsx` com `readFileSync` e checar `toContain("truncate break-all")` quebra com qualquer refactor equivalente (reordenar classes, usar `cn`, extrair um componente) e passa mesmo se a classe estiver no elemento errado. Duas opções melhores:
1. renderizar o componente (`@testing-library/react` + happy-dom) e verificar a classe no elemento do preview;
2. se o objetivo é só evitar regressão visual de overflow, deixar isso para um teste visual ou E2E e remover este.

#### thread `4551508871` · `components/ui/scroll-area.tsx:28` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:13Z

**[Risco] Mudança global no `ScrollArea`.** O Radix renderiza uma `div` interna com `display: table` no viewport, e esse comportamento é o que permite conteúdo mais largo que o container gerar scroll horizontal. O `[&>div]:!block [&>div]:min-w-0` muda isso para **todos** os usos do componente, não só o chat. Hoje são mais 3:
- `components/dashboard/navbar/scroll.tsx`, que envolve o dashboard inteiro;
- `complaints-list-table-row.tsx`, com scroll horizontal e `w-max`;
- `components/input/datetime-picker.tsx`.

Pela leitura do código o scroll deve continuar funcionando, mas filhos `w-full` passam a ficar limitados à largura do viewport, e isso pode mudar o layout. Para não depender de teste manual em todas essas telas, sugiro tornar o ajuste opt-in:

```suggestion
        className={cn(
          "focus-visible:ring-ring/50 size-full rounded-[inherit] transition-[color,box-shadow] outline-none focus-visible:ring-[3px] focus-visible:outline-1",
          viewportClassName,
        )}
```

Depois, adicione `viewportClassName?: string` ao tipo das props e, no chat, passe `viewportClassName="[&>div]:!block [&>div]:min-w-0"`.

#### thread `4551508890` · `app/(private)/dashboard/support-chat/_components/support-chat-thread.tsx:67`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:13Z

**[Bug] Não lidas não são marcadas ao voltar para a aba.** Este efeito marca como lido uma única vez por chat (guardado no `markedChatIdRef`). Já `shouldAdvanceSupportChatReadOnEvent` ignora eventos com a aba oculta (`open-thread.ts:31`). Cenário: o super deixa a thread aberta, troca de aba, chega uma mensagem da clínica, ele volta para a aba. A mensagem aparece na tela, mas o badge continua contando como não lida até ele sair e entrar de novo no chat.

Sugestão: ouvir `visibilitychange` e marcar como lido quando a aba voltar a ficar visível:

```tsx
useEffect(() => {
  function handleVisibility() {
    if (document.visibilityState === "visible") {
      markReadMutate({ supportChatId: props.supportChat.id });
    }
  }

  document.addEventListener("visibilitychange", handleVisibility);
  return () => document.removeEventListener("visibilitychange", handleVisibility);
}, [props.supportChat.id, markReadMutate]);
```

Para evitar POSTs à toa, dá para condicionar ao `unread_count > 0` do chat.

#### thread `4551508902` · `app/(private)/dashboard/support-chat/_components/support-chat-inbox-item.tsx:28`

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:13Z

**[Spec/UX] Só o horário, sem data.** Para um chamado cuja última mensagem é de outro dia, "14:32" não diz *quando* foi. O card pede para mostrar o horário de quem respondeu, e no inbox isso precisa servir para triagem. Este PR já criou o `formatDateToDayMonthYear`, então o ajuste é pequeno:

```suggestion
  const latestAt = props.chat.latest_message?.created_at;
  const time = latestAt
    ? isToday(new Date(latestAt))
      ? formatTimeToHourMinute(latestAt)
      : formatDateToDayMonthYear(latestAt)
    : null;
```

Ao aplicar, importe `isToday` de `date-fns` e `formatDateToDayMonthYear` de `@/utils/date`.

#### thread `4551508915` · `hooks/support-chats/queries/use-index-support-chat-messages.ts:39` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:13Z

**[Nit] `per_page` vs `limit`.** Funciona, porque o `SupportChatMessageIndexRequest` do back aceita os dois. Mas todos os outros hooks do front (inclusive `useIndexSupportChats`) usam `limit`, e o back só mantém `per_page` aqui por compatibilidade. Usar `limit` mantém um único padrão no projeto.

```suggestion
      limit: props.perPage,
```

#### thread `4551508926` · `app/(private)/dashboard/support-chat/_components/support-chat-message-list.tsx:128` · outdated

- local: `resolvido` — resolvido no GitHub

**HenriqueAngelo** · 2026-11-12T14:09:13Z

**[Nit]** `perPage: 30` é igual ao default do hook (`props.perPage ?? 30`). Pode remover, ou, se a intenção é deixar o valor explícito aqui, tirar o default do hook. Ter os dois cria duas fontes da mesma verdade.

### Comentários gerais

_nenhum_
