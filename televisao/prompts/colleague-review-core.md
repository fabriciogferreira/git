# Colleague review — core (miolo)

Review card `{{ code }}` in 'QA/CR': pass/fail, private e2e if needed, fail findings. Do **not** move funnel or approve PRs — coordinator `colleague-review.md` owns that.

If pasted alone: do the body, then finish via `colleague-review.md`. Tooling fail → stop — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers / whole policy tree.

## 1. Objective

Match Card Spec dump (`~/git/televisao/cards/{{ code }}/`). Missing → **stop**. Do not MCP-rebuild. Bounce: shipped defect vs local happy path (`workflow-policy/gates.md`).

## 2. Context

Read dump + host-card branches/PRs. Media from `media.md` + per-id analyses (`televisao-project-image-analysis` / video skills). No analysis on card content; no commit mid-media-pass.

## 3. What you may change

No product repos. Private Playwright only (**Running Playwright** / private e2e in `workflow-policy/host.md` — workspace e2e folders). Chat-only results; never cite private suite on card/PR. Closing meta: commit e2e + media analyses on card `git/` worktree.

## 4–5. Checks / return

Match card + edges. UX when UI changed (`evidence.md`). Bounce: reproduce post-deploy first. Out of scope: author fixes, funnel move, measure loops as substitute for coordinator. Return Pass/Fail + bounce + UX/E2E to coordinator; Fail → findings on card.
