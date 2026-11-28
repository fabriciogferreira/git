# Production Review

Use this for a card in the logical `production-review` stage.

If MCP, requests, shell, Docker, or other tooling this prompt assumes 
will work **fails or stalls too long**: stop, report the objective error, and treat it as a signal that **this prompt needs updating**. Do not silently work around it. Exception: `olie-flow-ai` `needsAuth` while the Cursor desktop already shows that server authenticated is **MCP auth** in the shared workflow policy. Do not call `mcp_auth` and do not ask the user to sign in again. Shared detail: `~/git/televisao/prompts/workflow-policy/tools.md`.

## Objective

Verify the card's acceptance criteria on the hosted preview below. A local result is not evidence of that behavior.

## Hosted preview

| Surface | URL |
| --- | --- |
| Dashboard | `https://televisao.dashboard.enterscience.com.br/` |
| Meet | `https://televisao-meet-front.dashboard.enterscience.com.br/meet/enterscience` |

| Account | Password |
| --- | --- |
| `admin@enterscience.com.br` | `Juca@1234` |
| `superadmin@televisao.com` | `123123` |

## Before testing

0. **Host card environment** — `~/git/bin/workvm-host-card ensure --project televisao --code '{{ code }}'` (**Host card environment** in `workflow-policy/host.md`). Resume across days. Production evidence is still the hosted preview above, not localhost.
1. **Card Spec** at `~/git/televisao/cards/{{ code }}/` required. Missing → **stop**; user runs **Card Spec**. Read acceptance criteria from `project.md` + `notebook/`; deployed PRs/release from forms/`project.md` (MCP only if you must refresh live funnel).
2. **Review the card's media** before production checks. Prefer Card Spec `media.md` + analyses under `~/git/televisao/cards/{CARD_CODE}/`:
   1. Prefer `media.md` when present. If missing or clearly stale vs production, list via MCP `get-project-media-tool` with **`filter: "default"`** only (**Project media** in `workflow-policy/card-context.md`).
   2. For each image, video, or audio that defines expected production behavior:
      - If `~/git/televisao/cards/{CARD_CODE}/{MEDIA_ID}.md` exists and is non-empty → **Read** it. Do not re-analyze.
      - If that file is **missing** → analyze now: `televisao-project-image-analysis` / `televisao-project-video-conversion` (API first; agent-local fallback). Write the `.md` under `~/git/televisao/cards/{CARD_CODE}/`.
   3. Re-analyze **only** when the user asks to redo a specific media id.
   4. Cite media ids in the report when they define the criterion you verified.
   5. **Never** post analysis to project content. No commit/push mid-media-pass (closing meta / `pre-qa.md` §4.3).
3. Test on the hosts and accounts above. Observable success and error paths come from the card. Stop and report a missing prerequisite. Do not guess another host and do not use customer credentials.
4. Do not repeat passwords, tokens, personal data, or private records in the report. Name the account as admin or superadmin when the evidence needs it.

**Re-run budget:** after Pass/Fail/Blocked for the current production deploy in this chat, do not re-smoke the same paths “to confirm” unless deploy/data changed or the user asks to retry a failed/blocked check. Shared rule: **Expensive re-run budget** in `workflow-policy/gates.md`.

## Verify

1. Test the primary acceptance path on the hosted preview.
2. Test the relevant error or edge path when the card specifies one or production-safe data makes it possible.
3. Record concise evidence: URL or feature area, action, expected result, and observed result. Redact sensitive values.
4. Compare the deployed behavior to the card, not merely to local behavior.

## Result

Report the verdict first. **Do not move the card yet.**

- **Pass:** Report each verified acceptance criterion and the production evidence. Proposed next stage: `done` ('Concluído').
- **Fail:** Report the failed criterion, reproducible production-safe steps, expected and actual result, impact, and the deployed branch or release when known. Do not implement a fix during this review. Proposed next stage: `changes-requested` ('Corrigir').
- **Blocked:** Report the missing access, data, deployment, or other prerequisite and its impact. Do not claim the production review passed. Do not propose a stage move until the block is cleared or the user decides.

### Ask before moving

After a **Pass** or **Fail** report, ask the user a single **yes/no** question, for example:

- Pass: `Move card {{ code }} to 'Concluído'? (yes/no)`
- Fail: `Move card {{ code }} to 'Corrigir'? (yes/no)`

Move **only** if the user answers yes (or an unambiguous equivalent). If the user answers no, leave the card where it is and stop.

When yes: resolve the live step id by display name via MCP / `~/git/televisao/prompts/workflow-policy/board.md` (**Moving a card on the board**). Never hard-code step ids. Verify the transition succeeded.

**After a successful move to `done` ('Concluído'):** `~/git/bin/workvm-host-card destroy --project televisao --code '{{ code }}'`, then stop main + e2e project composes (**Destroy** in `workflow-policy/host.md`). Do **not** destroy on Fail → Corrigir, on Blocked, or when the user answers no.

## Done when

The report identifies card `{{ code }}`, the production area tested, the result for every applicable acceptance criterion, whether a move was proposed, the user's yes/no answer, whether the stage change ran, and whether host-card `destroy` ran after `done`. It clearly distinguishes pass, fail, and blocked checks.

**Evidence table (required):** after the Pass/Fail/Blocked report, post `### Evidência — {N}º Revisão produção` into the **card content** via `save-media-tool` per **Evidence table on project content** in `~/git/televisao/prompts/workflow-policy/evidence.md` (production smoke / deploy rows; `n/a` where a develop-only check does not apply; never description, Caderno, or PR).

**Meta-repo close (media analyses):** if this review wrote new files under `televisao/cards/{CARD_CODE}/`, commit and push them on the meta-repo **before** `destroy` / before ending the paste (host-card worktree; same rules as `pre-qa.md` §4.3). See **Card media analyses** in `workflow-policy/card-context.md`.
