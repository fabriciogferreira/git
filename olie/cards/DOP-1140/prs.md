# PRs do card

_Dumped at 2026-12-17T16:48:05-03:00 · 1 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/api-main#789

- title: DOP-1140: api-main handoff
- state: `OPEN`
- reviewDecision: `CHANGES_REQUESTED`
- branch: `feature/DOP-1140-funnel-config-unified-api`
- url: https://github.com/olie-ai/api-main/pull/789
- mergeable: `MERGEABLE`
- mergeStateStatus: `BLOCKED`

### Checks

- **security/snyk (guilherme22001)** · workflow `—` · status `SUCCESS` · conclusion `SUCCESS`
  - url: https://app.snyk.io/org/guilherme22001/pr-checks/6e0cf957-1046-485c-be36-c1894e966cdd

### Reviews

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-12-15T12:28:13Z · review `6351019880`
- local: `resolvido`

Segue a revisão bloqueante sobre o que conversamos: O refactor ficou bem testado, mas a tela ainda não passa pelo execute() da API. Os persistConfiguration* repetem as regras do controller antigo, então tela e API continuam divergindo (etiqueta em uso, sort_config, etiqueta duplicada, restrição de outro funil). O objetivo do card é uma regra só. Ajusta para a tela chamar os mesmos execute(). Onde o comportamento precisar ser diferente, deixa explícito e testado.

O mesmo serve para as lógicas que for necessário alterar o comportamento ja escrito nas service, se precisar alterar minimamente o front para seguir o mesmo comportamento, ok. Lembre-se que vamos mexer mais nessa questão do front no próximo card que vc assumiu, então, aqui no front é o mínimo operacional.

### Threads inline

_nenhuma_

### Comentários gerais

**fabriciogferreira** · 2026-12-15T23:42:21Z · comment `7753617714`

- local: `resolvido`

## Auditoria — review 6351019880

- `persistConfiguration*` agora reutiliza os núcleos compartilhados dos services REST (`create*` / `update*` / `assertNotInUse` / `assertUsable` / `fillConfigurationStep` / same-funnel em restrições), sem aninhar Gate/txn do `execute()` no batch da tela.
- Envelope de duplicata de etiqueta alinhado a `validation_errors` (mesmo toast genérico do front).
- Orquestração da tela (omissão no payload, batch, limites do plano) permanece explícita e coberta por Feature/characterization.
- Sem mudança de produto no olie-fronts neste card; suite privada e e2e baseline atualizados ao contrato.
- Gates: Gap ready, Coverage pass, Mutation pass, Tests pass, Typecheck empty.
