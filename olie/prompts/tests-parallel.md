# Tests parallel (agent)

Regression gate for **every repo the card changed**, **before** `~/git/olie/prompts/pre-qa.md`: Pest full suite (`api-main`), lint/typecheck/tests of `olie-fronts` / `backoffice` / `landing` / `websocket`, and Playwright (`olie-e2e`). Applies to any card that changed one of them — not only backend.

**You do not run the suites.** The user runs **Tests** in `~/git/manager.sh` (→ `actions/tests.sh` → `bin/workvm-host-card-tests`). That writes one artifact for all repos and upserts the XDG pest ledger when `api-main` is green.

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
2. `status=pass` or `empty` → every changed repo is green. If the user sent `i run`, confirm the artifact is newer than the last code change (`measured_at`; each `repos[].tip` matches that repo's HEAD), then write `pre-qa-docs.json` per `implementation.md` (**Pre-QA docs answers**). Then tell the user: run manager **Pre-QA** once. Stop.
3. `status=needs_work` → fix the listed `failures` of the repos with `fail` (smallest change). Optional: skim each `repos[].log`. Do **not** run the suites in chat. Tell the user to re-run **Tests** until `pass`.
4. `status=error` → environment problem (e.g. e2e container down: user runs `workvm-host-card add --group front`; docker/install failure). Tell the user. Do **not** touch code and do **not** write `pre-qa-docs.json`.

**Write `pre-qa-docs.json` only when `status` is `pass`/`empty` and every repo in `repos[]` is `pass` or `skipped`.**

## Forbidden (agent)

- Running any suite (`workvm-host-card-pest`, `yarn lint`, `pnpm …`, `playwright`) as a substitute for the manager
- Inventing a smaller `--filter` / file list to “pass” the gate
- Opening `pre-qa.md` while `latest.json` is `needs_work` or `error` (unless user skips)
- Writing `pre-qa-docs.json` with any repo red or errored

## Chat commands

| Command | Do this |
| --- | --- |
| `i run` (user ran Tests) | Read `latest.json`; if green, write the Pre-QA docs file and tell them to run Pre-QA once (**What you do** step 2). |
| (user pasted artifact) | Read `latest.json` and follow **What you do**. |
| `to correct` | Fix failures from the latest red artifact; user re-runs Tests. |
| `try again` | After they re-ran Tests: read the new artifact. |
| `next prompt` | Only when artifact is `pass`/`empty` (or skip). Then `pre-qa.md`. |
