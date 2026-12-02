# Locav Workflow Policy — Host-card & env

Load for host-card, Cypress runner, language/formatting.

Index: `~/git/locav/prompts/workflow-policy.md`

## Host card environment

CLI: `~/git/bin/workvm-host-card`. Contract: `~/git/host-cards-no-vm.md`.

```bash
~/git/bin/workvm-host-card ensure --project locav --code '{{ code }}'
~/git/bin/workvm-host-card open --project locav --code '{{ code }}'
~/git/bin/workvm-host-card destroy --project locav --code '{{ code }}'
```

**Open** already runs **ensure**. Paste prompts assume the card window is open — do **not** re-`ensure` each paste. Resume same id — no destroy mid-card.

**Shell:** first call with `required_permissions: ["all"]`. Sandbox cluster → retry `all` → approval → `agent-ensure` / `agent-docker`. Not “host broken”. Real host missing `docker` group → `usermod` + re-login (`host-setup.md`).

**Paths:** edit meta under workspace `git/` only. Shared data: `hc-locav-data` on ensure. After destroy + `finish card`: also `docker compose -f ~/git/locav/LocavApi/docker-compose.yml down` (Sail). Do not tear down `hc-locav-data` while other Locav cards need it.

## Running Cypress

Cypress is **inside** `locav-front` (company remote). Locav may cite Cypress in repos/PRs/card. Run on **host** (glibc), not inside Alpine `locav-frontend`:

```bash
cd ~/git/locav/locav-front
node node_modules/cypress/bin/cypress install
node node_modules/cypress/bin/cypress run
```

Needs `unzip` + `DISPLAY`. If `node_modules/cypress` missing: `docker exec locav-frontend bun install` then retry host.

## Language / Formatting

- UI / card notes: pt-BR. Commits / PR titles: English; PR bodies per project habit.
- No PHP CS Fixer in implementation unless asked. Pre-QA: CS Fixer on touched `LocavApi` PHP; formatting-only commit if needed.
