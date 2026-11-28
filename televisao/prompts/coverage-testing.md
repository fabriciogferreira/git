# Coverage testing (personal)

After gap when `televisao-api` `app/` PHP changed. Skip if none.

**Do not** `@` ledgers. Optional short rows in `~/.local/share/project-card-manager/ledgers/televisao/coverage-ledger.md` on close; stub at `coverage-ledger.md`.

Tooling fail → stop — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`.

## Gates

100% in-scope hunks; small ≤80 exec → File raw 100%; large → ≥ prev+1 pp. No production-only coverage hacks; no commit `covers()`.

## Flow

1. Change-set `app/**/*.php`.
2. `correct coverages` drain (or `next coverage`).
3. `pest --coverage` → Close → `sha:`.
4. Next: `mutation-testing.md`. Do not jump to mutation/pre-qa while incomplete (unless skip).
