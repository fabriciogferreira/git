# Televisão Workflow Policy — Card context

Caderno, media, branch, PR forms, deferred decisions, card-vs-chat. Index: `workflow-policy.md`.

## Caderno / media (Card Spec)

Default: `televisao/cards/<CODE>/notebook/` + `media.md` from **Card Spec**. No MCP-walk when dump exists. Missing → stop → Card Spec. Live media only if user asks: `get-project-media-tool` `filter: "default"`.

## Card branch name

Televisão does not store the branch on the card. Same name in every touched repo:

`{type}/{code}-{english-slug}`

- `type`: Melhoria → `feature`; Bug → `bug` (`project.tags[].name`). Both → stop/report. Neither → infer and say why.
- `code`: lowercase (`TV-24` → `tv-24`).
- `english-slug`: `name` → English → kebab; letters/digits only.

Example: Melhoria + `TV-24` + “adicionar Botão de login…” → `feature/tv-24-add-a-login-button-to-the-login-screen`.

## Closing PR review feedback

Inline → **Resolve** after fix + validation stack (Televisão may insert `recommendation.md` before validation). Review body → one audit comment; do not dismiss. Timing: `correction.md` drafts only; public close = `pre-qa.md` before move. Load threads **and** reviews.

## Code review form

Fields: **Revisor(es)**, **Pull Request (front)**, **Pull Request (back)** via MCP. Never hard-code form/funnel ids.

- **Revisor(es):** match `name` to exactly one collaborator login for `gh --reviewer`; skip ambiguous.
- **PR links:** front → `televisao-front`; back → `televisao-api`; meet repos only into a field whose label names that repo; value `["https://..."]`. Unmatched → append to description; never invent fields.

## Pull request body

Fill each clone’s `.github` PR template (`televisao-api`, `televisao-front`, `televisao-meet-front`, `televisao-meet-core`). Missing template → stop/report. Card link + related PRs or **Não se aplica**. Title English.

## Prompt templates

Keep `{{ code }}` on disk; substitute only in chat. Never commit substituted templates.

## Deferred decisions

Same contract as Olie card-context: stop on real forks; recommend + ask; at `pre-qa` post Decisões before Evidência when any answered this round.

## Card content vs chat

Private prompts — card gets findings + Decisões/Evidência only. Ban prompt paths, next-paste, sandbox/ledger jargon. Next prompt in chat only. No premature product commit/PR before `pre-qa`.

## Card media analyses

Commit under `televisao/cards/{CODE}/` only at pre-qa handoff or closing colleague/production meta — not mid-impl/correction.
