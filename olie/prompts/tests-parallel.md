# Tests parallel (agent)

Regression gate for **every repo the card changed**, **before** `~/git/olie/prompts/finalize.md`: Pest full suite (`api-main`), lint/typecheck/tests of `olie-fronts` / `backoffice` / `landing` / `websocket`, and Playwright (`olie-e2e`). Applies to any card that changed one of them — not only backend.

**You do not run the suites.** The user runs **Tests** in `~/git/manager.sh` (→ `actions/tests.sh` → `bin/workvm-host-card-tests`). That writes one artifact for all repos and upserts the XDG pest ledger when `api-main` is green. A later **Tests** re-run skips Pest when the previous full run already passed it and the API tree is unchanged; other changed repos still run. Force with `WORKVM_TESTS_FORCE_PEST=1`.

Contract: `~/git/lib/tests/ARTIFACT.md`  
Ledger: `~/.local/share/project-card-manager/ledgers/olie/pest-ledger.md`  
**Test Changed** is smoke only (`changed.json`) — it does **not** close this gate.

## What the user does

1. Manager → **Tests** → card.
2. Paste path to `latest.json` / `latest.md` (or ask you to open it), or send `i run`.

```
~/.local/share/project-card-manager/tests/<project>/<code-lower>/latest.json
```

## What you do

1. Open `latest.json`: `status`, `repos[]` (`pass` / `fail` / `error` / `skipped` each), `failures`.
2. `status=pass` or `empty` → every changed repo is green. Do **not** write `pre-qa-docs.json` here. Tell the user to run manager **Typecheck**, then paste `~/git/olie/prompts/typecheck.md`. Stop.
3. `status=needs_work` → fix the listed `failures` of the repos with `fail` (smallest change). Optional: skim each `repos[].log`. Do **not** run the suites in chat. Tell the user to re-run **Tests** until `pass`.
4. `status=error` → environment problem (e.g. e2e container down: user runs `workvm-host-card add --group front`; docker/install failure). Tell the user. Do **not** touch code and do **not** write `pre-qa-docs.json`.

**Do not write `pre-qa-docs.json` in this prompt.** That file is written from `~/git/olie/prompts/typecheck.md` after Typecheck is `pass`/`empty`.

## Forbidden (agent)

- Running any suite (`workvm-host-card-pest`, `yarn lint`, `pnpm …`, `playwright`) as a substitute for the manager
- Inventing a smaller `--filter` / file list to “pass” the gate
- Running Pint or any formatter (even though `CLAUDE.md` / `AGENTS.md` mentions it) — manager **Format** owns formatting; if you think a format run is needed, ask the user in chat and wait for their answer
- Opening `finalize.md` while `latest.json` is `needs_work` or `error` (unless user skips)
- Writing `pre-qa-docs.json` with any repo red or errored

## Chat commands

| Command | Do this |
| --- | --- |
| `i run` (user ran Tests) | Read `latest.json`. If green, tell them to run manager **Typecheck** then send `i run` again (that chains into `finalize.md` Phase A). Do not write the docs file here. |
| (user pasted artifact) | Read `latest.json` and follow **What you do**. |
| `to correct` | Fix failures from the latest red artifact; user re-runs Tests. |
| `try again` | After they re-ran Tests: read the new artifact. |
| `next prompt` | Only when artifact is `pass`/`empty` (or skip). Then `~/git/olie/prompts/typecheck.md`. |
