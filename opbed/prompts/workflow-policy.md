# Workflow policy (Opbed)

Personal WorkVM rules for Opbed. English for prompt bodies; ledger notes may be short facts.

Opbed has **no cards**, **no colleague review**, **no pull requests**, and **no prompt triggers**. Work on `main`. Every push to `main` deploys (GitHub Actions → Coolify). Any change in `opbed-backend`, `opbed-frontend`, or workspace meta `git/` needs the ship funnel.

## Feature context

Prompts take `{{ feature }}`: a short description of what to build, fix, or verify (pasted by the user). There is no card code or Olie funnel.

The funnel itself starts when the user says **`i finished`** (`i-finished.md`). Do not wait for a card stage.

## Repos

| Clone | Role |
| --- | --- |
| `~/git/opbed/opbed-backend` | Laravel API (Artisan inside Docker `backend`) |
| `~/git/opbed/opbed-frontend` | Next.js UI |

**Host-card path:** if this chat is a host-card workspace, write meta only under the workspace **`git/`** folder and product only under workspace **`opbed-backend`** / **`opbed-frontend`**. Never write bare `~/git/...` (including `~/git/opbed/sandbox`, `~/git/lib`, `~/git/.cursor`, `~/git/HISTORICO.md`). Resolve `~/git/...` to the workspace `git/` root. Do not copy workspace edits into `~/git` after the fact. Shared rule: `host-card-meta-repo-path.mdc`.

## Tool preference

Shell with `required_permissions: ["all"]` for Docker / `workvm-sandbox`. Prefer project conventions in each clone’s `AGENTS.md` / `.ai/rules`.

## TDD

`implement.md` and `correct.md` use **TDD**: failing behavioral test first (Red), minimal production code (Green), then Refactor. Do not ship production behavior without a prior red test (except an explicit user-requested throwaway spike).

## Test layers

| Layer | Tool | Role |
| --- | --- | --- |
| Behavioral suite | manager **Tests** (Pest + Vitest + Playwright) | ship gate |
| Type Coverage | manager **Typecheck** (`pest --type-coverage --min=100`) | ship gate |
| Static analysis | manager **Typecheck** (PHPStan / `tsc`) | ship gate |
| Code coverage | manager **Coverage** via sandbox | Drain (`coverage-testing.md`) |
| Mutation | manager **Mutation** via sandbox | Drain (`mutation-testing.md`); **no auto-skip** |

Type Coverage does **not** require new tests — add missing declarations (or `@pest-ignore-type` only when justified). If typing narrows a contract → new **Red** behavioral test first.

Day-to-day TDD (`php artisan test`, Type Coverage, PHPStan) still runs on the host-card backend while implementing. The **ship** suite / type gates are the manager artifacts after `i finished`.

## Agent test workers

Chat test commands follow the same flags as the manager scripts (Olie: **Agent test workers**). Keep the manager defaults. Do not drop `--parallel` and do not pass a lower `--processes`, `--workers`, or `E2E_WORKERS` unless the user asks for serial or a flake diagnosis.

Host-card Pest (manager **Tests**):

```bash
docker exec -w /srv \
  hc-opbed-opbed-backend-1 \
  php -d memory_limit=2G artisan test --compact --parallel --processes=<min(nproc,31)>
```

- Full suite **ship** gate: `php artisan test --ci --compact --parallel --processes=<min(nproc,31)>`. Put `--ci` **before** `--parallel`. Laravel `artisan test` rejects `--ci` after `--parallel` (`The "--ci" option does not exist.`), same trap as `--tia` after `--parallel`. `--ci` skips TIA so the gate runs every test. Manager **Tests** does not inject `PEST_TIA_LOCALLY`.
- Day-to-day / chat: leave TIA on. Do not pass `PEST_TIA_LOCALLY=0`.
- One file or `--filter`: keep `--parallel` and `--processes`. Do not pass `--ci` on a path/`--filter` run.
- Do not inject `APP_ENV`, `CACHE_STORE`, or `DB_DATABASE`.
- ParaTest accepts one path. Two or more files: one `--parallel` command per file.

Frontend: `bun run test --run` and `bunx playwright test` keep the repo defaults. Manager **Tests** runs `bunx playwright install chromium` first and sets `PLAYWRIGHT_BROWSERS_PATH=/ms-playwright` so uid `HOST_UID` sees the Chromium the image built as root.

## Sandbox (mutation / coverage only)

Exclusive Pest mutate/coverage must use:

```bash
~/git/bin/workvm-sandbox --project opbed …
```

Do **not** `docker exec hc-opbed-*-backend-1` for mutate/coverage. Contract: `~/git/opbed/sandbox/ORCHESTRATION.md`.

## Pest TIA (local)

Owned clone: `tests/Pest.php` has `pest()->tia()->locally()->baselined()->filtered()` + `directory('.pest/tia')`; `/.pest/` is gitignored; backend image includes `git`, `gh`, and PCOV. `directory('.pest/tia')` is required because Pest's default `~/.pest/tia/` lives in the container home (`HOME=/` on the host-card) and disappears when the container is recreated. TIA is the local default for chat and TDD. Do not use `always()` — TIA is for local development. CI and manager **Tests** must keep running the full suite. `.github/workflows/tia-baseline.yml` records the shared graph on `main` (artifact `pest-tia-baseline`); it is not a test CI job. Fetch needs `gh auth login` in the container. Manager **Tests** full suite passes `--ci` **before** `--parallel` (full suite, no replay). Opt out once: `--no-tia` (also before `--parallel` on artisan). Coverage / mutation pass `--no-tia`. Reasons for each TIA setting: backend `.ai/rules/tia.md`.

## Mutation

Mutation is **mandatory** after coverage when backend changed. Skip **only** when the user explicitly says `skip mutation`. Never auto-skip.

## Chat commands

| Command | Meaning |
| --- | --- |
| `i finished` | Start Gap → Coverage → Mutation → Tests → Typecheck → Finalize. |
| `i run` | Read the artifact of the gate just run; continue the chain. |
| `try again` | Retry the current prompt / last failed check. |
| `to correct` | After production review **Fail**: implement listed fixes, then continue the funnel. |
| `add` | Implement Gap **Tests to add**. |
| `correct mutations` / `next mutation` | Mutation drain (see `mutation-testing.md`). |
| `correct coverages` / `next coverage` | Coverage drain (see `coverage-testing.md`). |
| `skip mutation` | Explicit only: mark mutation skipped for this change-set, then Tests. |
| `skip tests` | Explicit only: record Tests skip for the current Tests `measured_at`, then Typecheck / Finalize. Do not mark Tests `pass`. |
| `resolva` / `documente` / `resolva permanentemente` | Stop-on-broken-tooling (meta-repo rule). |

Manager **Prepare** is not used (no cards).

## Stop on broken tooling

If Docker, sandbox, Pest, Type Coverage, PHPStan, or CS Fixer fails unexpectedly: stop, report the error, wait for `resolva` / `documente` / `resolva permanentemente`.

## Flow (default)

1. `implement.md` / `correct.md` → TDD for `{{ feature }}`
2. User: **`i finished`**
3. Manager **Gap** → `test-gap-analysis.md`
4. When backend `app/` changed → **Coverage** → **Mutation**
5. Manager **Tests** → **Typecheck**
6. `finalize.md` Phase A → manager **Finalize** commits and pushes `main`
7. `production-review.md` → verify live
8. On fail → `correct.md` → `i finished` again
