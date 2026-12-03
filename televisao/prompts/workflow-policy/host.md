# Televisão Workflow Policy — Host-card & env

Load for host-card, private Playwright, Scribe, language/formatting.

Index: `~/git/televisao/prompts/workflow-policy.md`

## Host card environment

CLI: `~/git/bin/workvm-host-card`. Contract: `~/git/host-cards-no-vm.md`.

```bash
~/git/bin/workvm-host-card ensure --project televisao --code '{{ code }}'
~/git/bin/workvm-host-card open --project televisao --code '{{ code }}'
~/git/bin/workvm-host-card destroy --project televisao --code '{{ code }}'
```

**Open** already runs **ensure**. Paste prompts assume the card window is open — do **not** re-`ensure` each paste. Resume same id.

**Shell:** `required_permissions: ["all"]` first; sandbox cluster → `all` → approval → `agent-ensure` / `agent-docker`. Edit meta under workspace `git/` only.

**Destroy** only on `finish card` / production Pass→done. Then stop main project compose from `televisao/project.conf`. Do not tear down shared `hc-televisao-data` while other cards need it.

## Running Playwright (private)

Suites under meta (`televisao-*-e2e`). Writable root: workspace e2e folder when present. **Chat only** — never cite private Playwright paths on card, Caderno, company repos, or PR bodies.

## Scribe

API contract changes: update source annotations with the feature; regenerate at Pre-QA when the project requires a dedicated generate commit (**Formatting** / Pre-QA).

## Language / Formatting

- UI / card notes: pt-BR. Commits / PR titles+bodies: English.
- Do not run Pint in a prompt. Manager **Format** runs Pint on touched API PHP and makes the style commit. Pre-QA still regenerates Scribe when that needs its own commit.
