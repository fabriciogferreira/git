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

## O que roda

Só repo alterado (commits vs base + staged + unstaged + untracked) que tenha
arquivo de tipo no change-set.

### Olie

| Repo | Checador | Quando |
| --- | --- | --- |
| `api-main` | PHPStan (`phpstan.app.dist`, JSON) no container `hc-<id>-app-1` (presença de `vendor/bin/phpstan` via `docker exec` — o worktree host só tem stub; vendor real é `SB_API_VENDOR`) | PHP em `app/` (views ficam de fora) |
| `olie-fronts` | `yarn workspace @olie/management ts-check` | `.ts`/`.vue` em management ou ui |
| `olie-fronts` | `yarn workspace @olie/cockpit ts-check` | `.ts`/`.vue` em cockpit |
| `backoffice` / `landing` | `pnpm typecheck` | `.ts`/`.vue` alterado |
| `websocket` | `npx tsc --noEmit` | `.ts`/`.tsx` alterado |

### Locav

| Repo | Checador | Quando |
| --- | --- | --- |
| `LocavApi` | skip (sem PHPStan no produto) | — |
| `locav-front` | `bunx tsc --noEmit` | `.ts`/`.tsx`/`.vue` alterado |

### Opbed

| Repo | Checador | Quando |
| --- | --- | --- |
| `opbed-backend` | PHPStan (`phpstan.neon`) + Type Coverage `--min=100` no `hc-<id>-backend-1` | PHP alterado |
| `opbed-frontend` | `bunx tsc --noEmit` | `.ts`/`.tsx` alterado |

### Televisão

| Repo | Checador | Quando |
| --- | --- | --- |
| `televisao-api` | PHPStan no `hc-<id>-backend-1` (`/srv`) | PHP em `app/` (e correlatos) |
| `televisao-front` / `televisao-meet-core` | `bunx tsc --noEmit` | TS alterado |
| `televisao-meet-front` | `bun run typecheck` | TS alterado |

Node/Bun no host ou container efêmero; cache em `~/.cache/workvm-tests/`.
E2E não entra.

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
4. `error` → ambiente (container parado, install). Não editar código. Exit 2 do `tsc` com diagnóstico não é ambiente.
