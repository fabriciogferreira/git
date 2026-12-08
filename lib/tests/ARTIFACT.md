# Tests artifact (manager → agent)

Problema: o gate era só o Pest do `api-main`. Card que mexia em `olie-fronts`,
`backoffice`, `landing`, `websocket` ou nos specs e2e passava sem teste/lint desses
repos, e o agente gravava o handoff como verde. O manager **Tests** roda o runner
de cada repo alterado e grava um artefato único; o agente só lê.

## Onde vive

```
${XDG_DATA_HOME:-~/.local/share}/project-card-manager/tests/<project>/<code-lower>/
  latest.json   # modo full (fecha o gate)
  latest.md
  changed.json  # modo Test Changed (smoke — NUNCA fecha o gate)
  changed.md
  <timestamp>/  # cópia + um .log por repo
```

## O que roda (Olie)

Só repos que o card **alterou** (commits vs base + staged + unstaged + untracked).

| Repo | Runner (full) | Test Changed |
| --- | --- | --- |
| `api-main` | Pest suite completa (`workvm-host-card-pest`) + ledger XDG quando verde | só os `*Test.php` alterados |
| `olie-fronts` | `yarn lint` (+ `lint-cockpit` se cockpit/ui) + `node --test` dos `*.test.mjs` | igual (ts-check é do projeto todo) |
| `backoffice` | `pnpm typecheck` + `pnpm lint` | typecheck + eslint nos arquivos alterados |
| `landing` | `pnpm typecheck` + `lint` + `test:unit` (vitest unit+nuxt) | typecheck + eslint + `vitest related` |
| `websocket` | `npm run lint` | eslint nos arquivos alterados |
| `olie-e2e` | Playwright suite completa (default; `E2E_SUITE=smoke` = pack curto) | só os specs alterados |

- Lint e typecheck contam como teste nos repos sem suíte.
- `landing` `test:e2e` fica de fora (precisa do site no ar).
- Node roda em container efêmero (`node:22-alpine`/`node:22`/`node:20`), com o usuário do host (arquivos root quebram o destroy) e cache em `~/.cache/workvm-tests/`.
- **e2e** roda quando `olie-fronts` mudou ou há spec e2e alterado. Precisa do grupo `front` (`hc-<id>-olie-e2e-1` rodando); sem ele o resultado é `error`, não `skipped`.
- `olie-e2e` é o clone do meta-repo do card (`worktree/git/olie/olie-e2e`): detecta mudanças não commitadas/não enviadas.

## `latest.json` (version 2)

| Campo | Significado |
| --- | --- |
| `version` | `2` |
| `project` / `code` / `mode` | Card; `full` \| `changed` |
| `measured_at` | ISO local |
| `status` | `pass` \| `needs_work` \| `error` \| `empty` |
| `tip` | tip do `api-main` (compat com o Pre-QA) |
| `repos[]` | `name`, `status` (`pass` `fail` `error` `skipped`), `runner`, `reason`, `changed_count`, `tip`, `dirty`, `exit_code`, `duration_s`, `log`, `summary`/`failures` (Pest), `tail` (se vermelho) |
| `failures` | Lista achatada `repo: teste/arquivo` |
| `agent_action` | Instrução se vermelho/erro; senão `null` |
| `log_dir` | Pasta da corrida |

`status`: `needs_work` se algum repo falhou; `error` se algum não pôde rodar (ambiente);
`pass` se todos os que rodaram passaram; `empty` se nenhum repo alterado precisava rodar.

## Gate

O agente só grava `pre-qa-docs.json` com `latest.json` em `pass` (ou `empty`) e **todos**
os repos alterados verdes. `error` não é verde: avisar o usuário, não gravar.

## Fluxo

1. Usuário: manager → **Tests** (ou **Test Changed** para smoke).
2. Script grava o artefato; Pest verde faz upsert no ledger XDG (`sha:` tip).
3. Agente: `pass` → docs + Pre-QA; `needs_work` → corrige `failures`/log; `error` → avisa o usuário (ambiente).
