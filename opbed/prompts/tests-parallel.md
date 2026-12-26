# Tests (Opbed)

Full suite gate after Mutation (or after Gap when backend did not change). Pest on `opbed-backend`, lint + Vitest + Playwright on `opbed-frontend`.

**You do not run the suites.** The user runs manager **Tests**. You only read the artifact. A later **Tests** re-run skips Pest when the previous full run already passed it and the API tree is unchanged; other changed repos still run. Force with `WORKVM_TESTS_FORCE_PEST=1`.

```
~/.local/share/project-card-manager/tests/opbed/opbed/latest.json
```

**Test Changed** is smoke only — it does **not** close this gate.

## What you do

1. Open `latest.json`.
2. `pass` or `empty` → tell the user to run manager **Typecheck**, then `i run`.
3. `needs_work` → fix listed failures (smallest change). User re-runs **Tests**. Do not run Pest/Vitest/Playwright in chat.
4. `error` → environment. Tell the user. Do not edit product code.

## Chat commands

| Command | Do this |
| --- | --- |
| `i run` | Read `latest.json`. Green → ask for Typecheck + `i run`. |
| `to correct` | Fix failures from the red artifact. |
| `try again` | Re-read after a new Tests run. |
