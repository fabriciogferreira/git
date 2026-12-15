# PRs do card

_Dumped at 2026-12-15T17:25:50-03:00 · 1 PR(s) linkado(s) no card (mídia, Caderno, forms)._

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
- mergeStateStatus: `CLEAN`

### Checks

- **security/snyk (guilherme22001)** · workflow `—` · status `SUCCESS` · conclusion `SUCCESS`
  - url: https://app.snyk.io/org/guilherme22001/pr-checks/b2c58712-9c8e-4538-81b0-cf041f15aa98

### Reviews

- **GuiHSilva** · `CHANGES_REQUESTED` · 2026-12-15T12:28:13Z · review `6351019880`
- local: `resolvido`

Segue a revisão bloqueante sobre o que conversamos: O refactor ficou bem testado, mas a tela ainda não passa pelo execute() da API. Os persistConfiguration* repetem as regras do controller antigo, então tela e API continuam divergindo (etiqueta em uso, sort_config, etiqueta duplicada, restrição de outro funil). O objetivo do card é uma regra só. Ajusta para a tela chamar os mesmos execute(). Onde o comportamento precisar ser diferente, deixa explícito e testado.

O mesmo serve para as lógicas que for necessário alterar o comportamento ja escrito nas service, se precisar alterar minimamente o front para seguir o mesmo comportamento, ok. Lembre-se que vamos mexer mais nessa questão do front no próximo card que vc assumiu, então, aqui no front é o mínimo operacional.

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
