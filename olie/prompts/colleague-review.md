# Colleague Card Review — coordinator

Review card `{{ code }}` in 'QA/CR'. Product review = `colleague-review-core.md`. You do **not** measure Coverage/Mutation/Tests and do **not** MCP-rebuild Card Spec.

Outcome: **Colleague review outcome** in `workflow-policy/gates.md`. Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers or the whole `workflow-policy/` tree.

## 0. Preconditions (user / manager)

| Need | Source |
| --- | --- |
| Host-card | Manager **Open** |
| Card Spec | `olie/cards/{{ code }}/` (raiz do meta-repo) — missing → **stop** |
| Gap / Coverage / Mutation (if backend) / Tests | Manager artifacts under `~/.local/share/project-card-manager/…` |

Do **not** sandbox-measure or MCP-rebuild the dump. Missing backend artifacts → scoreboard **pending (user)**; Pass→Validação only when `pass`/`empty`/`skipped` (or user skips).

## 1. Bootstrap

1. Read dump: `project.md`, `media.md`, `notebook/`.
2. Confirm 'QA/CR' (dump; MCP details only if user asked to refresh board).
3. Classify bounce from `media.md` logs (`workflow-policy/gates.md`). Record `bounce=yes/no`.
4. Backend touch from dump/PRs — empty three-dot alone ≠ no backend.
5. Prefer Open checkout; no destroy at end. Record `started_at` UTC.

## 2. Product review

Run `colleague-review-core.md` for `{{ code }}` (pass bounce + dump path). **Forbidden:** coverage/mutation/Tests measure loops.

**Ordem obrigatória** (só o revisor; sem `pre-qa`, que é handoff do autor):

1. Core (`colleague-review-core.md`) — product pass/fail  
2. Gap — obrigatório quando há backend: lê o seed do manager e registra `Tests to add` como finding  
3. Coverage — artifact do manager (pending/skipped se ausente)  
4. Mutation — artifact do manager (pending/skipped se ausente)  
5. Tests (suite completa) — artifact do manager (pending/skipped se ausente)  

**Revisor commita só testes ou correções simples, e só no fim.** Quem revisa e não é o autor pode commitar na branch do card, somente depois de seguir todo o fluxo (passos 1–5 e outcome). Antes disso, testes e correções ficam no working tree. Apenas:

- testes que cobrem os `Tests to add` do Gap; ou
- correções simples, sem mudança de comportamento de produto nem de contrato de API.

Qualquer outra mudança vira finding na revisão (Card content). Não reescreva testes existentes do autor, não crie branch nova e não faça push sem pedido explícito. Medir gates (Coverage/Mutation/Tests do card) continua fora deste prompt; rodar só o teste novo para validar o commit é permitido.

## 3–4. Gates + outcome

Só depois dos passos 1–5 acima, aplique **Colleague review outcome**:

- **Corrigir** — core (or non-test) fail  
- **Reviewer-fix** — core Pass + gates abertos (gap/coverage/mutation/tests) → stay QA/CR; só findings, sem fix pelo revisor  
- **Pass** — core Pass + gates clean/skipped → approve PRs + move Validação  
- **Refuse Pass** — `bounce=yes` from author reproduce-handoff (or unrebutted post-deploy defect media) without the triad → back to core as Fail (`workflow-policy/gates.md`)  

Evidence on Pass/Corrigir (`workflow-policy/evidence.md`). Card notes: findings only (**Card content vs chat**).

## 5. Scoreboard

Card · owners · started/ended · duration · backend · dump path · core Pass/Fail · bounce · author reproduce-handoff yes/no (quote) · Gap/Coverage/Mutation/Tests status · UX/E2E/CAPTCHA · PRs · funnel · incidents.
