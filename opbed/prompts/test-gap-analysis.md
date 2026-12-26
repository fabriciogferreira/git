# Test gap analysis (Opbed)

Compare `{{ feature }}` with the tests already written for this change set — Pest on `opbed-backend`, Vitest and Playwright on `opbed-frontend`.

**You do not collect the seed.** The user runs **Gap** in the manager (`actions/gap.sh` → `bin/workvm-host-card-gap`). Opbed has no cards and no Card Spec. You only **read** the artifact and report one of two exits.

Contract: `~/git/lib/gap/ARTIFACT.md`. Shared rules: `~/git/opbed/prompts/workflow-policy.md`.

This prompt has **exactly two exits**:

1. **No tests to add** — every `{{ feature }}` use case already has automated coverage in the change set, in the right repo/layer.
2. **Tests to add** — a list of missing tests, each with a **title**, a **description**, and the **repo/layer** (Pest / Vitest / Playwright).

Do **not** invent a third exit. Do **not** implement the missing tests in this paste unless the user explicitly asks (`add`). Do not run mutation / coverage here.

## What the user does

1. Manager → **Gap** on the Opbed host-card (context auto-selects `opbed`).
2. Script writes change-set tests from `opbed-backend` and `opbed-frontend`.
3. User pastes the path to `latest.json` / `latest.md` (or asks you to open it).

Default paths:

```
~/.local/share/project-card-manager/gap/opbed/opbed/latest.json
opbed/gap-seed.md
```

## What you do

1. Open `latest.json` (or `gap-seed.md` / the path the user gave).
2. If `status` is `error` → **stop**; tell the user to Open Opbed then re-run **Gap**.
3. If `status` is `empty` → report **No tests to add** / skipped (no product or test repo in the change-set). Stop.
4. If `status` is `ready`:
   - Read `requirements` (`{{ feature }}` is the source of truth; the seed excerpt only says there is no Card Spec).
   - Skim `repos[]` and `tests[]` (`repo` + path + `kind` + titles). Optionally open those files under each test `root`.
   - A use case is covered only when the matching layer has a change-set test. Pest does **not** cover a UI risk, and a Playwright spec does **not** replace Pest for API/domain behavior.
   - Exit with **No tests to add** or **Tests to add** (title + description + repo/layer each).
5. Do **not** re-derive the change-set when `tests[]` / `repos[]` are already in the artifact (unless the user says the seed is stale — then ask them to re-run **Gap**).

## Chat commands (this prompt)

| Command | Meaning |
| --- | --- |
| (user ran Gap / pasted artifact) | Read seed and report one exit. |
| `add` | After **Tests to add**: implement every listed missing test. Then recommend `try again`. |
| `try again` | After `add` or a new Gap run: read the new seed / re-judge. |
| `i run` / `next prompt` | After **No tests to add**: Coverage when backend `app/` changed; otherwise manager **Tests**. |

If tooling fails: stop, report, offer `resolva` / `documente` / `resolva permanentemente`.

## Outcome

1. **No tests to add** — Say so. Recommend the next gate.
2. **Tests to add** — List title + description. User may `add` then `try again`.
