# Televisão Workflow Policy — Card context

Caderno, media, deferred decisions, card-vs-chat, PR feedback. Index: `workflow-policy.md`.

## Caderno / media (Card Spec)

Default: `televisao/cards/<CODE>/notebook/` + `media.md` from manager **Card Spec**. **`<CODE>` is UPPERCASE** (`TV-16`, never `tv-16`). Before “Spec missing”, resolve case-insensitive (prefer dir with `project.md` / `README.md`). Card Spec / open coalesce lowercase siblings into UPPER. Do **not** MCP-walk when the dump exists. Missing dump + prompt needs it → stop → user runs Card Spec. Live media only if user asks: `get-project-media-tool` with `filter: "default"` (never omit / never `content`).

## Prompt templates

Keep `{{ code }}` on disk. Substitute only in chat (`colleague review DOP-…` / `workvm-paste-prompt`). Never commit a substituted template — `git checkout -- path` if dirty. Rule: `prompt-templates-hands-off`.

## Card media analyses

Write under `televisao/cards/{CODE}/` with **UPPERCASE** `{CODE}` during media pass (same dir as Card Spec). Never create a lowercase sibling. Commit/push only at author `finalize` (if dirty), or in `finalize.md` before a production destroy — not mid-impl/correction.

## Closing PR review feedback

| Shape | Close how |
| --- | --- |
| Inline thread | After fix **and** validation stack (`implementation-validation` + gap→coverage→mutation when API changed, then Tests): **Resolve** |
| Review body (no threads) | Same stack → one public audit comment (`✅`/`⬜` + SHAs). Do not dismiss the review |

**Timing:** `correction.md` = fix + draft audit **in chat** + `local: resolvido` em `prs.md` / `prs-status.json` (o próximo Card Spec não apaga). Na Phase A do `finalize.md`, gravar `finalize-audit.json` + `finalize-evidence.md` (textos). **Manager Finalize** faz Resolve no GitHub + `gh pr comment` + posta Evidência — o agente **não** re-drive isso na Phase B. Feedback de PR para correção vem de `prs.md` do dump. Não chamar GitHub MCP nem `gh` na correção para Resolve/audit.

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

`~/git/televisao/prompts/` is private. On the card: findings the author can act on + Decisões/Evidência tables only. Ban: prompt paths, “next paste”, private e2e names, host-card/sandbox/ledger jargon. On Corrigir from colleague review, also post **Testes esperados** (scenarios in pt-BR — not ledger paths). Gap/mutation/coverage detail stays in chat on reviewer-fix; Evidence table still required on Pass/Corrigir (`evidence.md`). Next prompt **only in chat**. No premature product commit/PR hints before finalize.
