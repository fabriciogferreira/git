# I finished (Opbed)

Start the ship funnel for the current change-set. Opbed has **no cards** and **no prompt triggers**: any dirty or unpushed change in `opbed-backend`, `opbed-frontend`, or this workspace meta `git/` is enough.

Shared rules: `~/git/opbed/prompts/workflow-policy.md`.

The user saying **`i finished`** is the trigger. Do **not** wait for a card stage or a pasted prompt file.

## Chain

```
Gap → Coverage → Mutation → Tests → Typecheck → Finalize
```

Skip Coverage when `opbed-backend` `app/**/*.php` is unchanged. Skip Mutation when `opbed-backend` is unchanged. Never auto-skip Mutation otherwise — wait for explicit `skip mutation`.

You **do not measure**. The user runs each manager item. You read the artifact on `i run`.

## What you do now

1. `git status` / unpushed commits in `opbed-backend`, `opbed-frontend`, and workspace `git/`. If every tree is clean and pushed, say the funnel is not needed. Stop.
2. Tell the user to run manager **Gap**, then send `i run`.
3. After Gap **No tests to add**:
   - backend `app/` changed → **Coverage**, then **Mutation**
   - else → **Tests**
4. After Mutation (or skip) → **Tests** → **Typecheck** → `finalize.md` Phase A (write `opbed/finalize-commits.json`) → user runs manager **Finalize**.

If Gap reports **Tests to add**, wait for `add` / `try again`. Do not jump ahead.

## Chat commands

| Command | Do this |
| --- | --- |
| `i finished` | Start this prompt. |
| `i run` | Read the artifact of the gate the user just ran; continue the chain. |
| `try again` | Re-read the current gate. |
| `add` | Implement Gap **Tests to add**. |
