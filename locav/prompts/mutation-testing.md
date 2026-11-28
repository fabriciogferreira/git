# Mutation testing (personal)

After `coverage-testing.md` when `LocavApi` changed. Skip if no backend.

**Do not** `@` ledgers. Optional short rows in `~/.local/share/project-card-manager/ledgers/locav/mutation-ledger.md` on close. Prefer chat + `sha:`.

Tooling fail → stop — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`.

## Scope

Local diff `*Test.php` under `LocavApi` only (dirty + `base...HEAD` / merge-parent / `--grep=<CODE>`). Never `--everything`. In-scope mutants = diff hunks. Done = `100%` or `equivalent` (+ why). No CI / no commit `mutates()`. Drift PHPUnit→Pest only for files this card edits.

## Flow

1. List remaining changed tests not done in the ledger (or missing `sha:`).
2. Default: drain with `correct mutations` (parallel sandboxes + subagents per `ORCHESTRATION` if present). `next mutation` = one file.
3. Per file: baseline → `pest --mutate --covered-only --class=…` → kill or mark equivalent → stamp `sha:` via `~/git/bin/workvm-ledger-sha.sh`.
4. When clean (or user skips): next `pest-parallel.md` then `pre-qa.md`. Colleague: leave QA/CR until stack finishes.

## Forbidden

Whole-tree walks; production-only changes for mutation; PRs whose purpose is mutation; jumping to pre-qa while remaining API tests lack a done row (unless user skips).
