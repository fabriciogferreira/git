# Funil Dev - Olie Principal (ids estáveis)

O mapa de etapas do funil de desenvolvimento quase não muda. Sem este arquivo o agente re-resolve ids via MCP a cada move, ou inventa id errado quando o usuário cita só o nome.

**Funil:** `Dev - Olie Principal` · `project_funnel_id` **286** · prefix `DOP`

Quando o usuário pedir move por **nome** (ex.: “mova DOP-1138 para QA/CR”), use `move-project-to-funnel-step-tool` com `funnel_step_id` desta tabela. Confirme o nome na UI de Auto-review. Outros funis (HA, Locav, …): continue resolvendo ao vivo — não use estes ids.

| Ordem | Nome (exato no board) | `funnel_step_id` | Logical (board.md) |
| --- | --- | ---: | --- |
| 1 | Backlog | 1448 | — |
| 2 | Não iniciado | 1449 | `not-started` |
| 3 | Em progresso | 1450 | `in-progress` |
| 4 | Corrigir | 1451 | `changes-requested` |
| 5 | QA/CR | 1452 | `quality-review` |
| 6 | Validação | 1453 | `validation` |
| 7 | Revisão produção | 1454 | `production-review` |
| 8 | Concluído | 1455 | `done` |

Aliases aceitos (match case-insensitive, trim):

- `corrigir` / `corrigir ou melhorar` → **Corrigir** (1451)
- `revisão de produção` / `revisao producao` → **Revisão produção** (1454)
- `concluído` / `concluido` / `done` → **Concluído** (1455)

Forms ligados às etapas (só referência; Finalize / incoming_restrictions mandam):

| Etapa | `form_id` |
| --- | ---: |
| Não iniciado | 394 |
| QA/CR | 762 |
| Revisão produção | 454 |

### Docs form → `pre-qa-docs.json`

No fim do `implementation.md`, o agente grava `olie/cards/<CODE>/pre-qa-docs.json` com respostas dos campos **4163** (Sim/Não) e **4164** (detalhe). Manager **Finalize** lê o arquivo e faz o `set-form-answers-tool` — o agente não posta o form no paste de implementação.
