# Locav Workflow Policy — Evidence tables

Load only when posting Decisões/Evidência to card content.

Index: `~/git/locav/prompts/workflow-policy.md`

## Evidence table on project content

Author handoff, correction, **and** colleague Pass/Fail: write the markdown into `locav/cards/<CODE>/finalize-evidence.md` (and `finalize-decisions.md` if needed). The agent **only generates that text** (plus related finalize JSON/files). **Do not** call `save-media-tool` — or ask permission to call it — for Evidência, Decisões, disclaimer, Testes esperados, or any review handoff content in implementation, correction, colleague-review, or finalize Phase A/B. **Manager Finalize** (user-run script) posts via `save-media-tool` — Phase B does **not** call MCP either. Never description, Caderno (via notebook MCP), or PR from the agent. Caderno «Como validar em produção» is a separate text file (`finalize-notebook-como-validar.json`) that Finalize upserts — see `card-context.md` / `ARTIFACT.md`. On `finalize.md`, Decisões file first (if any) then Evidência (`card-context.md`).

| Trigger | Heading |
| --- | --- |
| Implementation handoff (`finalize`, author → 'QA/CR') | `### Evidência — Implementation` |
| Correction (and refresh on the following finalize) | `### Evidência — {N}º Correção` |
| Colleague Pass or Corrigir | `### Evidência — {N}º QA/CR pelo {Nome}` |
| Production review | `### Evidência — {N}º Revisão em Produção` |

`{N}` = count of same heading kind in Card Spec `media.md` + 1 (reuse same `###` to refresh a round). No sandbox/ledger/prompt paths in values. E2E: `verificado localmente (ok)` etc. — never name `Cypress in locav-front` (**Cypress (in-repo)** in `host.md`).

**Diff for % rows:** `A..B` = merge-base..last non-formatting commit. Exclude the style commit from manager **Format** (**Formatting** in `host.md`). State `diff: A..B` under the heading when Back % rows apply.

Omit Front or Back section if that surface was not touched. UX rows when UI touched: contraste (claro+escuro, padrão Olie — no axe gate), feedback (loading/erro API), comportamento (aceite/overlay/clicável).

### JS→TS / Options→Composition (Implementation / Correção, Olie fronts only)

When front JS/Vue touched, after Front table add non-empty tables only:

- Arquivos mexidos mas não convertidos para TypeScript | motivo  
- Novos arquivos que nasceram em JavaScript | motivo  
- Vue mexidos mas não convertidos para Composition | motivo  
- Novos Vue em Options API | motivo  

Omit empty tables. Converted / new TS / Composition need no success table on the card.

### Template — Implementation / Correção / QA/CR

```markdown
### Evidência — Implementation

**Front**
| check | resultado |
| --- | --- |
| deploy | ok / falhou / n/a |
| e2e | verificado localmente (ok) / falhou / n/a |
| tsc | ok / falhou / n/a |
| lint | ok / falhou / n/a |
| contraste | ok claro+escuro / falhou / n/a |
| feedback | loading+erro API ok / falhou / n/a |
| comportamento | aceite+overlay+clicável ok / falhou / n/a |

**Back**
diff: abc1234..def5678 (sem Pint)
| check | resultado |
| --- | --- |
| pint | ok / n/a |
| phpstan | ok / falhou / n/a |
| mutation | X% no diff; meta 1 pp: sim/não/n/a |
| coverage | X% no diff; meta 1 pp: sim/não/n/a |
| all test | N passed / M total |
```

### Template — Production review

Post after the production pass (or on Fail/Blocked when useful). One row per planned criterion from `production-review.md`. Redact passwords/tokens/PII. Do not use local/host-card URLs as production proof.

```markdown
### Evidência — {N}º Revisão em Produção

**Deploy:** confirmado em produção — sim / não (como: …)

| critério | URL/área | ação | esperado | observado | resultado |
| --- | --- | --- | --- | --- | --- |
| … | … | … | … | … | ok / falhou / bloqueado |
```

Omit rows not attempted. `resultado: bloqueado` when access/data/deploy/surface blocked that criterion.
