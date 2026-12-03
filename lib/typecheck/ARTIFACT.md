# Typecheck artifact (manager → agent)

Problema: o prompt rodava PHPStan, `vue-tsc` ou `tsc` e gastava o turno nisso.
O manager **Typecheck** roda o checador de cada repo que o card alterou e grava
um artefato. O agente só lê e corrige tipagem.

## Onde vive

```
${XDG_DATA_HOME:-~/.local/share}/project-card-manager/typecheck/<project>/<code-lower>/
  latest.json
  latest.md
  <timestamp>/   # cópia + um .log por repo
```

## O que roda (Olie)

Só repo alterado (commits vs base + staged + unstaged + untracked) que tenha
arquivo de tipo no change-set.

| Repo | Checador | Quando |
| --- | --- | --- |
| `api-main` | PHPStan (`phpstan.app.dist`, JSON) no container `hc-<id>-app-1` | PHP em `app/` (views ficam de fora) |
| `olie-fronts` | `yarn workspace @olie/management ts-check` | `.ts`/`.vue` em management ou ui |
| `olie-fronts` | `yarn workspace @olie/cockpit ts-check` | `.ts`/`.vue` em cockpit |
| `backoffice` / `landing` | `pnpm typecheck` | `.ts`/`.vue` alterado |
| `websocket` | `npx tsc --noEmit` | `.ts`/`.tsx` alterado |

Node roda em container efêmero, com o usuário do host, cache em `~/.cache/workvm-tests/`.
`olie-e2e` não entra.

O gate olha só finding com `in_changeset: true`. Erro em arquivo que o card não
mexeu fica no JSON com `in_changeset: false` e não muda `status` para `fail`.

## `latest.json` (version 1)

| Campo | Significado |
| --- | --- |
| `version` | `1` |
| `status` | `pass` \| `needs_work` \| `error` \| `empty` |
| `repos[]` | `name`, `tool`, `status` (`pass` `fail` `error` `skipped`), `reason`, `findings[]` |
| `findings[]` | `file`, `line`, `code`, `message`, `in_changeset` |
| `agent_action` | O que corrigir, ou `null` |
| `log_dir` | Pasta da corrida |

## Fluxo

1. Usuário: manager → **Typecheck** (depois de **Tests**).
2. `needs_work` → o prompt corrige os findings `in_changeset` e o usuário roda de novo.
3. `pass` ou `empty` → próximo é **Format**, depois `finalize.md`.
4. `error` → ambiente (container parado, install). Não editar código.
