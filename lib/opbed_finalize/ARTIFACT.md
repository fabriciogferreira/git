# Finalize Opbed (manager → agent)

Opbed não tem cards nem PR. O menu **Finalize** commita e faz push de `main`
nos repos sujos (`opbed-backend`, `opbed-frontend`, meta `git`).

## Artefato

```
${XDG_DATA_HOME:-~/.local/share}/project-card-manager/pre-qa/opbed/opbed/
  latest.json
  latest.md
```

## Gates

| Gate | Quando exige `pass`/`empty` |
| --- | --- |
| Tests | sempre; skip só com ledger `skip tests` amarrado ao `measured_at` atual |
| Typecheck | sempre |
| Coverage | `opbed-backend` `app/**/*.php` no change-set |
| Mutation | qualquer path do `opbed-backend`; skip só com ledger `skip mutation` |

## Mensagens

O agente grava `opbed/finalize-commits.json` no meta do card:

```json
{"version":1,"repos":{"opbed-backend":"fix: testing env\n\nWhy.","git":"docs: fluxo i finished"}}
```

Sem mensagem num clone sujo o script aborta. `.env*` (exceto `.env.example`) não entra no commit. Sem `--force`.
