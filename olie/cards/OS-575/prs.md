# PRs do card

_Dumped at 2026-12-21T09:22:33-03:00 · 1 PR(s) linkado(s) no card (mídia, Caderno, forms)._

Cada review, thread e comentário tem a linha `local: aberto` ou `local: resolvido`.
O estado mora em `prs-status.json`: a correção grava resolvido ao fechar o ponto, e o próximo dump não apaga.
Thread já resolvida no GitHub entra como resolvido também.
Cada PR OPEN traz `mergeable` / `mergeStateStatus` (via `gh`); `CONFLICTING` ou `DIRTY` → `**merge conflict: yes**` (finding obrigatório na correção).
Cada PR também traz `### Checks`: resultado das Actions (`statusCheckRollup`) e, se falhou, o motivo.

Forma: `{"<owner>/<repo>#<n>": {"reviews"|"threads"|"comments": {"<id>": {"status": "resolvido", "note": "..."}}}}`.

## olie-ai/olie-fronts#855

- title: OS-575 S: Campos de Texto em formulário sendo "limpos"
- state: `OPEN`
- reviewDecision: `—`
- branch: `bugfix/OS-575-prevent-form-text-loss`
- url: https://github.com/olie-ai/olie-fronts/pull/855
- mergeable: `MERGEABLE`
- mergeStateStatus: `CLEAN`

### Checks

- **Lint** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/50063306821/job/154339483889

- **Lint commit messages** · workflow `CI` · status `COMPLETED` · conclusion `SUCCESS`
  - url: https://github.com/olie-ai/olie-fronts/actions/runs/50063306821/job/154339482184

### Reviews

_nenhuma review_

### Threads inline

_nenhuma_

### Comentários gerais

_nenhum_
