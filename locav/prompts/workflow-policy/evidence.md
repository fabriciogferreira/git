# Locav Workflow Policy — Evidence

Load for Decisions + Evidence tables.

Index: `~/git/locav/prompts/workflow-policy.md`

## Evidence table on project content

Same contract as Olie (`~/git/olie/prompts/workflow-policy/evidence.md` **Evidence table on project content**): post a Brazilian Portuguese evidence table into the **card content** with MCP **`save-media-tool`** at the end of **pre-qa** (Implementation), **correction**, **colleague-review** (Pass or Corrigir only — not mid reviewer-fix), and **production-review**. On **pre-qa**, if a **Decisions** table applies, post it **first**, then this evidence table. **Never** the project description, Caderno/notebook, or PR body. Refresh the same round by posting again with the same exact `###` heading (latest media wins).

Locav specifics:

- **Front e2e:** Cypress lives in `locav-front` — you **may** cite Cypress (specs created/run/passed) on the card. Prefer short rows: `Cypress: criados, rodados e ok` / `falhou` / `n/a`.
- **Back formatting commit to exclude from diff `A..B`:** the PHP CS Fixer style commit from manager **Format** (not Pint).
- **Back repo:** `LocavApi`. Omit Front/Back sections when that surface was not touched.
- No private meta-repo Playwright ban for Locav e2e (EnterScience exception — **Running Cypress**).
- Still ban prompt paths, sandbox/VM/ledger jargon on the card.

### Template (Locav)

```markdown
### Evidência — Implementation

**Front**
| check | resultado |
| --- | --- |
| deploy | ok / falhou / n/a |
| e2e | Cypress: criados, rodados e ok / falhou / n/a |
| tsc | ok / falhou / n/a |
| lint | ok / falhou / n/a |

**Back**
diff: abc1234..def5678 (sem commit PHP CS Fixer)
| check | resultado |
| --- | --- |
| php-cs-fixer | ok / n/a |
| phpstan | ok / falhou / n/a |
| mutation | X% no diff; +Y pp; meta 1 pp: sim/não/n/a |
| coverage | X% no diff; +Y pp; meta 1 pp: sim/não/n/a |
| all test | X% (ou N passed / M total) |
```
