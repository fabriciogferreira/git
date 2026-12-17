# PRs do card

_Dumped at 2026-12-17T20:24:28-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## TelevisaoHope/televisao-api#135

- title: feat(TV-285): alerta em tempo real de discrepância facial para o SUPER
- state: `OPEN`
- reviewDecision: `APPROVED`
- branch: `feature/TV-285-face-discrepancy-realtime-alert`
- url: https://github.com/TelevisaoHope/televisao-api/pull/135
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **lint-fix** · workflow `Lint (PHP CS Fixer) - auto fix` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/50068623144/job/154357899293

- **Laravel Tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/50068623087/job/154357898011

### Reviews

- **KaykyTwo** · `APPROVED` · 2026-12-17T12:29:24Z · review `6391234197`
- local: `aberto`

LGTM. Só uma sugestão pro ambiente local. Clonei o microsserviço facial na mesma pasta pai e subi o Compose da API. Como o serviço facial precisa ser iniciado à parte, só percebi que ele estava parado quando o upload retornou “Não foi possível validar a foto de perfil”. Seria legal documentar esse passo no README da API e registrar no log quando o serviço estiver indisponível. Se for simples encaixar, um perfil opcional do Compose pra subir os dois juntos também ajudaria.

### Threads inline

_nenhuma_

### Comentários gerais

**felipeSoaresEnterScience** · 2026-12-16T17:47:27Z · comment `7780243287`

- local: `aberto`

**SUPER_COLLABORATOR na lógica**

Incluí o SUPER_COLLABORATOR em tudo de discrepância facial: alerta em tempo real, e-mail do TV-286 (`User::scopeSuper()`) e `ConsultationFaceDiscrepancyPolicy` (`isAnySuper`). Por isso dois casos de `ConsultationFaceDiscrepancyPolicyTest` passaram para `true`.

**Problema do JPEG**

O microsserviço de face só aceita JPEG e respondia 415 para PNG, que virava 500 com a mensagem crua no toast. Criei `ImageJpegEncoder` (GD, sem dependência nova) para converter antes de enviar, e 4xx do serviço agora vira mensagem amigável de validação.

**felipeSoaresEnterScience** · 2026-12-17T13:57:06Z · comment `7808252038`

- local: `aberto`

@KaykyTwo Conversei com Henrique para confimar  e ele falou isso não funciona muito bem, entao vou deixar padrao somente a network, senao ira da problema no coolfiy

## TelevisaoHope/televisao-front#157

- title: feat(TV-285): alerta em tempo real de discrepância facial para o SUPER
- state: `OPEN`
- reviewDecision: `CHANGES_REQUESTED`
- branch: `feature/TV-285-face-discrepancy-realtime-alert`
- url: https://github.com/TelevisaoHope/televisao-front/pull/157
- mergeable: `MERGEABLE`
- mergeStateStatus: `UNSTABLE`

### Checks

_nenhum check_

### Reviews

- **KaykyTwo** · `CHANGES_REQUESTED` · 2026-12-17T12:27:03Z · review `6391190101`
- local: `aberto`

Dá pra invalidar as queries de discrepância ao receber CONSULTATION.FACE_DISCREPANCY_STARTED? Se a tela da consulta já estiver aberta, clicar em “Ver discrepâncias” leva pra mesma rota e o registro que disparou o alerta pode continuar fora da lista até recarregar. A invalidação deveria acontecer mesmo com os avisos em tela desligados. (eu acho uma mudança legal)

### Threads inline

_nenhuma_

### Comentários gerais

**felipeSoaresEnterScience** · 2026-12-16T17:47:29Z · comment `7780243949`

- local: `aberto`

**SUPER_COLLABORATOR na lógica**

Incluí o SUPER_COLLABORATOR no alerta e nas telas de discrepância facial, como o SUPER_ADMIN. Criei `hasSuperRole` em `utils/role-getter.ts` para isso. Acompanha o televisao-api#135.

**KaykyTwo** · 2026-12-17T12:27:17Z · comment `7805904569`

- local: `aberto`

mas tirando esse ponto, LGTM
