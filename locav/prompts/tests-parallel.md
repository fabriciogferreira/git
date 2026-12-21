# Tests parallel (agent)

Regression gate for **every repo the card changed**, **before** `~/git/locav/prompts/finalize.md`: Pest full suite (`LocavApi`) and `bun run lint` (`locav-front`). Applies to any card that changed one of them — not only backend.

**You do not run the suites.** The user runs **Tests** in `~/git/manager.sh` (→ `actions/tests.sh` → `bin/workvm-host-card-tests`). That writes one artifact for all repos and upserts the XDG pest ledger when `LocavApi` is green. A later **Tests** re-run skips Pest when the previous full run already passed it and the API tree is unchanged; other changed repos still run. Force with `WORKVM_TESTS_FORCE_PEST=1`.

Contract: `~/git/lib/tests/ARTIFACT.md`  
Ledger: `~/.local/share/project-card-manager/ledgers/locav/pest-ledger.md`  
**Test Changed** is smoke only (`changed.json`) — it does **not** close this gate.

## What the user does

1. Manager → **Tests** → card.
2. Paste path to `latest.json` / `latest.md` (or ask you to open it), or send `i run`.

```
~/.local/share/project-card-manager/tests/locav/<code-lower>/latest.json
```

## What you do

1. Open `latest.json`: `status`, `repos[]` (`pass` / `fail` / `error` / `skipped` each), `failures`.
2. `status=pass` or `empty` → every changed repo is green. Tell the user to run manager **Typecheck**, then paste `~/git/locav/prompts/typecheck.md`. Stop.
3. `status=needs_work` → fix the listed `failures` of the repos with `fail` (smallest change). Do **not** run the suites in chat. Tell the user to re-run **Tests** until `pass`.
4. `status=error` → environment problem (container down, bun/docker). Tell the user. Do **not** touch code.

## Forbidden (agent)

- Running any suite (`artisan test`, `bun run lint`, Cypress) as a substitute for the manager
- Inventing a smaller `--filter` / file list to “pass” the gate
- Running PHP CS Fixer or other formatters — manager **Format** / Finalize owns formatting
- Opening `finalize.md` while `latest.json` is `needs_work` or `error` (unless user skips)

## Chat commands

| Command | Do this |
| --- | --- |
| `i run` (user ran Tests) | Read `latest.json`. If green, tell them to run manager **Typecheck** then send `i run` again (that chains into `finalize.md` Phase A). |
| (user pasted artifact) | Read `latest.json` and follow **What you do**. |
| `to correct` | Fix failures from the latest red artifact; user re-runs Tests. |
| `try again` | After they re-ran Tests: read the new artifact. |
| `next prompt` | Only when artifact is `pass`/`empty` (or skip). Then `~/git/locav/prompts/typecheck.md`. |
