# Typecheck (agent)

Type gate **after** manager **Tests** and **before** manager **Format**. PHPStan on touched `api-main` PHP, `vue-tsc` on touched front packages, `tsc` on touched `websocket`.

**You do not run the checker.** The user runs **Typecheck** in `~/git/manager.sh` (→ `actions/typecheck.sh` → `bin/workvm-host-card-typecheck`). That writes the artifact. You only **read it** and **fix typings**.

Contract: `~/git/lib/typecheck/ARTIFACT.md`

## What the user does

1. Manager → **Typecheck** → card (after **Tests** is green).
2. Paste the path, or send `i run`.

```
~/.local/share/project-card-manager/typecheck/olie/<code-lower>/latest.json
```

## What you do

1. Open `latest.json`.
2. `status=pass` or `empty` → stop fixing types. If the user sent `i run` and the Tests artifact is also `pass` or `empty`, write `olie/cards/{{ code }}/pre-qa-docs.json` following **Finalize docs answers** in `~/git/olie/prompts/implementation.md`. Then tell the user to run manager **Format** (when PHP changed) and `~/git/olie/prompts/finalize.md`.
3. `status=needs_work` → for each `repos[].findings[]` with `in_changeset: true`, fix the typing with the smallest edit. Do not change behavior. Do not silence an error with a blanket ignore. Do not edit a finding with `in_changeset: false`. Do **not** run PHPStan, `vue-tsc`, or `tsc`. Tell the user to re-run **Typecheck**.
4. `status=error` → environment (container down, install failed). Tell the user. Do not edit code and do not write `pre-qa-docs.json`.

## Forbidden (agent)

- `vendor/bin/phpstan`, `vue-tsc`, `tsc`, `pnpm typecheck`, `yarn workspace … ts-check`
- Treating an outside-changeset finding as work
- Running Pint or any formatter (even though `CLAUDE.md` / `AGENTS.md` mentions it) — manager **Format** owns formatting; if you think a format run is needed, ask the user in chat and wait for their answer
- Opening `finalize.md` while this artifact is `needs_work` or `error`

If tooling fails or stalls: stop — treat as **this prompt needs updating**. Exception: `olie-flow-ai` `needsAuth` → **MCP auth** (`workflow-policy/tools.md`).

## Chat commands

| Command | Do this |
| --- | --- |
| (user ran Typecheck / pasted artifact) | Read `latest.json` and follow **What you do**. |
| `i run` | Same. On `pass`/`empty`, write the docs file, then Format and `finalize.md`. |
| `try again` | After they re-ran Typecheck: read the new `latest.json`. |
| `next prompt` | Only when this artifact is `pass`/`empty`. Then manager **Format** and `~/git/olie/prompts/finalize.md`. |
