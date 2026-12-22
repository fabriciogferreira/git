# Locav Workflow Policy — Host-card & env

Load for host-card, Cypress runner, language/formatting.

Index: `~/git/locav/prompts/workflow-policy.md`

## Host card environment

CLI: `~/git/bin/workvm-host-card`. Contract: `~/git/host-cards-no-vm.md`.

```bash
~/git/bin/workvm-host-card ensure --project locav --code '{{ code }}'
~/git/bin/workvm-host-card open --project locav --code '{{ code }}'   # ensure + focus workspace
```

**Open** (user / manager) already runs **ensure**. Paste prompts assume the card window is open — do **not** re-`ensure` each paste (token + Cursor reopen). Resume same id across days.

**MCP `npx` (shadcn plugin):** Cursor sobe o plugin com `npx`. Sem Node ativo no mise o shim falha e o servidor fica `disconnected`. Open/ensure chama `bin/workvm-ensure-mise-node.sh`, que faz `mise use -g` da versão já instalada — `install` sozinho não ativa o shim.

**Card branch tip after author rebase:** ensure’s `workvm_host_card_checkout_card_branch` aligns each product clone to `origin/<card-branch>` when that remote tip exists (not a no-op “already on branch”). Colleague review must not read a stale local tip (`ahead`/`behind` vs origin) — re-**Open**/ensure or `workvm-host-card-git checkout -B <branch> origin/<branch>`. No need to bounce via `develop` + delete the local branch.

**Per-card clones:** Open/ensure clones `LocavApi` and `locav-front` into this card’s `worktree/` (`git clone --local` from `~/git/locav/…`). The Cursor workspace and gates use those clones. Switching a branch in one card window does not move another card. `align_shared_branches` checks out the **card** clone to the card branch (PR atual no Card Spec — `media.md`/`prs.md`, ou `gh pr view` se o dump do PR falhou — senão nome com o código) or `preview` when this card has no branch. Duas branches com o mesmo código (ex. `feature/DL-102-locav-cards` e `feature/DL-102-relatorio-contabil-mensal`) não podem vencer o PR atual. After Card Spec dump, Open aligns again. Login clones under `~/git/locav/` stay the base.

**Shell:** first call with `required_permissions: ["all"]`. Sandbox symptoms (mcp.json Permission denied, fake DNS, hidden `docker.sock`, exit 75, **Permission denied on ledgers**, **`gh` token invalid / Forbidden while the user terminal’s `gh` works** — sandbox cannot read the OS keyring) → retry `all` → `request_smart_mode_approval` → `agent-ensure` / `agent-docker` / **`agent-host`** (`ledger-upsert` for Mutation/Coverage equivalents). Not “host broken”; do **not** ask `gh auth login` for that keyring false negative. Real host: sock exists, `all` unrestricted, no `docker` group → `usermod -aG docker` + re-login (`host-setup.md`).

**Pest / artisan on the card:** Locav ensure is **shared-data-only** — there is **no** `hc-<id>-app-1`. Do **not** use `agent-docker --container app` (hangs waiting for a container that never starts; bin fails fast). Do **not** fall back to login `locav-backend` (parallel `CREATE DATABASE` races on `db__test`). Run Pest via the same sandbox path as manager Tests:

```bash
~/git/bin/workvm-host-card-pest --project locav --code '{{ code }}' -- \
  tests/Feature/…/SomeTest.php
```

(`tests-<code>-0` sandbox: sync LocavApi → `vendor/bin/pest --compact`, serial). Full suite / parallel gates stay on manager **Tests**.

**Manager Tests / Typecheck:** run outside Cursor (`actions/tests.sh` / `typecheck.sh` → systemd unit). Agent only reads `latest.json` (`tests-parallel.md` / `typecheck.md`).

**Paths:** edit meta under workspace `git/` only (`host-card-meta-repo-path.mdc`). Product work in this card’s worktrees (`api_worktree=` → `worktree/LocavApi` / `worktree/locav-front`), not the login clones `~/git/locav/LocavApi` / `locav-front`.

**Teardown (automatic):** Finalize production Pass→Concluído leaves the host-card in place. Login (`project-start`) **purge-done** destroys local Concluído ≥10d with clean worktrees (`WORKVM_HOST_CARD_PURGE_DONE=0` disables). Do **not** run destroy / `finish card` from chat or the manager. Close/Stop only pause. Do not tear down `hc-locav-data` while other cards need it.

**Several cards:** one ensure/workspace per CODE. No project-execution from this chat.

## Running Cypress

Cypress is **inside** `locav-front` (company remote). Locav may cite Cypress in repos/PRs/card. Author owns specs on the card branch. Run on **host** (glibc), not inside Alpine `locav-frontend`:

```bash
cd ~/git/locav/locav-front
node node_modules/cypress/bin/cypress install
node node_modules/cypress/bin/cypress run
```

Needs `unzip` + `DISPLAY`. If `node_modules/cypress` missing: `docker exec locav-frontend bun install` then retry host. Manager **Tests** does **not** run Cypress — only `bun run lint` for the front.

## Language / Formatting

- UI / card notes: pt-BR. Commits / PR titles: English; PR bodies per project habit.
- **Generate, do not format or typecheck.** Implementation/correction/colleague write code and proving tests. They do **not** run PHP CS Fixer, Prettier, `eslint --fix`, PHPStan, or `tsc`.
- **Typecheck is manager Typecheck.** `typecheck.md` fixes findings in the artifact only.
- **Style commit is manager Finalize.** After the behavior commit it runs Format (PHP CS Fixer) and commits only style. Ask before formatting if you think a format run is needed.
