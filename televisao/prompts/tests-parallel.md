# Tests parallel (agent)

Regression gate for **every repo the card changed**, **before** `~/git/televisao/prompts/finalize.md`: Pest (`televisao-api`), Biome (`televisao-front` / `televisao-meet-front`), `bun test` (`televisao-meet-core`), and private Vitest + Playwright when fronts or the matching suite changed (**frontend-testing.md**).

**You do not run the suites.** The user runs **Tests** in `~/git/manager.sh` (→ `actions/tests.sh` → `bin/workvm-host-card-tests`). That writes one artifact for all repos and upserts the XDG pest ledger when `televisao-api` is green. A later **Tests** re-run skips Pest when the previous full run already passed it and the API tree is unchanged; other changed repos still run. Force with `WORKVM_TESTS_FORCE_PEST=1`.

Contract: `~/git/lib/tests/ARTIFACT.md`  
Ledger: `~/.local/share/project-card-manager/ledgers/televisao/pest-ledger.md`  
**Test Changed** is smoke only (`changed.json`) — it does **not** close this gate.

Private Playwright results stay in chat only — never cite `televisao-*-e2e` on the card/PR.

## What the user does

1. Manager → **Tests** → card.
2. Paste path to `latest.json` / `latest.md` (or ask you to open it), or send `i run`.

```
~/.local/share/project-card-manager/tests/televisao/<code-lower>/latest.json
```

## What you do

1. Open `latest.json`: `status`, `repos[]` (`pass` / `fail` / `error` / `skipped` each), `failures`.
2. `status=pass` or `empty` → every changed repo is green. Tell the user to run manager **Typecheck**, then paste `~/git/televisao/prompts/typecheck.md`. Stop.
3. `status=needs_work` → fix the listed `failures` of the repos with `fail` (smallest change). Do **not** run the suites in chat. Tell the user to re-run **Tests** until `pass`.
4. `status=error` → environment problem (backend/e2e container down, bun). Tell the user. Do **not** touch code.

## Forbidden (agent)

- Running any suite (`agent-docker` Pest, Biome, Playwright) as a substitute for the manager
- Inventing a smaller `--filter` / file list to “pass” the gate
- Running PHP CS Fixer / Biome `--write` — manager **Format** / Finalize owns formatting
- Opening `finalize.md` while `latest.json` is `needs_work` or `error` (unless user skips)
- Citing private e2e on card/PR

## Chat commands

| Command | Do this |
| --- | --- |
| `i run` (user ran Tests) | Read `latest.json`. If green, tell them to run manager **Typecheck** then send `i run` again (that chains into `finalize.md` Phase A). |
| (user pasted artifact) | Read `latest.json` and follow **What you do**. |
| `to correct` | Fix failures from the latest red artifact; user re-runs Tests. |
| `try again` | After they re-ran Tests: read the new artifact. |
| `next prompt` | Only when artifact is `pass`/`empty` (or skip). Then `~/git/televisao/prompts/typecheck.md`. |
