# Typecheck (agent)

Type gate **after** manager **Tests** and **before** manager **Finalize**. PHPStan on touched `televisao-api`, `tsc` / `bun run typecheck` on touched fronts/meet.

**You do not run the checker.** The user runs **Typecheck** in `~/git/manager.sh` (→ `actions/typecheck.sh` → `bin/workvm-host-card-typecheck`). That writes the artifact. You only **read it** and **fix typings**.

Contract: `~/git/lib/typecheck/ARTIFACT.md`

## What the user does

1. Manager → **Typecheck** → card (after **Tests** is green).
2. Paste the path, or send `i run`.

```
~/.local/share/project-card-manager/typecheck/televisao/<code-lower>/latest.json
```

## What you do

1. Open `latest.json`.
2. `status=pass` or `empty`:
   - Stop fixing types.
   - If the user sent **`i run`** (or equivalent after a green run) **and** the Tests artifact is also `pass`/`empty`:
     1. **Immediately** continue into `~/git/televisao/prompts/finalize.md` **Phase A** for this card — do **not** ask them to paste `finalize.md`.
     2. End Phase A by saying clearly whether they **may run the manager Finalize script now**, or what still blocks it.
   - If they only pasted the artifact: report green and say next is `finalize.md` (or `i run` to auto-chain).
3. `status=needs_work` → for each `repos[].findings[]` with `in_changeset: true`, fix the typing with the smallest edit. Do **not** run PHPStan/`tsc`. Tell the user to re-run **Typecheck**. Do **not** open `finalize.md`.
4. `status=error` → environment (container down). Tell the user. Do not edit code. Do **not** open `finalize.md`.

Televisão has **no** Olie docs form — do not write `pre-qa-docs.json`.

## Forbidden (agent)

- `vendor/bin/phpstan`, `tsc`, `bun run typecheck` as a substitute for the manager
- Treating an outside-changeset finding as work
- Running formatters — manager **Finalize** owns the style commit
- Opening `finalize.md` while this artifact is `needs_work` or `error`
- Asking the user to paste `finalize.md` after a green `i run` (you must run Phase A yourself)

## Chat commands

| Command | Do this |
| --- | --- |
| (user ran Typecheck / pasted artifact) | Read `latest.json` and follow **What you do**. |
| `i run` | Read artifact. On `pass`/`empty` + Tests green → **run `finalize.md` Phase A now** → tell them when they can run the **Finalize** script. |
| `try again` | After they re-ran Typecheck: read the new `latest.json`. |
| `next prompt` / `finalize` | Only when this artifact is `pass`/`empty`. Then `~/git/televisao/prompts/finalize.md`. |
