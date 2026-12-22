# Finalize — artefato do handoff (manager → agent)

Problema: o fechamento misturava julgamento com I/O (commit, format, `gh pr`,
checklist, forms, move). O menu **Finalize** faz o mecânico. O prompt só
julga e grava os arquivos que o script lê. O diretório do artefato continua
`pre-qa/`.

## Onde vive

```
${XDG_DATA_HOME:-~/.local/share}/project-card-manager/pre-qa/<project>/<code>/
  latest.json
  latest.md
```

## Arquivos que o agente grava

No Card Spec (`<project>/cards/<CODE>/`):

| Arquivo | Quando | Forma |
| --- | --- | --- |
| `finalize-commits.json` | saída do autor (Em progresso / Corrigir) **e** colleague Pass com clone sujo | string: `{"version":1,"repos":{"api-main":"feat(funnels): subject\n\nWhy."}}` **ou** objeto com allowlist: `{"message":"…","paths":["tests/…"]}` — sem `paths` = `git add -A`; com `paths` = só esses arquivos e dirty fora da lista → `needs_work`. **api-main** scope = one `[a-z]+` word (CaptainHook `scopeCase: lower`; no `project-funnel`). Inclua também suites privadas sujas (Olie: `olie-front-tests`; Televisão: `televisao-front-e2e` / `televisao-meet-front-e2e`) — Finalize **commita + faz push** da tip; **não** abre PR/checklist/forms da empresa |
| `pr-bodies.json` | Locav e Televisão, ao criar PR | `{"version":1,"repos":{"LocavApi":"<template preenchido>"}}` |
| `finalize-evidence.md` | saída do autor (Implementation / Correção) **e** colleague Pass/Fail (QA/CR) | markdown da tabela Evidência (`evidence.md`); **script** posta via `save-media-tool` — agente **não** `save-media` |
| `finalize-decisions.md` | se houve Decisões nesta rodada | markdown Decisões; **script** posta |
| `finalize-notebook-como-validar.json` | saída do autor (Implementation / Correção) | `{"version":1,"name":"Como validar em produção","markdown":"…"}` — **3–7** passos pt-BR; **script** cria/atualiza a página no Caderno (`create-notebook-page-tool` / `edit-notebook-page-tool`) — agente **não** chama notebook MCP |
| `finalize-audit.json` | retorno de Corrigir (opcional mas recomendado) | `{"version":1,"repos":{"televisao-api":"## Auditoria…"}}` — **script** `gh pr comment` |
| `finalize-skip-gates.json` | usuário pediu pular gate (ex. e2e) | `{"version":1,"skipped":["tests"],"note":"…"}` — author handoff não bloqueia em Tests `needs_work`/`fail`/`error` |
| `review-outcome.json` | QA/CR ou Revisão produção | `{"version":1,"result":"pass"}` — `pass`, `fail` ou `reviewer-fix` |
| `pre-qa-docs.json` | Olie, saída do autor | o de sempre (Postman) |

Commit em `olie-fronts`: husky chama `yarn commitlint`; o script garante `node_modules/.bin` + shim `yarn` que só encaminha o comando (não exige yarn real no PATH do manager).

A chave de `repos` é o diretório do clone. Prefira `paths[]` quando o working
tree pode ter artefato gerado (fixture, snapshot, saída de medida) — senão o
`add -A` sobe tudo. Sem mensagem convencional num clone sujo, o Finalize para
antes do commit. Sem corpo em Locav/Televisão,
não cria o PR. Sem `finalize-evidence.md` na saída do autor **ou** colleague
Pass/Fail → **abort antes** de commit/Format/push/PR/forms/move (`needs_work`);
não move o card. Colleague: o script posta a Evidência **antes** do move.
Se um run antigo já moveu e só faltava a Evidência, o re-run em QA/CR posta
só a mídia (repair) quando o `latest.json` anterior era esse gap author.
`reviewer-fix` e `blocked` não movem.

O agente **não** chama `gh` Resolve, `gh pr comment`, `set-form-answers`,
`save-media` nem `create-notebook-page-tool` / `edit-notebook-page-tool` no
handoff — só grava esses arquivos. Phase B = confirmar o artefato.

