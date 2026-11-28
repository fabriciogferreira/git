# Televisão Workflow Policy — Host-card & env

Load for host-card, e2e runner notes, language/formatting.

Index: `~/git/televisao/prompts/workflow-policy.md`

## Host card environment

Cards run as **host units** on jarvis . Contract: `~/git/host-cards-no-vm.md`. CLI: `~/git/bin/workvm-host-card`.

**Ensure (start or resume — multi-day):** at the beginning of `implementation.md`, `correction.md`, `pest-parallel.md`, `colleague-review.md`, and `production-review.md`, **before** git checkout, board moves that need a local stack, or heavy review work:

```bash
~/git/bin/workvm-host-card ensure --project televisao --code '{{ code }}'
```

- **Shell permissions (required):** call `ensure` / `destroy` **on the first attempt** with unrestricted agent shell — `required_permissions: ["all"]`. Never probe them in the default sandbox “to see if it works”.
  - **Sandbox symptom cluster** (sandbox only — **not** a broken jarvis host): `PermissionError` / `Permission denied` writing `~/.cursor/mcp.json`; `github.com` DNS timeout / `could not read Username for 'https://github.com'`; missing `/var/run/docker.sock`; empty stub `resolv.conf`; or `gh` “token invalid” **only in that agent shell**. The same ensure succeeds with `all` when the host is fine.
  - **Silent sandbox after `all`:** if the Shell footer still says SANDBOXING despite `required_permissions: ["all"]`, use the bridge: `agent-ensure` for compose/MCP; `agent-docker --project televisao --code … --container backend -- php artisan test …` for Pest/`docker exec` on the card container (sock still hidden after ensure; bridge auto-sets `DB_DATABASE` from `meta.testing_database` for Pest). Install once: `install-agent-bridge`. Do **not** ask chmod/DNS/`gh auth`.
  - If Auto-review **blocks** the unrestricted shell: retry the **exact same** command via the approval card (`request_smart_mode_approval` / ask the user to approve **that** shell). Do **not** ask them to chmod, fix DNS, `gh auth login`, or paste ensure in a terminal unless `all` already ran and still failed for a real host reason.
  - Do **not** stop the prompt declaring tooling/host broken while only the sandboxed shell failed.
- First day → creates state, `port_base`, `~/git/televisao/<id>.code-workspace`, opens Cursor, and brings up **compose slim** (`televisao/sandbox/host-card-ensure.sh`) using clones under `~/git/televisao`.
- **Hollow clone:** if `televisao-api` (or front) lost tracked files while on a non-`preview` branch, pull is skipped and Docker used to fail on `COPY composer.json`. Ensure now restores tracked files from `HEAD` (`workvm_ensure_repo_tracked_files` / `workvm_host_card_heal_clone_trees`) before build — it does **not** force-checkout `preview` (preserves WIP branch).
- Later day / re-paste → **resume** the same id (compose up again; do not destroy).
- Report `id`, `port_base`, URLs, and `workspace` in chat. Prefer that workspace window for the card.
- Exclusive jobs still use `~/git/bin/workvm-sandbox --project televisao`. If the hook or CLI fails after an unrestricted re-run, stop (prompt-health).

**Destroy (only when the card is finished):**

```bash
~/git/bin/workvm-host-card destroy --project televisao --code '{{ code }}'
```

**After destroy succeeds — stop the project’s main compose** (`COMPOSE_DIR` = `~/git/televisao/televisao-api`) **and** any `E2E_COMPOSE_DIRS` from `televisao/project.conf` that are up:

```bash
docker compose -f ~/git/televisao/televisao-api/docker-compose.yml down
# if present / running:
docker compose -f ~/git/televisao/televisao-front-e2e/docker-compose.yml down
docker compose -f ~/git/televisao/televisao-meet-front-e2e/docker-compose.yml down
```

`destroy` removes **this card’s** host-card slim stack. It does **not** stop a project compose left running under `televisao-api` (or the Playwright e2e compose dirs). The agent **must** run those `down`s on finalize/`finish card` / production-review `done` teardown. Do **not** tear down `hc-televisao-data` / other cards’ stacks while they may still be in use.

Run destroy when the card moved to logical `done` after user confirmation (typical: production-review Pass + yes), **after** the move succeeds; or when the user sends `finish card`. Do **not** destroy at the end of an implementation/correction/colleague-review paste or when closing the chat for the day.

## Running Playwright

E2E lives in the meta-repo, not in the company clones. `televisao-front` uses `~/git/televisao/televisao-front-e2e` (`http://localhost:3000`). `televisao-meet-front` uses `~/git/televisao/televisao-meet-front-e2e` (`http://localhost:3001`). The API stack must already be up (`~/git/televisao/televisao-api`, `docker compose up -d`). Do not run Playwright inside a company front image. Specs stay in those directories; they do not ship on the company branch.

These suites are **private** (owner-only host tooling). Agents may add/run/commit them on meta-repo `main` and mention results **only in Cursor chat**. Do **not** cite `televisao-*-e2e`, Playwright meta paths, or “e2e coverage in the meta-repo” in card content, Caderno/notebook, company repos, or PR titles/bodies. Locav may cite Cypress because it ships inside `locav-front`; Televisão may not. Verification text may say the behavior was checked locally without naming the private suite.

```bash
cd ~/git/televisao/televisao-front-e2e
./run.sh
./run.sh tests/auth.smoke.spec.ts
```

```bash
cd ~/git/televisao/televisao-meet-front-e2e
./run.sh
```

`./run.sh` execs into `televisao-front-e2e` or `televisao-meet-front-e2e`. If that container is down, `docker compose up -d` in the same directory. If the command fails, stop and report (prompt-health rules).

## Language

- UI copy, user-facing product content, and card notes are Brazilian Portuguese.
- Commit messages and pull request titles are English.
- Pull request bodies follow **Pull request body** above.

## Formatting

- During implementation, do not run Pint unless the user explicitly asks for it or the task is the pre-QA workflow.
- During pre-QA, run Pint for affected `televisao-api` PHP changes (`docker exec televisao-backend`). If Pint changes files, isolate those formatting-only changes in a dedicated commit; do not create an empty formatting commit.

## Scribe (API docs)

`televisao-api` uses Knuckles Scribe (`config/scribe.php`, `php artisan scribe:generate`). Same idea as the dedicated Pint commit: reviewers should not have to read generated blobs mixed into feature commits.

- When a card changes API inputs/outputs (routes, FormRequests, resources, status codes, or Scribe annotations), update the **source** docs (controller `@group` / `@response` / `@*Param`, FormRequest `queryParameters()` / `bodyParameters()`), then regenerate with:

```bash
docker exec -w /srv televisao-backend php artisan scribe:generate --force -n
```

  On a host-card stack, use that card’s backend container the same way (e.g. `hc-televisao-<slug>-backend-1`).

- Generated artifacts that land in git (typically `.scribe/`, `resources/views/scribe/`, `public/vendor/scribe/`) go in a **dedicated commit** that contains only Scribe output. Do not create an empty Scribe commit. Do not mix those paths with feature, test, or Pint commits.
- Annotations and FormRequest parameter helpers stay with the functional/docs-source commit; only the regenerate output is isolated.
- Colleague review: do **not** fail or nitpick the contents of those generated paths when they sit in that dedicated commit. Review the source annotations and the live contract instead. Missing regenerate / missing dedicated commit when the API contract changed is a defect.
- Do not invent OpenAPI/Blade/YAML by hand as a substitute for `scribe:generate`.
