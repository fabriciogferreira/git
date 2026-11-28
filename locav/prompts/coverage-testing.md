# Coverage testing (personal)

After gap when `LocavApi` changed. Skip if no backend `app/` PHP.

**Do not** `@` ledgers. Optional short rows in `~/.local/share/project-card-manager/ledgers/locav/coverage-ledger.md` on close. Prefer chat + `sha:`.

Tooling fail → stop — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`.

## Gates

100% in-scope executable hunks; new/small (≤80 exec lines) → File raw 100%; large → File raw ≥ prev+1 pp (cap 100%). No production-only edits for coverage; no commit temporary `covers()`.

## Flow

1. Change-set `app/**/*.php` (same recipe as mutation).
2. Default drain: `correct coverages`; `next coverage` = one file/batch.
3. Measure with `pest --coverage` in sandbox; Close gates; stamp `sha:`.
4. When clean (or skip): next `mutation-testing.md`. Do not open mutation/pre-qa while coverage incomplete (unless user skips).
