# Olie Workflow Policy — Card context

Caderno, media, deferred decisions, card-vs-chat, PR feedback. Index: `workflow-policy.md`.

## Caderno / media (Card Spec)

Default: `olie/cards/<CODE>/notebook/` + `media.md` from manager **Card Spec**. **`<CODE>` is UPPERCASE** (`DOP-1180`, never `dop-1180`). Before “Spec missing”, resolve case-insensitive (prefer dir with `project.md` / `README.md`). Card Spec / open coalesce lowercase siblings into UPPER. Dump also writes the **parent** (`parent_id`) and **direct children** (`children[]` from get-project) as sibling folders under `cards/` (one hop; `--no-with-parent` / `--no-with-children` to skip). Do **not** MCP-walk when the dump exists. Missing dump + prompt needs it → stop → user runs Card Spec. Live media only if user asks: `get-project-media-tool` with `filter: "default"` (never omit / never `content`).

## Cited cards

Card Spec of **this** card also refreshes cards cited by code (`DOP-1140`) or by a **labeled** project id (`id \`…\``) in this card's description + Caderno. One hop. `media.md` UUIDs are not project ids.

Read `olie/cards/<CODE>/cited.md` on the open card for code / name / stage. Do **not** call `get-project-details-tool` to learn a dependency stage. Do **not** trust leftover `cards/<OTHER>/project.md` from an older session. Missing `cited.md` → ask the user to re-run **Card Spec**.

## Card branch

Olie takes the git branch from the Card Spec **timeline**, not from form 394 and not from a live MCP read.

1. Prefer `project.md` **Branch** when the dump already copied it from `media.md`.
2. Else read `media.md` (newest first): latest `Campo Branch alterada … para <name>`, or `[Gerador de branch] <name>`.
3. Missing / `vazio` → **stop**. Ask the user to refresh **Card Spec** after the board writes Branch. Do **not** call `get-project-details-tool`, `get-model-dynamic-forms-tool`, or `get-form-answers-tool` for this.

Use that exact name on every product repo the card touches.

### Como validar em produção

Author (`implementation.md` / `correction.md` when acceptance changes) writes **only** `finalize-notebook-como-validar.json` under `olie/cards/<CODE>/` with `name` exactly **`Como validar em produção`** and markdown of 3–7 gui1 steps (expected results, no secrets/local URLs). Prefer what to **prove** and any setup hints (funnel shape, automation triggers). **Do not** call `create-notebook-page-tool` / `edit-notebook-page-tool` — **Manager Finalize** upserts the Caderno page. The production reviewer **builds** that scenario on gui1 if it is not already there (`production-review.md` **Setup**).

## Prompt templates

Keep `{{ code }}` on disk. Substitute only in chat (`colleague review DOP-…` / `workvm-paste-prompt`). Never commit a substituted template — `git checkout -- path` if dirty. Rule: `prompt-templates-hands-off`.

## Card media analyses

Write under `olie/cards/{CODE}/` with **UPPERCASE** `{CODE}` during media pass (same dir as Card Spec). Never create a lowercase sibling. Commit/push only at author `finalize` (if dirty), or in `finalize.md` on a production Pass — not mid-impl/correction.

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
3. At author `finalize` Phase A: if any answered this round, write `finalize-decisions.md` (heading below) — **script** posts via `save-media`. Same for Evidência → `finalize-evidence.md` (`evidence.md`). Colleague Pass/Fail and correction also write `finalize-evidence.md`; Finalize posts it. The agent never calls `save-media-tool` for Evidência or Decisões.

| Trigger | Heading |
| --- | --- |
| Implementation | `### Decisões — Implementation` |
| Correção | `### Decisões — {N}º Correção` |

Columns: `decisão` \| `opções` \| `escolha` \| `motivo`. Never description/Caderno/PR.

## Card content vs chat

`~/git/olie/prompts/` is private. On the card: findings the author can act on + Decisões/Evidência tables only. Ban: prompt paths, “next paste”, private e2e names, host-card/sandbox/ledger jargon. On Corrigir from colleague review, also post **Testes esperados** (scenarios in pt-BR — not ledger paths). Gap/mutation/coverage detail stays in chat on reviewer-fix; Evidence table still required on Pass/Corrigir via `finalize-evidence.md` (`evidence.md`). Next prompt **only in chat**. No premature product commit/PR hints before finalize.
