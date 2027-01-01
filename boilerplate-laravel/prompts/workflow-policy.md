# Workflow policy (boilerplate-laravel)

Personal WorkVM rules for boilerplate-laravel. English for prompt bodies; ledger notes may be short facts.

boilerplate-laravel has **no cards**, **no colleague review**, and **no pull requests**. Work on `main`. Every push to `main` deploys (GitHub Actions `deploy.yml`).

## Feature context

Prompts take `{{ feature }}`: a short description of what to build, fix, or verify (pasted by the user). There is no card code or Olie funnel.

## Repos

| Clone | Role |
| --- | --- |
| `~/git/boilerplate-laravel/boilerplate-laravel` | Laravel app (Artisan/Pest inside Docker `workspace`) |

## Tool preference

Shell with `required_permissions: ["all"]` for Docker / `workvm-sandbox`. Prefer project conventions in each clone’s `AGENTS.md` / `.ai/rules`.

## Sandbox (mutation / coverage only)

Exclusive Pest mutate/coverage must use:

```bash
~/git/bin/workvm-sandbox --project boilerplate-laravel …
```

Do **not** `docker exec hc-boilerplate-laravel-*-backend-1` for mutate/coverage. Contract: `~/git/boilerplate-laravel/sandbox/ORCHESTRATION.md`.

Day-to-day `php artisan test`, PHPStan, and PHP CS Fixer run on the normal local compose (`docker compose exec workspace …` or the running host-card `workspace` if that is the active stack). Pest runs pass `-e XDEBUG_MODE=off` and `-e APP_ENV=testing`.

## Pest TIA (local)

Owned clone: `tests/Pest.php` has `pest()->tia()->locally()->baselined()->filtered()` + `directory('.pest/tia')`; `/.pest/` is gitignored; workspace image includes `git`, `gh`, and PCOV. `directory('.pest/tia')` is required because Pest's default `~/.pest/tia/` lives in `/home/www` and Compose mounts only `/var/www`, so recreate would drop the graph. TIA is the local default for chat and TDD. Do not use `always()` — TIA is for local development. CI and full-suite ship gates must keep running the full suite. `.github/workflows/tia-baseline.yml` records the shared graph on `main` (artifact `pest-tia-baseline`); it is not a test CI job. Fetch needs `gh auth login` in the container. **Full-suite gates** (`pre-deploy`) pass `--ci` (full suite, no replay). Opt out once: `--no-tia`. Coverage / mutation pass `--no-tia`. Sandbox compose also sets `PEST_TIA_LOCALLY=1` as belt-and-suspenders. Reasons for each TIA setting: workspace `.ai/rules/tia.md`.

## Chat commands

| Command | Meaning |
| --- | --- |
| `next prompt` | Open and run the next recommended prompt file. |
| `try again` | Retry the current prompt / last failed check. |
| `to correct` | After production review **Fail**: implement listed fixes, then `pre-deploy`. |
| `correct mutations` / `next mutation` | Mutation drain (see `mutation-testing.md`). |
| `correct coverages` / `next coverage` | Coverage drain (see `coverage-testing.md`). |
| `resolva` / `documente` / `resolva permanentemente` | Stop-on-broken-tooling (meta-repo rule). |

## Stop on broken tooling

If Docker, sandbox, Pest, PHPStan, or CS Fixer fails unexpectedly: stop, report the error, wait for `resolva` / `documente` / `resolva permanentemente`.

## Flow (default)

1. `implementation.md` → build `{{ feature }}`
2. Optional: `coverage-testing.md` → `mutation-testing.md` when backend `app/` changed
3. `pre-deploy.md` → tests + PHPStan + PHP CS Fixer → **commit and push `main`** (deploy)
4. `production-review.md` → verify live
5. On fail → `correction.md` → `pre-deploy.md` again
