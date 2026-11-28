# Locav Workflow Policy — Card context

Caderno, media, branch, PR forms, deferred decisions, card-vs-chat. Index: `workflow-policy.md`.

## Caderno / media (Card Spec)

Default: `locav/cards/<CODE>/notebook/` + `media.md` from **Card Spec**. No MCP-walk when dump exists. Missing → stop → Card Spec. Live media only if user asks: `get-project-media-tool` `filter: "default"`.

## Card branch name

Locav does not store the branch on the card. Same name in every touched repo:

`{type}/{code}-{english-slug}`

- `type`: Melhoria → `feature`; Bug → `bug` (`project.tags[].name`). Both → stop/report. Neither → infer from name/description and say why.
- `code`: lowercase (`LCV-24` → `lcv-24`).
- `english-slug`: `name` → English → kebab; letters/digits only.

Example: Melhoria + `LCV-24` + “adicionar Botão de login…” → `feature/lcv-24-add-a-login-button-to-the-login-screen`.

## Closing PR review feedback

Inline threads → **Resolve** after fix + validation stack. Review body → one audit comment (`✅`/`⬜` + SHAs); do not dismiss. Timing: `correction.md` drafts only; public close = `pre-qa.md` before move. Load threads **and** reviews.

## Code review form

Fields: **Revisor(es)**, **Pull Request (front)**, **Pull Request (back)** via MCP (`get-model-dynamic-forms-tool` → `get-form-answers-tool` / `set-form-answers-tool`). Never hard-code form/funnel ids.

- **Revisor(es):** JSON `{id,name}[]` → `gh --reviewer` only when `name` matches exactly one collaborator login; skip ambiguous; report skips.
- **PR links:** front → `locav-front`; back → `LocavApi`; value `["https://..."]`. Unmatched repos → append to description (`edit-project-tool`), never invent fields.

## Pull request body

Fill each clone’s `.github` PR template (`LocavApi` / `locav-front`). Keep headings/checklist. Card link: `https://esolie.olie.ai/projects/{UUID}/details/overview`. Related PRs or **Não se aplica**. Title English.

## Prompt templates

Keep `{{ code }}` on disk; substitute only in chat. Never commit substituted templates.

## Deferred decisions

Same contract as Olie card-context: stop on real forks; recommend + ask; at `pre-qa` post Decisões before Evidência when any answered this round.

## Card content vs chat

Private prompts — card gets findings + Decisões/Evidência only. Ban prompt paths, next-paste, sandbox/ledger jargon. Next prompt in chat only. No premature product commit/PR before `pre-qa`.

## Card media analyses

Commit under `locav/cards/{CODE}/` only at pre-qa handoff or closing colleague/production meta — not mid-impl/correction.
