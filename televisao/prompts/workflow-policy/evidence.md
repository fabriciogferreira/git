# Televisão Workflow Policy — Evidence

Load for Decisions + Evidence tables.

Index: `~/git/televisao/prompts/workflow-policy.md`

## Evidence table on project content

Same contract as Olie (`~/git/olie/prompts/workflow-policy/evidence.md` **Evidence table on project content**): post a Brazilian Portuguese evidence table into the **card content** with MCP **`save-media-tool`** at the end of **pre-qa** (Implementation), **correction**, **colleague-review** (Pass or Corrigir only — not mid reviewer-fix), and **production-review**. On **pre-qa**, if a **Decisions** table applies, post it **first**, then this evidence table. **Never** the project description, Caderno/notebook, or PR body. Refresh the same round by posting again with the same exact `###` heading (latest media wins).

Televisão specifics:

- **Front e2e:** private Playwright — on the card use `verificado localmente (ok)` / `falhou` / `n/a` only; never name `televisao-*-e2e` or meta paths (**Running Playwright**).
- **Back formatting / generated commits to exclude from diff `A..B`:** the Pint style commit from manager **Format**, and the dedicated Scribe output commit when present (**Scribe (API docs)** / **Formatting**).
- **Back repo:** `televisao-api`. Front may include `televisao` Next app and/or meet fronts when touched — one **Front** section covering the changed front surface(s).
- Still ban prompt paths, sandbox/VM/ledger jargon on the card.

### Template (Televisão)

```markdown
### Evidência — Implementation

**Front**
| check | resultado |
| --- | --- |
| deploy | ok / falhou / n/a |
| e2e | verificado localmente (ok) / falhou / n/a |
| tsc | ok / falhou / n/a |
| lint | ok / falhou / n/a |

**Back**
diff: abc1234..def5678 (sem Pint/Scribe)
| check | resultado |
| --- | --- |
| pint | ok / n/a |
| phpstan | ok / falhou / n/a |
| mutation | X% no diff; +Y pp; meta 1 pp: sim/não/n/a |
| coverage | X% no diff; +Y pp; meta 1 pp: sim/não/n/a |
| all test | X% (ou N passed / M total) |
```
