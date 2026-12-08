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
| `finalize-commits.json` | saída do autor (Em progresso / Corrigir) **e** colleague Pass com clone sujo | `{"version":1,"repos":{"api-main":"feat(funnels): subject\n\nWhy."}}` — **api-main** scope = one `[a-z]+` word (CaptainHook `scopeCase: lower`; no `project-funnel`) |
| `pr-bodies.json` | Locav e Televisão, ao criar PR | `{"version":1,"repos":{"LocavApi":"<template preenchido>"}}` |
| `review-outcome.json` | QA/CR ou Revisão produção | `{"version":1,"result":"pass"}` — `pass`, `fail` ou `reviewer-fix` |
| `pre-qa-docs.json` | Olie, saída do autor | o de sempre (Postman) |

A chave de `repos` é o diretório do clone. Sem mensagem convencional num
clone sujo, o Finalize para antes do commit. Sem corpo em Locav/Televisão,
não cria o PR. `reviewer-fix` e `blocked` não movem.

## O que o script faz

| Etapa atual | Ação |
| --- | --- |
| Em progresso / Em andamento (L/T) ou Corrigir (`implementation` / `correction`) | Typecheck `pass`/`empty`/`skipped`; commit dirty; Format (commit próprio); push tip; PR se não houver um aberto (ou edita o aberto); preenche **assignees/reviewers** do GitHub (`@me` + `~/.config/workvm/pr-defaults.json`); checklist **Pull Request criado** só no Olie e só se criou PR; forms de PR; garante **assignee** no card (filtro 8663 Em progresso / equivalente L/T); move para QA/CR |
| QA/CR | `pass` → commit dirty + Format (commit próprio) + push tip; garante **Revisor** (form 254 / filtros 8665·8664, usuário autenticado) → Validação; `fail` → garante Revisor + move-only Corrigir (sem commit) |
| Revisão produção / Revisão de produção (L/T) | `pass` → Concluído; `fail` → Corrigir (move-only; sem commit/Format) |

## `latest.json` (version 1)

| Campo | Significado |
| --- | --- |
| `status` | `pass` \| `needs_work` \| `blocked` \| `error` |
| `stage` / `handoff` | etapa lida e o tipo de saída (`author`, `colleague`, `production`) |
| `commits` | `clean`, `committed`, `would_commit` ou `needs_work` por repo (autor e colleague Pass) |
| `format` | saída do Format (autor e colleague Pass) |
| `pushes` | author e colleague Pass: push tip após commit/Format (`ok`, `would_push`, `needs_work`) |
| `repos[]` | commitlint e PR (`created`, `exists`, `skipped`, `needs_work`) — saída do autor |
| `checklist` | toggle, ou `skipped` quando não criou PR |
| `forms` | docs (Olie) e URLs de PR |
| `move` | etapa de destino e `verified` |
| `agent_actions[]` | o que ainda falta |

`status=pass` na saída do autor: card em QA/CR, PRs e checklist coerentes com o que foi criado.

## Flags do binário

```
workvm-host-card-pre-qa --project olie|locav|televisao --code CODE \

  [--docs sim|nao] [--cards-root DIR] [--dry-run] [--skip-pr] [--skip-move] [--skip-checklist]
```

O menu não pergunta o modo: roda o apply. `--dry-run` continua no binário.
