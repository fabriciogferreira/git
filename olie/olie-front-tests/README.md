# olie-front-tests

Private front test suite for Olie (meta `git` repo — **not** `olie-fronts`).

| Layer | Command | Notes |
| --- | --- | --- |
| E2E `@essential` / `@ux` | `./run.sh` / `npm run test:essential` | Playwright against Traefik |
| Unit / component | host-card: `bin/workvm-host-card-front-unit` (Docker `node:22` + npm). Suite script: `npm run test:unit` | Vitest; imports **sources** from `olie-fronts` |
| E2E JS coverage | `./run-coverage.sh` | `test-results/coverage/latest.json` |

Manager **Tests** / **Test Changed** run Vitest + Playwright via `lib/tests/run.py`
(`run_e2e` → `olie-front-tests-unit.log` + `olie-e2e.log`).

Policy: `~/git/olie/prompts/workflow-policy/frontend-testing.md`

Formerly named `olie-e2e`. Docker service/container may still be labeled `e2e` / `olie-e2e`.

## Unit / component (Vitest)

Needs a local `olie-fronts` clone (host-card: `worktree/olie-fronts`).

```bash
# Host-card: Docker + npm (host has no Yarn; do not exec front-management/olie-e2e)
# from the card worktree/git:
bin/workvm-host-card-front-unit --project olie --code DOP-XXXX
bin/workvm-host-card-front-unit --project olie --code DOP-XXXX -- unit/path.test.ts

# Inside that container the suite still runs:
#   npm run test:unit
# OLIE_FRONTS_ROOT is set to /fronts (worktree olie-fronts).
```

Tests live under `unit/` — never commit Vitest/Playwright personal suites into the company fronts repo.

## E2E (Playwright)

```bash
cd .. && docker compose up -d   # stack includes this suite’s container
./run.sh
E2E_SUITE=essential ./run.sh
E2E_SUITE=ux ./run.sh
```

Auth smoke: `tests/auth.smoke.spec.ts`. Feature specs: `tests/features/*.spec.ts` (no card CODE in the filename).

## Tiers

| Tag | Meaning |
| --- | --- |
| `@essential` | Critical path — should stay green before ship |
| `@ux` | Layout/contrast/scroll — soft pack |

```ts
test.describe('save funnel', { tag: '@essential' }, () => { /* … */ })
```
