# Televisão Workflow Policy — Host-card & env

Load for host-card, private Playwright, Scribe, language/formatting.

Index: `~/git/televisao/prompts/workflow-policy.md`

## Host card environment

CLI: `~/git/bin/workvm-host-card`. Contract: `~/git/host-cards-no-vm.md`.

```bash
~/git/bin/workvm-host-card ensure --project televisao --code '{{ code }}'
~/git/bin/workvm-host-card open --project televisao --code '{{ code }}'   # ensure + focus workspace
```

**Open** (user / manager) already runs **ensure**. Paste prompts assume the card window is open — do **not** re-`ensure` each paste. Resume same id across days.

**MCP `npx` (shadcn plugin):** Cursor sobe o plugin com `npx`. Sem Node ativo no mise o shim falha e o servidor fica `disconnected`. Open/ensure chama `bin/workvm-ensure-mise-node.sh`, que faz `mise use -g` da versão já instalada — `install` sozinho não ativa o shim.

**Per-card clones:** Open/ensure clones `televisao-api`, `televisao-front`, `televisao-meet-front`, and `televisao-meet-core` into this card’s `worktree/` (`git clone --local` from `~/git/televisao/…`). Compose mounts those clones. A card clone whose branches do not contain the card code checks out `preview` on Open/ensure and again before Tests, Typecheck, and Finalize. Dirty work is stashed first. A clone that already has the card branch stays on that branch. Login clones under `~/git/televisao/` stay the base.

**Card branch tip after author rebase:** ensure’s `workvm_host_card_checkout_card_branch` aligns each product clone to `origin/<card-branch>` when that remote tip exists (not a no-op “already on branch”). Colleague review must not read a stale local tip (`ahead`/`behind` vs origin) — re-**Open**/ensure or `workvm-host-card-git checkout -B <branch> origin/<branch>`. No need to bounce via `develop` + delete the local branch.

**Shell:** first call with `required_permissions: ["all"]`. Sandbox symptoms (incl. **`gh` token invalid / Forbidden while the user terminal’s `gh` works** — sandbox cannot read the OS keyring) → retry `all` → `request_smart_mode_approval` → `agent-ensure` / `agent-docker` / **`agent-host`** (`ledger-upsert`). Not “host broken”; do **not** ask `gh auth login` for that keyring false negative. Real host missing `docker` group → `usermod` + re-login (`host-setup.md`).

**Pest / artisan on the card:** PHP service is compose **`backend`** (`hc-televisao-<slug>-backend-1`), workdir **`/srv`**. Prefer:

```bash
~/git/bin/workvm-host-card agent-docker --project televisao --code '{{ code }}' --container backend --workdir /srv -- \
  php artisan test --compact --parallel --processes=31
```

Bridge injects `DB_DATABASE=<meta.testing_database>` for Pest. Televisão Pest reads `CACHE_STORE` and `QUEUE_CONNECTION` from `.env.testing` (`APP_ENV=testing`); manager/`docker exec` must not override those keys. Cap processes at **31** (`WORKVM_HOST_CARD_PEST_PROCESSES`). Do **not** pass `--ci` to artisan.

**Manager Tests / Typecheck:** outside Cursor (systemd). Agent only reads `latest.json`. Televisão e2e defaults to `E2E_WORKERS=12` — override with `E2E_WORKERS` / `WORKVM_TV_E2E_WORKERS`. Mutation: `min(nproc-1, 22)` (sandbox mem **15g**). Coverage: `nproc-1`, sem teto. Pest: `min(nproc, 31)`. Chat verification keeps those defaults — do not lower `--processes`, `--workers`, or `E2E_WORKERS` unless the user asks for serial or to diagnose a flake. Host-card runners are **per card** (`hc-<id>-televisao-front-e2e-1` / `…-meet-front-e2e-1` via `compose.e2e-host.yml`); close/stop of the card tears them down with the stack. The fixed names `televisao-front-e2e` / `televisao-meet-front-e2e` are login/`project-start` only.

