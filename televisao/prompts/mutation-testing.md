# Mutation testing (personal)

After `coverage-testing.md` when `televisao-api` changed. Skip if no backend / Pest mutate missing (stop/report — do not invent install).

**Do not** `@` ledgers. Optional short rows in `~/.local/share/project-card-manager/ledgers/televisao/mutation-ledger.md` on close; stub at `mutation-ledger.md`.

Tooling fail → stop — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`.

## Scope

Local diff `*Test.php` only. Never `--everything`. In-scope = diff hunks. Done = `100%` / `equivalent`. No CI; no commit `mutates()`.

## Flow

1. Remaining tests vs ledger/`sha:`.
2. `correct mutations` drain (or `next mutation` one file) via sandbox when available.
3. Baseline → mutate → kill/equivalent → stamp `sha:` (`workvm-ledger-sha.sh`).
4. Next: `pest-parallel.md` → `pre-qa.md` (or colleague outcome). Refuse `next prompt` to pre-qa while remaining API tests incomplete (unless skip).
