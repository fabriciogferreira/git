# PRs do card

_Dumped at 2026-12-09T11:04:05-03:00 · 3 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## TelevisaoHope/televisao-meet-front#45

- title: refactor(TV-289): alinhar schema de imagem do meet-front ao novo contrato Media da API
- state: `OPEN`
- reviewDecision: `—`
- branch: `refactor/TV-289-replace-image-with-media`
- url: https://github.com/TelevisaoHope/televisao-meet-front/pull/45
- mergeable: `MERGEABLE`
- mergeStateStatus: `UNSTABLE`

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

**github-actions[bot]** · 2026-12-03T15:01:56Z · comment `7382445446`

- local: `aberto`

<!-- react-doctor:summary -->

**React Doctor** found no new issues. 🎉

<sub>Reviewed by [React Doctor](https://react.doctor) for commit `fc3e0b1`.</sub>

## TelevisaoHope/televisao-front#146

- title: refactor(TV-289): substituir Image por Media e criar o componente <Media />
- state: `OPEN`
- reviewDecision: `—`
- branch: `refactor/TV-289-replace-image-with-media`
- url: https://github.com/TelevisaoHope/televisao-front/pull/146
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_

## TelevisaoHope/televisao-api#121

- title: refactor: substituir Image por Media para suportar imagem e vídeo
- state: `OPEN`
- reviewDecision: `—`
- branch: `refactor/TV-289-replace-image-with-media`
- url: https://github.com/TelevisaoHope/televisao-api/pull/121
- mergeable: `MERGEABLE`
- mergeStateStatus: `UNSTABLE`

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
