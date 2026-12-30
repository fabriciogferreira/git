# Mutation testing (Opbed)

Use when the change-set for `{{ feature }}` modified `~/git/opbed/opbed-backend`.

Mutation is **mandatory** after coverage. Skip **only** when the user explicitly says `skip mutation` — never auto-skip.

**You do not measure.** The user runs manager **Mutation**. Exclusive work still uses:

```bash
~/git/bin/workvm-sandbox create --name <id> --project opbed --profile mutation --from-commit <tip>
~/git/bin/workvm-sandbox job run <id> --service backend -- <command>
```

Do **not** `docker exec` the Card/host backend for mutate. See `~/git/opbed/sandbox/ORCHESTRATION.md` and `~/git/opbed/prompts/workflow-policy.md`.

## Entry

- **Default:** `correct mutations` — drain every remaining changed `*Test.php` in this turn (warm pool + one Task per in-flight file).
- **`next mutation`:** one file only when the user asks.

## Ledger

`~/git/opbed/prompts/mutation-ledger.md`. Done = `100%` or `equivalent` for **in-scope** mutations. Stamp `sha:` via `~/git/bin/workvm-ledger-sha.sh` when closing.

## Change-set

1. List dirty + `main...HEAD` under `opbed-backend`.
2. Keep `*Test.php`; skip done rows with matching `sha:`.
3. Per test, `--class` only FQCNs that test exercises (prefer imports ∩ change-set pool). One `--class` per mutate run.
4. In-scope lines = diff hunks of those classes.

## Warm pool

`N = min(remaining, 4)` (or `2` if RAM tight). Create shortfall with `--from-commit`. Reuse slots; destroy pool when drain ends. Parent writes the ledger; subagents must not.

## Prepare / mutate

```bash
~/git/bin/workvm-sandbox job run <id> --service backend -- \
  php artisan test --compact <test-path>

~/git/bin/workvm-sandbox job run <id> --service backend -- \
  php -d memory_limit=2G vendor/bin/pest --mutate --covered-only --min=100 \
  --ignore-min-score-on-zero-mutations --parallel \
  '--class=App\Services\Example\ExampleService' \
  <test-path>
```

Quoting: prefer `'--class=App\Services\Foo'` (single backslashes inside single quotes).

Baseline flake (DB lock / one-off crash): retry once on the same slot. Stable red assertions → stop; do not mutate.

## Close

Score **in-scope** only. Kill killables by tightening tests (not production). Remaining behavior-preserving → `equivalent` + mutation id. Prefer ≤1 re-mutate per `--class` after real assert changes.

When a mutant is behavior-preserving, write the ledger row in the card workspace and upsert it. Do not `Path.write` the XDG ledger:

```bash
~/git/bin/workvm-host-card-agent-host --project opbed --code opbed -- \
  ledger-upsert --project opbed --kind mutation --rows-file <path-in-workspace>
```

When the change-set mutation stack is done → manager **Tests**, then `tests-parallel.md`.

On explicit `skip mutation` → record skip in `mutation-ledger.md`, then manager **Tests**.

### Chat commands

| Command | Do this |
| --- | --- |
| `correct mutations` / `next mutation` | Continue the drain. |
| `skip mutation` | Record skip in the ledger, then manager **Tests**. |
| `try again` | Retry the blocked mutate / prepare step. |
