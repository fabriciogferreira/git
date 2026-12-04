# Colleague Card Review

Review card `{{ code }}` in 'QA/CR' (someone else’s card — not your pre-QA).

Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. Host-card sandbox → **Shell permissions** in `workflow-policy/host.md`. **Do not** `@` ledgers or the whole `workflow-policy/` tree.

## 0. Card Spec

Assume host-card already **open** (no re-`ensure` / no destroy). Dump at `~/git/locav/cards/{{ code }}/` required. Missing → **stop**; user runs **Card Spec**. Do not MCP-rebuild.

## 1. Objective

Does the change match the dump? Read `project.md`, `media.md`, `notebook/`. Re-run budget: one Pass/Fail per branches unless user retries (`workflow-policy/gates.md`).

## 2. Context + media

Dump + live PRs as needed. Before verdict: `media.md` + `locav/cards/{CODE}/{MEDIA_ID}.md` (analyze missing via skills). Never post analysis to card; no commit mid-media-pass.

## 3. What you may change

No product repos (`LocavApi`, `locav-front`). Cypress lives **in** `locav-front` on the company branch — author owns specs; do **not** edit Cypress yourself; missing front coverage → Fail. Findings on card: product behavior only (**Card content vs chat**). Closing meta: commit new media analyses if any.

## 4. Branches / checks

Prefer Open checkout; else author card branch; never commit on it. Match card + edges. UX when UI changed (`evidence.md`). Locav may cite Cypress in company/PR/card (EnterScience exception).

## 5. Outcome

Apply **Colleague review outcome** in `workflow-policy/gates.md` (gap → coverage → mutation when `LocavApi`; Cypress gaps in chat). Corrigir vs reviewer-fix vs Pass. Write `locav/cards/{{ code }}/review-outcome.json` with `{"version":1,"result":"pass"|"fail"|"reviewer-fix"}`. Do not move. The user runs manager **Finalize**. Evidence on Pass/Corrigir (`workflow-policy/evidence.md`). Scoreboard: card · owners · Pass/Fail · gates · PRs · funnel.
