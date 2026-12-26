# Finalize (Opbed)

Commit and push `main` on every dirty Opbed repo (`opbed-backend`, `opbed-frontend`, workspace meta `git/`). No PR. Push to `main` deploys.

**You do not commit or push.** Manager **Finalize** does that (`lib/opbed_finalize/ARTIFACT.md`).

Gates must already be green: Tests, Typecheck, and Coverage/Mutation when the backend changed. Tests may be `skipped` only when the user explicitly asked to skip Tests and `ledgers/opbed/tests-ledger.md` records `skip tests` for the current Tests `measured_at`. Do not rewrite the Tests artifact as `pass`.

## Phase A

1. Confirm Tests is `pass`/`empty`, or `skipped` via the tests ledger for this run. Confirm Typecheck `latest.json` is `pass`/`empty`. Confirm Coverage/Mutation when required.
2. List dirty files in each repo. Scope must match the change-set.
3. Write `opbed/finalize-commits.json` on the workspace meta `git/`:

```json
{"version":1,"repos":{"opbed-backend":"fix: …\n\nWhy.","opbed-frontend":"feat: …","git":"docs: …"}}
```

Only keys for dirty repos. Message focuses on **why**.

4. Close with an unmistakable line:
   - Ready → **`Pode rodar o script Finalize`**
   - Not ready → **`Ainda não rode o Finalize`** + blockers

## Phase B

Read `~/.local/share/project-card-manager/pre-qa/opbed/opbed/latest.json`.

- `pass` → report SHAs and that deploy was triggered. Recommend `production-review.md` after deploy.
- `needs_work` / `error` → fix JSON or report the environment error. User re-runs **Finalize**. Do not hand-commit.

## Chat commands

| Command | Do this |
| --- | --- |
| Typecheck `i run` (green) | Phase A. |
| `i run` after Finalize | Phase B. |
| `try again` | Re-read `latest.json`. |
