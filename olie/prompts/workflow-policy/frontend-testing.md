# Olie Workflow Policy — Frontend & E2E testing

Load when writing or reviewing front (`olie-fronts`) or private front tests
(`olie/olie-front-tests`).

Index: `~/git/olie/prompts/workflow-policy.md`  
Suite README: `olie/olie-front-tests/README.md`

**Personal / private tests never go into the company `olie-fronts` repo.**  
They live in the meta suite `olie-front-tests` (renamed from `olie-e2e`).

## Layers (use the lowest that catches the risk)

```text
        /\
       /  \     E2E Playwright (@essential / @ux)   olie-front-tests/tests
      /----\
     /      \   Component (Vue + Testing Library)     olie-front-tests/unit
    /--------\
   /          \ Unit (pure fn / mappers / payload)    olie-front-tests/unit
  /------------\
 / typecheck+lint \  yarn lint / ts-check             company olie-fronts (manager)
+ Pest on api-main for domain rules (prefer over e2e)
```

| Layer | Owns | Where / libs | Gate |
| --- | --- | --- | --- |
| Static | Types, lint | Company `olie-fronts` `yarn lint` | Blocks (manager Tests) |
| Unit | Pure logic | Private Vitest `unit/**/*.test.ts` importing fronts **sources** | Manager **Tests** / **Test Changed** |
| Component | One Vue | Private Vitest + Testing Library + happy-dom (+ MSW) | Manager **Tests** / **Test Changed** |
| E2E `@essential` | Critical path | Playwright in `olie-front-tests` | Manager Tests (opt-in `E2E_SUITE`) |
| E2E `@ux` | Layout / polish | Playwright tags | Soft / opt-in |
| API | Domain, `frame_id` | Pest (`api-main`) | Coverage/mutation when backend changes |

Company `olie-fronts` may still keep a few `*.test.mjs` + `node --test` for
shared smoke; do **not** add Vitest/Playwright personal suites there.

## Decision tree

1. Domain / permission / persistence? → **Pest**.
2. Pure transform? → **unit/** in `olie-front-tests`.
3. Component interaction? → **unit/** `*.spec.ts` in `olie-front-tests`.
4. Auth + frame + network + Vue? → **E2E `@essential`**.
5. Polish only? → **E2E `@ux`** or skip.

## Manager Tests

`lib/tests/run.py` → `run_e2e`:

| Mode | Vitest | Playwright |
| --- | --- | --- |
| **Tests** (full) | always when the suite runs (fronts and/or suite changed) | full / `E2E_SUITE` |
| **Test Changed** | if `unit/` (or suite `package.json`) changed, or fronts changed | only changed `*.spec.ts` |

Logs: `olie-front-tests-unit.log` + `olie-e2e.log`. Either failing → repo `fail`.

## Commands (local)

```bash
# Company fronts (lint / existing *.test.mjs only)
cd olie-fronts && yarn lint

# Private suite (meta)
cd ~/…/olie/olie-front-tests   # host-card: workspace folder olie-front-tests
export OLIE_FRONTS_ROOT=…/olie-fronts   # if auto-detect fails
npm install
npm run test:unit
E2E_SUITE=essential ./run.sh
E2E_SUITE=ux ./run.sh
```

## E2E tiers

```ts
test.describe('save funnel', { tag: '@essential' }, () => { /* … */ })
test('sidebar contrast', { tag: '@ux' }, async ({ page }) => { /* … */ })
```

Docker service/container may still be named `olie-e2e`; the **folder** is
`olie-front-tests`.
