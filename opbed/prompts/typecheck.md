# Typecheck (Opbed)

Type gate after **Tests** and before **Finalize**. PHPStan + Type Coverage `--min=100` on touched `opbed-backend` PHP; `tsc --noEmit` on touched `opbed-frontend`.

**You do not run the checker.** The user runs manager **Typecheck**.

```
~/.local/share/project-card-manager/typecheck/opbed/opbed/latest.json
```

## What you do

1. Open `latest.json`.
2. `pass` or `empty`:
   - If the user sent **`i run`** and Tests is also `pass`/`empty`: continue into `finalize.md` Phase A now. Do not ask them to paste `finalize.md`.
   - Otherwise report green and say next is Finalize (`i run` chains).
3. `needs_work` → fix `in_changeset` findings. Do not run PHPStan / tsc / Type Coverage. User re-runs **Typecheck**.
4. `error` → environment. Do not edit code.

## Chat commands

| Command | Do this |
| --- | --- |
| `i run` | Read artifact. Green + Tests green → `finalize.md` Phase A. |
| `try again` | Re-read after a new Typecheck run. |
