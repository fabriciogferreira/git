# Gap seed artifact (manager → agent)

Problema: `test-gap-analysis.md` pedia ao agente MCP do card + montar change-set +
extrair testes no chat. O manager coleta requisitos (Card Spec) e testes do
change-set **de cada repositório do card**; o agente só **julga** o que falta e
reporta / implementa.

## Onde vive

```
${XDG_DATA_HOME:-~/.local/share}/project-card-manager/gap/<project>/<code>/
  latest.json
  latest.md
```

Cópia legível também em `<project>/cards/<CODE>/gap-seed.md` (quando Card Spec existe).

## `latest.json` (version 2)

| Campo | Significado |
| --- | --- |
| `version` | `2` (v1 era só `*Test.php` do backend) |
| `project` / `code` | Card |
| `measured_at` | ISO local |
| `api_main` | Árvore Laravel do card (`api-main` / `LocavApi` / `televisao-api` / `opbed-backend`) |
| `worktree` | Raiz do host-card (`worktree/`) |
| `tip` | `git rev-parse HEAD` da API |
| `status` | `ready` \| `empty` \| `error` (v1 também emitia `skip_no_backend`) |
| `spec_dir` | Path do Card Spec (dirs UPPERCASE; Gap resolve case-insensitive) |
| `requirements` | Trechos de `project.md` + títulos do Caderno |
| `repos[]` | Cada repo do projeto: `name`, `kind`, `root`, `changed[]` |
| `tests[]` | Testes do change-set em **todo** repo: `repo`, `path`, `kind`, `root`, títulos |
| `app_files[]` | `app/**/*.php` do change-set da API (contexto de coverage; não é o único gatilho) |
| `agent_action` | Instrução curta para o agente |

`tests[].kind`: `pest` \| `vitest` \| `playwright` \| `cypress` \| `unit`.

Vale para **todo** projeto do menu Gap (`olie`, `locav`, `televisao`, `opbed`). Olie coleta
`api-main`, `olie-fronts`, `backoffice`, `landing`, `websocket` e a suíte privada
`olie-front-tests` (Vitest `unit/` + Playwright `tests/`). Locav: Pest + Cypress
e `*.test.ts` do `locav-front`. Televisão: Pest + `*.test.ts(x)` dos fronts/meet
+ Vitest `unit/` e Playwright das suítes privadas `televisao-*-e2e`. Opbed: Pest
em `opbed-backend` + Vitest/Playwright de `opbed-frontend` (clones vivos em
`~/git/opbed/`; o host-card Opbed não isola esses repos no worktree). Sem Card
Spec: o seed segue `ready` e o requisito é `{{ feature }}` no chat.

Change-set = commits vs base + staged + unstaged + untracked (o card sujo entra).
API Laravel ainda usa o fallback merged-tip de Coverage.

`status=ready` → agente compara requisitos × `tests[]` de **todos** os repos
alterados e sai com **No tests to add** ou **Tests to add** (título + descrição +
repo/camada). Não re-monta change-set nem MCP-dump. Card só de front também é
`ready`: falta de Vitest/Playwright/Cypress é gap.

`status=empty` → nenhum repo de produto/teste alterado (prompt/card meta sozinho
não conta).

`status=error` → Card Spec ou card host ausente; usuário corrige no manager.

Artefato v1 (`skip_no_backend`, `tests[]` sem `repo`) está stale: re-rodar **Gap**.

## Resolve da API (Televisão/Locav)

`bin/workvm-host-card-gap` usa `workvm_host_card_resolve_api_main` (igual Coverage/Mutation):
clone do card em `worktree/<repo>` se existir, senão `$GIT_ROOT/<project>/<repo>`
(`televisao-api` / `LocavApi`). Passa `--worktree` para o seed achar fronts e a suíte privada.

Olie: se `olie-front-tests` (ou legado `olie-e2e`) for clone com `.git` próprio em
`worktree/olie-front-tests` ou `worktree/git/olie/olie-front-tests`, o change-set
sai desse clone (`unit/`, `tests/`). O meta `worktree/git` só entra no layout
antigo em que a suíte ainda era pasta versionada, sem `.git` próprio.