## O que o script faz

| Etapa atual | Ação |
| --- | --- |
| Em progresso / Em andamento (L/T) ou Corrigir (`implementation` / `correction`) | Typecheck `pass`/`empty`/`skipped`; commit dirty (**Televisão:** sem paths Scribe; também `televisao-*-e2e` se sujo; **Olie:** também `olie-front-tests` se sujo); Format (commit próprio; só produto); **Televisão:** Scribe generate + commit próprio (`docs: regenerate Scribe`); push tip de produto **e** suite privada (NFF pós-rebase → `--force-with-lease` só se HEAD e `origin/<branch>` divergiram; nunca em develop/preview/main/master); PR se não houver um aberto (ou edita o aberto) — **exceto** suite privada (push-only); preenche **assignees/reviewers** do GitHub (`@me` + `~/.config/workvm/pr-defaults.json`); checklist **Pull Request criado** só no Olie e só se criou PR; forms de PR (funil `forms_from_project_funnel`); posta Decisões/Evidência/Caderno «Como validar em produção»/audit se os arquivos existirem; saindo de **Corrigir**, Resolve threads nos PRs do head; garante **assignee** no card; move para QA/CR |
| QA/CR | exige `finalize-evidence.md`; posta Evidência antes do move; `pass` → commit dirty (produto + suite privada; suíte em `main` vai para a branch do card antes do commit) + Format (+ Scribe no Televisão) + push tip (mesmo NFF/`--force-with-lease`; suite privada push-only) + `gh pr review --approve` nos PRs **de produto** abertos da branch; garante **Revisor** (form 254 / filtros 8665·8664, usuário autenticado) → Validação; `fail` → garante Revisor + move-only Corrigir (sem commit, sem approve); card já em Validação com `review-outcome` pass → commit leftover dirty (suite privada em `main` inclusive) + push + aprova (não move de novo) |
| Revisão produção / Revisão de produção (L/T) | `pass` → Concluído (o host-card permanece); `fail` → Corrigir (move-only). Login `purge-done` limpa Concluído ≥10d. Agente não roda destroy. |

## `latest.json` (version 1)

| Campo | Significado |
| --- | --- |
| `status` | `pass` \| `needs_work` \| `blocked` \| `error` |
| `stage` / `handoff` | etapa lida e o tipo de saída (`author`, `colleague`, `production`) |
| `commits` | `clean`, `committed`, `would_commit` ou `needs_work` por repo (autor e colleague Pass) |
| `format` | saída do Format (autor e colleague Pass) — commit `style: format PHP with …` |
| `scribe` | Televisão: saída do Scribe (`ok` / `skipped` / `needs_work`); commit `docs: regenerate Scribe` quando a saída muda |
| `pushes` | author e colleague Pass: push tip após commit/Format/Scribe (`ok`, `would_push`, `needs_work`; `force_with_lease: true` quando o retry pós-rebase rodou) |
| `approvals` | colleague Pass: `gh pr review --approve` por repo (`approved`, `would_approve`, `skipped`, `needs_work`). Agente não chama `gh` |
| `repos[]` | commitlint e PR (`created`, `exists`, `skipped`, `needs_work`) — saída do autor |
| `checklist` | toggle, ou `skipped` quando não criou PR |
| `forms` | docs (Olie) e URLs de PR |
| `media` | Decisões / Evidência / Caderno «Como validar» postados (ou `needs_work` se faltar evidence ou falhar notebook) |
| `audit` | `gh pr comment` por repo |
| `resolve` | Resolve de threads (Corrigir) |
| `move` | etapa de destino e `verified` |
| `agent_actions[]` | o que ainda falta |

`status=pass` na saída do autor: card em QA/CR, PRs e checklist coerentes com o que foi criado.

## Flags do binário

```
workvm-host-card-pre-qa --project olie|locav|televisao --code CODE \

  [--docs sim|nao] [--cards-root DIR] [--dry-run] [--skip-pr] [--skip-move] [--skip-checklist]
```

O menu não pergunta o modo: roda o apply. `--dry-run` continua no binário.