**Paths:** edit meta under workspace `git/` only. Product work in this card’s worktrees (workspace roots `televisao-api` / `televisao-front` / meet under `worktree/`), not the login clones `$GIT_ROOT/televisao/`. Private suites under workspace `televisao-front-e2e` / `televisao-meet-front-e2e` (card clones of `fabriciogferreira/televisao-*-tests` — never bare `~/git/televisao/…-e2e` outside workspace). Generated `.code-workspace` lives at `$GIT_ROOT/televisao/<id>.code-workspace` (not under another card’s meta).

**Shared `televisao-api` + `.env.testing`:** the file is **tracked**. Do **not** `git update-index --skip-worktree` on it (hides dirt; Cursor/`git pull` then aborts when `preview` changes the file). Host-card Pest DB comes from compose / `phpunit` `force=true` + bridge `DB_DATABASE`, not from a local skip-worktree patch. Ensure/`workvm_pull_repo` restores HEAD and clears that bit when present.

**Teardown (automatic):** Finalize production Pass→Concluído leaves the host-card in place. Login (`project-start`) **purge-done** destroys local Concluído ≥10d with clean worktrees (`WORKVM_HOST_CARD_PURGE_DONE=0` disables). Do **not** run destroy / `finish card` from chat or the manager. Close/Stop only pause. Do not tear down `hc-televisao-data` while other cards need it.

**Proxy DNS (Caddy `workvm-host-card-proxy` on :80):** e2e and browser use `*.{public_slug}.olie.localhost`, not raw `:port_base`. `{public_slug}` is usually the card code (`tv-274`); if another project already holds that code, this newer card uses its id (`televisao-tv-274`). `dns_slug` stays the DB/redis suffix (`db_tv_274`). Mass `ERR_CONNECTION_REFUSED` on those hosts while `curl :26401` works means the shared proxy is down. Caddy `ambiguous site definition` means two cards published the same public slug. Fix: `source` `lib/host-card.sh` + `lib/host-card-proxy.sh` from workspace `git/`, then `workvm_host_card_proxy_ensure`. See `HISTORICO.md`.

**Several cards:** one ensure/workspace per CODE.

## Private E2E suites

Layers / Pest vs unit vs Playwright: `workflow-policy/frontend-testing.md`.
Suite folders stay **`televisao-front-e2e`** / **`televisao-meet-front-e2e`**.
Docker service names match those folders.

**Private GitHub repos (personal only):**
`fabriciogferreira/televisao-front-tests` and
`fabriciogferreira/televisao-meet-front-tests` — branch per card so route
migrations do not share one meta tip. Not transferred to `TelevisaoHope`.
Naming + clone: `workflow-policy/private-test-repos.md`.

Writable root: workspace folders above — never outside-workspace
`~/git/televisao/televisao-*-e2e` (permission prompts). Chat may mention results;
**never** cite the private suite / Playwright meta on card, Caderno, company
repos, or PR bodies. Manager **Finalize** commits + pushes the suite tip when
dirty (via `finalize-commits.json`); it does **not** open a company PR.

**Private Vitest on the card:** `worktree/git/bin/workvm-host-card-front-unit --project televisao --code '{{ code }}' -- [paths]` (`--suite meet` for meet-front). Docker `node:22` + `npm run test:unit`. Do **not** run `yarn`/`npm`/`vitest` on the host, and do **not** exec the Playwright container for `unit/`.

## Running Playwright (private)

Suites are the private clones (`televisao-*-e2e`). Keep `E2E_WORKERS` default **12**.

## Scribe

API contract changes: update source annotations with the feature. **Do not** run `php artisan scribe:generate` in generating prompts — manager **Finalize** runs `workvm-host-card-scribe` after Format and commits only Scribe output (`docs: regenerate Scribe`), separate from the style commit. Exclude Format and Scribe commits from evidence `A..B` when documenting product diffs.

## Language / Formatting

- UI / card notes: pt-BR. Commits / PR titles+bodies: English.
- **Generate, do not format or typecheck.** No PHP CS Fixer, Biome `--write`, PHPStan, or `tsc` in generating prompts.
- **Typecheck is manager Typecheck.** `typecheck.md` fixes artifact findings only.
- **Style and Scribe commits are manager Finalize.** Format → `style: format PHP with …`; then Scribe → `docs: regenerate Scribe`. Ask before formatting.
