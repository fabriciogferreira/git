# Pest suite artifact (componente api-main do manager Tests)

> O gate agora é o artefato agregado de `lib/tests/ARTIFACT.md` (todos os repos alterados).
> Este arquivo descreve só o resumo do Pest que o `score.py` gera para o `api-main`.

Problema: `pest-parallel.md` mandava o agente rodar a suite full no chat. O
manager já tem **Pest** (`workvm-host-card-pest`). Medir lá; o agente só lê o
artefato e, se vermelho, conserta.

## Onde vive

```
${XDG_DATA_HOME:-~/.local/share}/project-card-manager/tests/<project>/<code>/<timestamp>/api-main-score/
  latest.json
  latest.md
```

Ledger: `~/.local/share/project-card-manager/ledgers/olie/pest-ledger.md`
(uma linha por card@tip quando **pass**).

## `latest.json` (version 1)

| Campo | Significado |
| --- | --- |
| `version` | `1` |
| `project` / `code` | Card |
| `measured_at` | ISO local |
| `api_main` | Worktree |
| `tip` | `git rev-parse HEAD` short |
| `status` | `pass` \| `needs_work` \| `error` |
| `exit_code` | Exit do `workvm-host-card-pest` |
| `summary` | Contagens parseadas do log (`passed`, `failed`, `skipped`, …) |
| `failures` | Lista curta de testes/arquivos falhos (best-effort) |
| `agent_action` | Instrução se vermelho; senão `null` |
| `log` | Path do log da corrida |

Pest verde (`exit_code=0`) é parte do gate; **Test Changed** não substitui o gate.

## Fluxo

1. Usuário: manager → **Tests**.
2. Script grava artefato; se pass, upsert no ledger XDG (`sha:` tip).
3. Agente: `pass` → ok / pre-QA; `needs_work` → implementa fixes a partir de `failures` / log; usuário re-roda Tests.
