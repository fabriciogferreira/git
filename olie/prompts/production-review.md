# Production Review

Card `{{ code }}` in logical `production-review`. Verify acceptance on **production** (gui1) — local/staging is not evidence.

Tooling fail → stop + `resolva` / `documente` / `resolva permanentemente` (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. reCAPTCHA at login = user handoff below, not tooling stop. **Do not** `@` ledgers / whole `workflow-policy/` tree.

## Before testing

<<<<<<< HEAD
1. Load card `{{ code }}` through OlieFlowAi and read its acceptance criteria, deployed pull requests or release, and any production prerequisites.
2. **Review the card's media** before production checks so acceptance criteria and expected UI are clear. Prefer analyses already under `~/git/olie/cards/{CARD_CODE}/` from implementation or correction; analyze any that are still missing:
   1. `git pull` the meta-repo if needed, then list media via MCP `get-project-media-tool` with **`filter: "default"`** (required — see **Project media** in `workflow-policy.md`; do not use the tool default `content`).
   2. For each image, video, or audio that defines expected production behavior:
      - If `~/git/olie/cards/{CARD_CODE}/{MEDIA_ID}.md` exists and is non-empty → **Read** it. Do not re-analyze.
      - If that file is **missing** → analyze now: `olie-project-image-analysis` / `olie-project-video-conversion` (API first; agent-local fallback when vid2agent is unreachable). Write the `.md` under `~/git/olie/cards/{CARD_CODE}/`.
   3. Re-analyze **only** when the user asks to redo a specific media id.
   4. Cite media ids in the report when they define the criterion you verified.
   5. **Never** post analysis to project content. Commit/push new analysis files on the meta-repo when you finish this media pass (or when the user asks).
3. Production is the **gui1** frame. Open **https://gui1.olie.ai/auth/login** and sign in with email `fgoncalves@olie.ai` and password `@olie123`. Do not begin checks until that login succeeds. Identify the observable success and error paths for the card. Stop and report any missing prerequisite rather than guessing or inventing credentials. Do not use `https://esolie.olie.ai`, `*.olie.localhost`, or other hosts as production evidence.
4. When the card needs a **second live collaborator session** (e.g. deactivate someone and prove their API / realtime access dies), use the disposable gui1 account email `ofzvnvxbeabwykltiw@vtmpj.com` and password `ofzvnvxbeabwykltiw@vtmpj.com2`. Keep the primary account as admin; open that second account in another tab or browser profile. Prefer this account over deactivating real teammates. Reactivate it before you finish if you deactivated it.
5. If the login shows a reCAPTCHA challenge, stop at once. Do not select images, do not press verify, and do not wait on it. Unlock the browser if it is locked, leave that tab open on the challenge, and ask the user to solve it. Continue only after they confirm and the login has reached the app. Solving the challenge is not part of this review. The handoff is expected: it is not a tooling failure and it does not make the review blocked.
6. Do not repeat the login password, tokens, personal data, or private production records in the report.
=======
1. Assume host-card **open** (no re-`ensure`). Local stack ≠ production evidence.
2. **Card Spec** at `~/git/olie/cards/{{ code }}/` required. Missing → **stop**. Read `project.md` + `notebook/`; PRs/release from dump (MCP only to refresh live funnel).
3. Media: prefer `media.md` + `olie/cards/{CODE}/{MEDIA_ID}.md`; analyze missing via skills. Stale vs production → MCP `get-project-media-tool` `filter: "default"` only if needed. Never post analysis to card; commit media analyses at close (before destroy).
4. **gui1 only:** https://gui1.olie.ai/auth/login — `fgoncalves@olie.ai` / `@olie123`. Second session when needed: `ofzvnvxbeabwykltiw@vtmpj.com` / `ofzvnvxbeabwykltiw@vtmpj.com2` (reactivate if deactivated). Not esolie / `*.olie.localhost`.
5. reCAPTCHA challenge → unlock browser, ask user to solve, continue after they confirm. Do not solve it yourself.
6. Do not repeat passwords/tokens/PII in the report.

**Re-run budget:** one Pass/Fail/Blocked per deploy unless deploy/data changed or user retries (`workflow-policy/gates.md`).
>>>>>>> experiment/host-cards-no-vm

## Verify

Primary + relevant edge paths on gui1. Payments: **Payment test cards** in `workflow-policy/host.md`. Record URL/area, action, expected vs observed (redact). Compare to the **card**, not only local.

## Result (no move yet)

- **Pass** → propose `done` ('concluído')  
- **Fail** → criterion, steps, expected/actual, impact; propose Corrigir — do not fix here  
- **Blocked** → missing access/data/deploy; no pass claim  

Ask one yes/no before moving (`Move … to 'concluído'|'corrigir'?`). Move only on yes — catalog ids in `workflow-policy/board.md` / funnel map. Verify stage.

**After move to `done`:** `workvm-host-card destroy` + `docker compose -f ~/git/olie/docker-compose.yml down`. No destroy on Fail/Blocked/no.

## Done

Report code, area tested, each criterion, yes/no + whether move/destroy ran. Post `### Evidência — {N}º Revisão produção` via `save-media-tool` (`workflow-policy/evidence.md`). Meta commit/push new `olie/cards/{CODE}/` analyses before destroy.
