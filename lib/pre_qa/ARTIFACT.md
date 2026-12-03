# Finalize — artefato do handoff autor → QA/CR (manager → agent)

Problema: o fechamento misturava julgamento (UX, docs, evidência) com I/O
mecânico (commitlint, `gh pr create`, checklist, forms, move). O menu
**Finalize** faz o mecânico só nessa saída (autor → QA/CR). O prompt
`olie/prompts/finalize.md` decide a saída: esta, Validação ou Concluído.
O diretório do artefato continua `pre-qa/` para não quebrar cards já medidos.

## Onde vive

```
${XDG_DATA_HOME:-~/.local/share}/project-card-manager/pre-qa/<project>/<code>/
  latest.json
  latest.md
```

## `latest.json` (version 1)

| Campo | Significado |
| --- | --- |
| `version` | `1` |
| `project` / `code` | Card |
| `measured_at` | ISO local |
| `status` | `pass` \| `needs_work` \| `blocked` \| `error` |
| `dry_run` | `true` se não escreveu board/PRs |
| `docs_update` | `sim` \| `nao` \| `unknown` — prefer `olie/cards/<CODE>/pre-qa-docs.json` from implementation; `--docs` is fallback |
| `gates` | Tests/Coverage/Mutation artifact status (when backend) |
| `repos[]` | Por clone: branch, commitlint, PR url/number, push |
| `checklist` | Toggle **Pull Request criado** result |
| `forms` | Docs form + PR URL fields written |
| `move` | Destination step + verified stage |
| `agent_actions[]` | O que o agente ainda deve fazer |

`status=pass` → board em QA/CR, PRs ok, checklist ok. Agente: evidência/decisões + relatório.

`status=needs_work` → mecânico parcial (ex.: commitlint vermelho, PR sem reviewer). Agente corrige código/mensagens; user re-roda **Finalize**.

`status=blocked` → falta gate manager (Tests/Coverage) ou Card Spec / Open.

## Flags do binário

```
workvm-host-card-pre-qa --project olie --code CODE \
  [--docs sim|nao] [--cards-root DIR] [--dry-run] [--skip-pr] [--skip-move] [--skip-checklist]
```

Default: **apply** (cria PR, toggle, move). Manager menu = apply. Use `--dry-run` para só planejar.

**Docs form (762 / fields 4163+4164):** implementation writes `pre-qa-docs.json` under the Card Spec folder; Finalize reads it and calls `set-form-answers-tool`. `--docs` only if that file is missing.
