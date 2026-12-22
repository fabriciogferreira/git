# PRs do card

_Dumped at 2026-12-22T09:38:59-03:00 · 2 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## TelevisaoHope/televisao-front#160

- title: feat(TV-266): agendamento de consultas por loja (front)
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `feature/TV-266-allow-store-create-consultation`
- url: https://github.com/TelevisaoHope/televisao-front/pull/160
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **lint-fix** · workflow `Lint (Biome) - auto fix` · status `COMPLETED` · conclusion `SKIPPED`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/50867637572/job/157006319179

- **build-and-lint** · workflow `Bun Build` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/50867637622/job/157006333577

- **sync** · workflow `Sync preview into open PRs` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/50869604531/job/157012701054

- **Bun Tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-front/actions/runs/50867637597/job/157006331641

### Reviews

- **torelli-codigos** · `CHANGES_REQUESTED` · 2026-12-21T11:11:28Z · review `6438922975`
- local: `aberto`

- **torelli-codigos** · `APPROVED` · 2026-12-21T16:39:59Z · review `6444515970`
- local: `aberto`

LGTM - só arrumar os testes

### Threads inline

#### thread `5000150870` · `app/(private)/dashboard/consultations/new/_components/new-consultation-clinic-field.tsx:38` · outdated

- local: `resolvido` — resolvido no GitHub

**torelli-codigos** · 2026-12-21T10:57:53Z

Jogue para 'utils'

#### thread `5000157285` · `app/(private)/dashboard/consultations/new/_components/new-consultation-clinic-field.tsx:86` · outdated

- local: `resolvido` — resolvido no GitHub

**torelli-codigos** · 2026-12-21T10:58:32Z

Penso que você pode componentizar esse select e essas funções/consts

#### thread `5000159387` · `app/(private)/dashboard/consultations/new/_components/new-consultation-clinic-field.tsx:112` · outdated

- local: `resolvido` — resolvido no GitHub

**torelli-codigos** · 2026-12-21T10:58:45Z

Componentize + use o Select do shadcn.

#### thread `5000172674` · `app/(private)/dashboard/consultations/new/_components/new-consultation-clinic-field.tsx:1`

- local: `resolvido` — resolvido no GitHub

**torelli-codigos** · 2026-12-21T11:00:04Z

Inclusive ficou legal a ideia de 'filtrar por cidade', mas acho que você pode enviar como 'search' e 'searchBy=city'... algo do tipo.
Porque você joga a responsabilidade de filtrar para o _backend_, coisa assim. Não sei se entendi o funcionamento errado, ok? Não testei ainda.

#### thread `5000205682` · `app/(private)/dashboard/consultations/new/_components/new-consultation-form.tsx:47` · outdated

- local: `resolvido` — resolvido no GitHub

**torelli-codigos** · 2026-12-21T11:03:15Z

Isso eu acho que já existe numa _const_ global... se não existe, deveria

#### thread `5000210173` · `app/(private)/dashboard/consultations/new/_components/new-consultation-form.tsx:55` · outdated

- local: `resolvido` — resolvido no GitHub

**torelli-codigos** · 2026-12-21T11:03:40Z

🤔  me confunde se deveria estar aqui.

**torelli-codigos** · 2026-12-21T11:04:03Z

talvez seja usado em 'editar' também, então não sei se deve ficar nesse arquivo.

### Comentários gerais

_nenhum_

## TelevisaoHope/televisao-api#120

- title: feat (TV-266): loja pode criar consulta (api)
- state: `MERGED`
- reviewDecision: `APPROVED`
- branch: `feature/TV-266-allow-store-create-consultation`
- url: https://github.com/TelevisaoHope/televisao-api/pull/120
- mergeable: `UNKNOWN`
- mergeStateStatus: `UNKNOWN`

### Checks

- **lint-fix** · workflow `Lint (PHP CS Fixer) - auto fix` · status `COMPLETED` · conclusion `SKIPPED`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/50867573373/job/157006295328

- **sync** · workflow `Sync preview into open PRs` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/50869626516/job/157012776181

- **Laravel Tests** · workflow `Tests` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/TelevisaoHope/televisao-api/actions/runs/50867573371/job/157006278216

### Reviews

- **torelli-codigos** · `APPROVED` · 2026-12-21T11:02:31Z · review `6438979191`
- local: `aberto`

LGTM

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
