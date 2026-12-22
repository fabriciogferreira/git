# Televisão Workflow Policy — Frontend & E2E testing

Load when writing or reviewing fronts (`televisao-front`, `televisao-meet-front`)
or private front tests (`televisao-*-e2e`).

Index: `~/git/televisao/prompts/workflow-policy.md`  
Suite READMEs live in the private clones.

**Personal / private tests never go into a company remote as a second suite.**
Company `televisao-front` already has `bun test` (CI). Keep product regressions
there when the card edits that repo. Personal Vitest + Playwright live in the
private clones (folder names stay `televisao-front-e2e` /
`televisao-meet-front-e2e`). Canonical GitHub repos:
**`fabriciogferreira/televisao-front-tests`** and
**`fabriciogferreira/televisao-meet-front-tests`** — see `private-test-repos.md`.

## Layers (use the lowest that catches the risk)

```text
        /\
       /  \     E2E Playwright                         televisao-*-e2e/tests
      /----\
     /      \   Component (React + Testing Library)    televisao-*-e2e/unit
    /--------\
   /          \ Unit (pure fn / mappers / payload)     company bun test
  /------------\                                       or private unit/
 / biome       \  bunx biome check                     company fronts (manager)
+ Pest on televisao-api for domain rules (prefer over e2e)
```

| Layer | Owns | Where / libs | Gate |
| --- | --- | --- | --- |
| Static | Lint | Company fronts `bunx biome check .` | Blocks (manager Tests) |
| Product unit | Existing `bun:test` files | Company `televisao-front` (`bun test` in CI) | GitHub Actions on the product PR |
| Private unit | Pure logic / component | Private Vitest `unit/**` importing front **sources** | Manager **Tests** / **Test Changed** |
| E2E | Browser path | Playwright in `televisao-*-e2e` | Manager Tests when the matching front changed |
| API | Domain, permissions | Pest (`televisao-api`) | Coverage/mutation when backend changes |

Do **not** add Vitest/Playwright personal suites to the company fronts.

## Decision tree

1. Domain / permission / persistence? → **Pest**.
2. Pure transform already covered by company `bun test`? → extend that file in the company repo when the card edits it.
3. Pure transform or component interaction that should stay personal? → **unit/** in the matching private suite.
4. Auth + network + browser? → **Playwright**.
5. Polish only? → Playwright smoke or skip.

## Manager Tests

`lib/tests/run.py` → `run_e2e_tv`:

| Mode | Vitest | Playwright |
| --- | --- | --- |
| **Tests** (full) | always when the suite runs (front and/or suite changed) | full |
| **Test Changed** | if `unit/` (or suite `package.json`) changed, or the matching front changed | only changed `*.spec.ts` |

Logs: `televisao-*-e2e-unit.log` + `televisao-*-e2e.log`. Either failing → repo `fail`.

## Commands (local)

Host-card unit/component tests run in Docker (`node:22` + npm), the same path
manager **Tests** uses. Do **not** run `yarn`, `npm`, or `vitest` on the host,
and do **not** `docker exec` the Playwright container for `unit/`.

```bash
# Host-card private Vitest (agent + local)
bin/workvm-host-card-front-unit --project televisao --code '{{ code }}'
bin/workvm-host-card-front-unit --project televisao --code '{{ code }}' --suite meet
bin/workvm-host-card-front-unit --project televisao --code '{{ code }}' -- unit/utils/formatLocalDateTime.test.ts

# Playwright (compose service televisao-front-e2e). Keep E2E_WORKERS default 12.
docker exec -u pwuser hc-televisao-<code>-televisao-front-e2e-1 npx playwright test --project=chromium [specs]
```

On the host-card the wrapper mounts the company front at `/fronts`.
