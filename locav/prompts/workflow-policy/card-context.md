# Locav Workflow Policy — Card context

Caderno, media, deferred decisions, card-vs-chat, PR feedback. Index: `workflow-policy.md`.

## Caderno / media (Card Spec)

Default: `locav/cards/<CODE>/notebook/` + `media.md` from manager **Card Spec**. **`<CODE>` is UPPERCASE** (`LCV-17`, never `lcv-17`). Before “Spec missing”, resolve case-insensitive (prefer dir with `project.md` / `README.md`). Card Spec / open coalesce lowercase siblings into UPPER. Dump also writes the **parent** (`parent_id`) and **direct children** (`children[]` from get-project) as sibling folders under `cards/` (one hop; `--no-with-parent` / `--no-with-children` to skip). Cited cards in this Caderno/description get a stage summary in `cited.md` (one hop). Do **not** MCP-walk when the dump exists. Missing dump + prompt needs it → stop → user runs Card Spec. Live media only if user asks: `get-project-media-tool` with `filter: "default"` (never omit / never `content`).

### Como validar em produção

Author (`implementation.md` / `correction.md` when acceptance changes) writes **only** `finalize-notebook-como-validar.json` under `locav/cards/<CODE>/` with `name` exactly **`Como validar em produção`** and markdown of 3–7 production steps (no secrets/localhost). **Do not** call notebook create/edit MCP — **Manager Finalize** upserts the Caderno page (`ARTIFACT.md`).

`project.slim.json` / `project.md` include **tags** (project N:N funnel tag; each tag has `project_funnel_id`). Use them for **Card branch** below.

## Card branch

Locav does **not** take the branch from a board form (Olie reads the Card Spec `media.md` timeline). Derive it like Televisão:

`{grupo}/{código}-{nome}`

| Part | Source | Rules |
| --- | --- | --- |
| `grupo` | Funnel tags on the card for **Dev - Locav** only (`project_funnel_id` = Spec funnel id, usually `333`) | Case-insensitive name match: `feature` and/or `melhoria` → `feature`; `manutenção` → `refactor`; `bug` → `bugfix`. Precedence if several match: **bugfix > refactor > feature**. None of these → **stop** and ask (only ambiguity of grupo). |
| `código` | `project.code` in Spec | Lowercase (`lcv-12`) |
| `nome` | `project.name` in Spec | Translate to English; lowercase; words separated by `-`; **only** `[a-z0-9]` (strip other characters) |

Do **not** recommend alternate names or ask the user to invent the slug when Spec + tags are enough. Spec without `tags` (old dump) → `get-project-details-tool` and use `tags[]` filtered by Dev - Locav `project_funnel_id`, then ask the user to re-run **Card Spec**.

Example: tag `Manutenção` + name “Trocar autenticação…” → `refactor/lcv-12-replace-project-authentication-remove-passport-use-sanctum`.

## Prompt templates

Keep `{{ code }}` on disk. Substitute only in chat (`colleague review DOP-…` / `workvm-paste-prompt`). Never commit a substituted template — `git checkout -- path` if dirty. Rule: `prompt-templates-hands-off`.

## Card media analyses

Write under `locav/cards/{CODE}/` with **UPPERCASE** `{CODE}` during media pass (same dir as Card Spec). Never create a lowercase sibling. Commit/push only at author `finalize` (if dirty), or in `finalize.md` on a production Pass — not mid-impl/correction.

## Closing PR review feedback

| Shape | Close how |
| --- | --- |
| Inline thread | After fix **and** validation stack (`implementation-validation` + gap→coverage→mutation when API changed, then Tests): **Resolve** |
| Review body (no threads) | Same stack → one public audit comment (`✅`/`⬜` + SHAs). Do not dismiss the review |

**Timing:** `correction.md` = fix + draft audit in chat (no Resolve / no audit post). Ao fechar o ponto, gravar `local: resolvido` em `prs.md` e `prs-status.json` (o próximo Card Spec não apaga). Public close = `finalize.md` Phase B after manager **Finalize**: Resolve no GitHub e, se ainda estiver `aberto`, o mesmo `resolvido` local. Feedback de PR para correção / retorno ao QA/CR vem de `prs.md` do dump (Card Spec, via `gh` no host). Não chamar `gh` na correção para Resolve/audit (Finalize/script).

**Merge conflicts:** Card Spec also dumps each PR’s GitHub `mergeable` / `mergeStateStatus` into `prs.md`. `CONFLICTING` or `DIRTY` → `**merge conflict: yes**` — mandatory correction finding even with zero review/chat comments (`correction.md` §0–§2).

## PR links on the card

Manager **Finalize** writes URLs. Agent verifies artifact; do not re-drive form answers for the normal handoff.

## Deferred decisions

Signals: “decidir”, “a critério…”, “TBD”, `X ou Y` as a real fork (not “email or phone required”).

1. **Stop** — list options + **recommendation** (ground in this card’s Card Spec + parent/children dumps when listed; cite CODE).
2. User chooses → record escolha + motivo curto no plan.
3. At author `finalize` Phase A: if any answered this round, write `finalize-decisions.md` (heading below) — **script** posts via `save-media`. Same for Evidência → `finalize-evidence.md` (`evidence.md`). Colleague Pass/Fail also writes `finalize-evidence.md` in the review paste; Finalize posts it (never `save-media` for Evidência in the agent).

| Trigger | Heading |
| --- | --- |
| Implementation | `### Decisões — Implementation` |
| Correção | `### Decisões — {N}º Correção` |

Columns: `decisão` \| `opções` \| `escolha` \| `motivo`. Never description/Caderno/PR.

## Card content vs chat

`~/git/locav/prompts/` is private. On the card: findings the author can act on + Decisões/Evidência tables only. Ban: prompt paths, “next paste”, private e2e names, host-card/sandbox/ledger jargon. On Corrigir from colleague review, also post **Testes esperados** (scenarios in pt-BR — not ledger paths). Gap/mutation/coverage detail stays in chat on reviewer-fix; Evidence table still required on Pass/Corrigir via `finalize-evidence.md` (`evidence.md`). Next prompt **only in chat**. No premature product commit/PR hints before finalize.
