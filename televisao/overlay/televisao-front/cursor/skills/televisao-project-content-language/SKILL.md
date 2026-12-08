---
name: televisao-project-content-language
description: >-
  Requires Brazilian Portuguese for any text created, updated, or registered in
  Televisão project content via MCP OlieFlowAi (save-media-tool, edit-project-tool,
  set-form-answers-tool, create-project description fields, etc.). Use whenever
  writing to a TV/card project, posting media text, or editing form answers on
  a project.
---

# Televisão project content language

## Rule

Any content the agent **writes, creates, updates, or registers** on an Televisão **project** (card) through MCP must be in **Brazilian Portuguese (`pt-BR`)**.

This includes, but is not limited to:

- `save-media-tool` (`text`) when the write is an **allowed** project note (not media analysis — see below)
- `edit-project-tool` / `create-project-tool` / `quick-create-project-tool` / `clone-project-tool` (name, description, and other user-facing text fields)
- `set-form-answers-tool` (answer values that are prose)

## Never write to project content

Per tech-lead policy, **do not** post via MCP:

- Image analysis (`televisao-project-image-analysis`)
- Video conversion / transcription (`televisao-project-video-conversion`)
- Audio analysis or transcription derived from card media

Use **UPPERCASE** `{CARD_CODE}` (same dir as Card Spec; never lowercase sibling). Persist as `~/git/televisao/cards/{CARD_CODE}/{MEDIA_ID}.md` on disk (reuse on correction; never `save-media-tool`). Commit/push only in `finalize.md` §4.3 or the closing meta step of colleague-review / production-review.

## Does not apply to

- Agent chat replies to the user (follow the user’s language)
- Repo files under `.cursor/`, code, commits, PRs, and local `docs/` plans (English unless the user asks otherwise)
- Verbatim quotes of existing content (preserve original language)
- Codes, IDs, URLs, enum values, branch names, and technical identifiers

## How to apply

1. Draft user-facing project text in `pt-BR`.
2. Keep technical tokens unchanged (UUIDs, codes like `DOP-1180`).
3. If the user pastes English that must be stored on the project, translate to `pt-BR` unless they explicitly ask to keep English on the card.
4. Never use `save-media-tool` to store image/video/audio analysis.
