# Locav Workflow Policy — Host-card & env

Load for host-card, e2e runner notes, language/formatting.

Index: `~/git/locav/prompts/workflow-policy.md`

## Host card environment

Cards run as **host units** on jarvis . Contract: `~/git/host-cards-no-vm.md`. CLI: `~/git/bin/workvm-host-card`.

**Ensure (start or resume — multi-day):** at the beginning of `implementation.md`, `correction.md`, `pest-parallel.md`, `colleague-review.md`, and `production-review.md`, **before** git checkout, board moves that need a local stack, or heavy review work:

```bash
~/git/bin/workvm-host-card ensure --project locav --code '{{ code }}'
```

- **Shell permissions (required):** call `ensure` / `destroy` **on the first attempt** with unrestricted agent shell — `required_permissions: ["all"]`. Never probe them in the default sandbox “to see if it works”.
  - **Sandbox symptom cluster** (sandbox only — **not** a broken jarvis host): `PermissionError` / `Permission denied` writing `~/.cursor/mcp.json`; `github.com` DNS timeout / `could not read Username for 'https://github.com'`; missing `/var/run/docker.sock`; empty stub `resolv.conf`; or `gh` “token invalid” **only in that agent shell**. The same ensure succeeds with `all` when the host is fine.
  - **Silent sandbox after `all`:** if the Shell footer still says SANDBOXING despite `required_permissions: ["all"]`, use the bridge: `agent-ensure` for compose/MCP; `agent-docker --project locav --code … --container <service> -- <cmd>` for card-scoped `docker exec` when sock stays hidden. Install once: `install-agent-bridge`. Do **not** ask chmod/DNS/`gh auth`.
  - If Auto-review **blocks** the unrestricted shell: retry the **exact same** command via the approval card (`request_smart_mode_approval` / ask the user to approve **that** shell). Do **not** ask them to chmod, fix DNS, `gh auth login`, or paste ensure in a terminal unless `all` already ran and still failed for a real host reason.
  - Do **not** stop the prompt declaring tooling/host broken while only the sandboxed shell failed.
- First day → creates state, `port_base`, and `~/git/locav/<id>.code-workspace` (opens Cursor when a graphical session exists).
- Later day / re-paste → **resume** the same id (do not destroy; do not recreate from scratch).
- Report `id`, `port_base`, URLs, and `workspace` in chat. Prefer that workspace window for the card.
- Shared PostgreSQL/Redis (`hc-locav-data`) sobe no `ensure` via `locav/sandbox/host-card-ensure.sh`. App compose namespaced (Sail → card) ainda TBD — browser/API do card continuam no Sail do clone até isso. Sandboxes: `workvm-sandbox --project locav`. If the CLI fails after an unrestricted re-run, stop (prompt-health).

**Destroy (only when the card is finished):**

```bash
~/git/bin/workvm-host-card destroy --project locav --code '{{ code }}'
```

**After destroy succeeds — stop the project’s main compose** (Sail / `COMPOSE_DIR` = `~/git/locav/LocavApi`):

```bash
docker compose -f ~/git/locav/LocavApi/docker-compose.yml down
```

Locav host-card ensure is **shared-data-only** (`hc-locav-data`). `destroy` drops the card DBs and card state; it does **not** stop `locav-backend` / `locav-frontend` / `locav-pgsql` / … (compose project `locavapi`). The agent **must** run that `docker compose down` on finalize/`finish card` / production-review `done` teardown. Do **not** tear down `locav-hc-*` / `hc-locav-data` while other Locav cards or sandboxes may still need them.

Run destroy when the card moved to logical `done` after user confirmation (typical: production-review Pass + yes), **after** the move succeeds; or when the user sends `finish card`. Do **not** destroy at the end of an implementation/correction/colleague-review paste or when closing the chat for the day.

## Running Cypress

Cypress lives **inside** `locav-front` on the company branch. Locav is the EnterScience exception: agents **may** cite Cypress specs, coverage, and paths in company repos, pull requests, card content, and Caderno. (Olie/Televisão Playwright suites are private meta-repo tooling and must not be cited the same way.)

Do not run Cypress inside `locav-frontend`. That image is Alpine (musl). The Cypress binary is glibc. `apk add xvfb` installs, then the smoke test still exits with `premature close` and `Error relocating ... __memcpy_chk`. More Alpine packages do not fix that.

The dev server stays in `locav-frontend` (`http://localhost:3000`). Run Cypress on the host, from `~/git/locav/locav-front`, with the Node binary. The graphical session already has `DISPLAY`. Do not add `package-lock.json`.

```bash
cd ~/git/locav/locav-front
node node_modules/cypress/bin/cypress install
node node_modules/cypress/bin/cypress run
```

`cypress install` extracts the binary into `~/.cache/Cypress` and needs `unzip` on `PATH`. If `unzip` is missing, install it and run `cypress install` again. This VM is Arch: `sudo pacman -S --needed --noconfirm unzip`. A missing `unzip` leaves the cache without `Cypress/Cypress` and the next run reports `No version of Cypress is installed`.

If `node_modules/cypress` is missing, `docker exec locav-frontend bun install` first, then run the host commands again. If the host command fails for another reason, stop and report (prompt-health rules).

## Language

- UI copy, user-facing product content, and card notes are Brazilian Portuguese.
- Commit messages and pull request titles are English.
- Pull request bodies follow **Pull request body** above.

## Formatting

- During implementation, do not run PHP CS Fixer unless the user explicitly asks for it or the task is the pre-QA workflow.
- During pre-QA, run PHP CS Fixer for affected `LocavApi` PHP changes. If PHP CS Fixer changes files, isolate those formatting-only changes in a dedicated commit; do not create an empty formatting commit.
