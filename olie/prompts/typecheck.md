# Typecheck (agent)

Type gate **after** manager **Tests** and **before** manager **Finalize**. PHPStan on touched `api-main` PHP, `vue-tsc` on touched front packages, `tsc` on touched `websocket`.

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
2. `status=pass` or `empty`:
   - Stop fixing types.
   - If the user sent **`i run`** (or equivalent “rodei o Typecheck” after a green run) **and** the Tests artifact is also `pass`/`empty`:
     1. Write `olie/cards/{{ code }}/pre-qa-docs.json` (**Finalize docs answers** in `implementation.md`).
     2. **Immediately** continue into `~/git/olie/prompts/finalize.md` **Phase A** for this card — do **not** ask them to paste `finalize.md`, do **not** wait for “rode o finalize prompt…”.
     3. End Phase A by saying clearly whether they **may run the manager Finalize script now**, or what still blocks it (see `finalize.md`).
   - If they only pasted the artifact / asked for a type fix (no `i run` handoff): report green and say next is `finalize.md` (or `i run` to auto-chain). Do not open Finalize unless they ask or send `i run` / `next prompt` / `finalize`.
3. `status=needs_work` → for each `repos[].findings[]` with `in_changeset: true`, fix the typing with the smallest edit. Do not change behavior. Do not silence an error with a blanket ignore. Do not edit a finding with `in_changeset: false`. Do **not** run PHPStan, `vue-tsc`, or `tsc`. Tell the user to re-run **Typecheck**. Do **not** open `finalize.md`.
4. `status=error` → environment (container down, install failed). Tell the user. Do not edit code and do not write `pre-qa-docs.json`. Do **not** open `finalize.md`.

## Forbidden (agent)

- `vendor/bin/phpstan`, `vue-tsc`, `tsc`, `pnpm typecheck`, `yarn workspace … ts-check`
- Treating an outside-changeset finding as work
- Running Pint or any formatter (even though `CLAUDE.md` / `AGENTS.md` mentions it) — manager **Finalize** owns the style commit; if you think a format run is needed, ask the user in chat and wait for their answer
- Opening `finalize.md` while this artifact is `needs_work` or `error`
- Asking the user to paste `finalize.md` after a green `i run` (you must run Phase A yourself)

If tooling fails or stalls: stop — treat as **this prompt needs updating**. Exception: `olie-flow-ai` `needsAuth` → **MCP auth** (`workflow-policy/tools.md`).

## Chat commands

| Command | Do this |
| --- | --- |
| (user ran Typecheck / pasted artifact) | Read `latest.json` and follow **What you do**. |
| `i run` | Read artifact. On `pass`/`empty` + Tests green → write docs file → **run `finalize.md` Phase A now** → tell them when they can run the **Finalize** script. |
| `try again` | After they re-ran Typecheck: read the new `latest.json`. |
| `next prompt` / `finalize` | Only when this artifact is `pass`/`empty`. Then `~/git/olie/prompts/finalize.md` (same Phase A path as `i run`). |
