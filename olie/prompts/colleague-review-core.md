# Colleague review — core (miolo)

Review card `{{ code }}` in 'QA/CR': pass/fail, e2e if needed, fail findings. Do **not** move funnel, approve PRs, or measure Coverage/Mutation/Tests — coordinator `colleague-review.md` owns that.

<<<<<<< HEAD
Launched by that dispatcher (often in parallel with `test-gap-analysis.md` / `mutation-testing.md` / `coverage-testing.md`). If the user pastes this file alone, still do the review body, then tell them to paste `colleague-review.md` for the combined outcome.

If MCP (any configured server), requests, shell, Docker, or other tooling this prompt assumes will work **fails or stalls too long**: **stop this prompt**, report the objective error, and offer **`resolva` / `documente` / `resolva permanentemente`** (see **Chat commands** / **Tooling failures** in `workflow-policy.md`) and wait. Do not silently work around it, swap tools to hide the break, or keep reviewing. If the failure looks like a wrong assumption in this prompt (bad command or missing step), also say that **this prompt may need updating**. Exception: `olie-flow-ai` `needsAuth` while the Cursor desktop already shows that server authenticated is **MCP auth** in the shared workflow policy — do not call `mcp_auth` and do not ask the user to sign in again for that case only. Shared detail: `~/git/olie/prompts/workflow-policy.md`.
=======
If pasted alone: do the body, then tell the user to finish via `colleague-review.md` + manager gates. Tooling fail → stop + chat commands (`workflow-policy/tools.md` / `gates.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers / whole policy tree.
>>>>>>> experiment/host-cards-no-vm

## 1. Objective

Does the change match the Card Spec dump? Missing dump → **stop**; user runs **Card Spec**. Do not MCP-rebuild.

<<<<<<< HEAD
The card's requirements, acceptance criteria, and the latest version of every project thread are the source of truth. Read the threads with **Reading the project notebook** in `~/git/olie/prompts/workflow-policy.md`. A change that works but does not match the card is not a pass.

When the dispatcher (or your own media pass) marks **`bounce=yes`** (**Return from production / merged bounce** in `workflow-policy.md`), the primary question shifts: did the **shipped** change fail in Validação / produção (or after Corrigir), as shown by post-deploy evidence? Passing a host-card happy path while ignoring that path is not a pass.

**HARD RULE — author “não consegui reproduzir” / leave-in-QA:** if the card has a comment like “não consegui reproduzir”, “vou deixar em QA/CR pra você tentar”, “dá uma olhada pra ver se consegue reproduzir” (or EN equivalents), that is a **reproduce handoff to you**, not a Pass. Full rule: **Author “não consegui reproduzir”** in `workflow-policy.md`. Ignoring that comment and Pass-ing is a failed review.
=======
If coordinator **`bounce=yes`**: did the **shipped** change fail (post-deploy evidence)? Local happy path alone is not a Pass.
>>>>>>> experiment/host-cards-no-vm

## 2. Context (disk only)

Read `~/git/olie/cards/{{ code }}/{project.md,media.md,notebook/}` + host-card branches/PRs (incl. merged tips).

<<<<<<< HEAD
- The description, requirements, and acceptance criteria.
- Every project thread and the latest version of each one (**Reading the project notebook** in `~/git/olie/prompts/workflow-policy.md`).
- The repositories and branches the author changed.
- The pull requests and the commits on those branches (including **already merged** PRs / deploy notes).
- Comments, attachments, and test notes — especially anything **after** merge or deploy.
- **Project media** (`get-project-media-tool` with **`filter: "default"`** — see **Project media** in `workflow-policy.md`): screenshots, screencasts, user messages, **and** system logs (funnel moves). Do not use the tool’s default `content` filter.

Do not review from the card title alone.

### Funnel path from logs (required)

Before the verdict, rebuild the card’s step history from **system logs** in the media list (`filter: "default"`):

1. List moves in order (step left → step entered, with timestamps when present).
2. Decide **`bounce=yes`** if the path already reached Validação, Revisão produção, and/or Concluído and later returned to Corrigir and/or QA/CR — or if deploy/merge + post-deploy defect media make that clear — **or** if an **author reproduce-handoff** comment is present (step 3). Otherwise `bounce=no`.
3. Scan comments/card content for an **author reproduce-handoff**. Examples that **must** match: “não consegui reproduzir”, “não reproduzi”, “vou deixar em QA/CR pra você…”, “fica em QA/CR pra vc tentar”, “dá uma olhada pra ver se consegue reproduzir”, “could not reproduce”. On match: force `bounce=yes`, **quote the comment**, and treat it as duty to reproduce — **never** as Pass clearance.
4. On `bounce=yes`, identify the **bounce package**: post-deploy videos/comments that state the defect still happens, plus the quoted handoff (or “none”). That package overrides a first-pass-only reading of the original description.

### Card media review (required before the verdict)

Before deciding pass or fail, **review the card's media**. Do not judge from text alone when images or videos show the expected or broken behavior. Read logs in the same pass so a bounce from Validação / produção is visible.

1. `git pull` the meta-repo if needed, then list media via MCP `get-project-media-tool` with **`filter: "default"`** (required; never omit / never `content` alone).
2. For each image, video, or audio item that belongs to this card and supports the requirements or a finding — **on a bounce, prioritize media created after merge/deploy**:
   - If `~/git/olie/cards/{CARD_CODE}/{MEDIA_ID}.md` exists and is non-empty → **Read** it. Do not re-analyze.
   - If that file is **missing** → analyze now: `olie-project-image-analysis` for images, `olie-project-video-conversion` for video (API first; agent-local fallback when vid2agent is unreachable). Write the `.md` under `~/git/olie/cards/{CARD_CODE}/`.
3. Re-analyze or call vid2agent again **only** when the user asks to redo a specific media id (overwrite that file).
4. Use those analyses when checking acceptance criteria. Cite the media id in the report when evidence comes from media.
5. **Never** post image, video, or audio analysis to project content.
6. After writing **new** analysis files, commit and push them on the meta-repo `~/git` when you finish this media pass (or when the user asks). You may also commit e2e changes as already allowed in §3.
=======
**Funnel from `media.md` logs:** ordered moves → `bounce=yes` if already hit Validação/Revisão produção/Concluído then returned, or deploy + post-deploy defect media. Else `bounce=no`. On bounce, prioritize that media package.

**Media before verdict:** use `media.md`; for each relevant id, Read `olie/cards/{CODE}/{MEDIA_ID}.md` or analyze via skills (write under cards/). Never post analysis to card content; no commit mid-media-pass.
>>>>>>> experiment/host-cards-no-vm

## 3. What you may change

No product repos. Private e2e only (**Private E2E** in `workflow-policy/host.md` — workspace `olie-e2e`). Add/extend specs for front behavior the card asked; do not rewrite covering tests. Closing meta: commit/push e2e + new media analyses on card `git/` worktree (never dirty `{{ code }}` in prompt templates).

<<<<<<< HEAD
You may change only the private Playwright suite (resolve the root per **Private E2E suites** / path resolution in `workflow-policy.md`: workspace folder `olie-e2e` on host-card, else `~/git/olie/olie-e2e`). That tree is not part of the company remotes.
=======
Card findings via OlieFlowAi: product behavior only — no e2e/host-card/ledger jargon (`workflow-policy/card-context.md`).
>>>>>>> experiment/host-cards-no-vm

## 4. Branches

<<<<<<< HEAD
For the meta-repo that owns that suite, do not create a card branch. Commit and push the e2e changes (and new card media analyses under `olie/cards/`) directly to 'main' (host-card: commit in the card’s meta `git` worktree, then push).
=======
Prefer Open checkout. Else author’s card branch; never rename/commit on it. Unrelated dirty work → stop.
>>>>>>> experiment/host-cards-no-vm

## 5. Checks

- Match card + stated edges. Payments: **Payment test cards** in `workflow-policy/host.md`.  
- CAPTCHA: **Temporary E2E CAPTCHA** in `host.md` (env only).  
- UX when UI changed (**UX rows** in `evidence.md`): contraste claro+escuro (padrão Olie, no axe), feedback loading/erro, comportamento aceite/overlay/clicável.  
- Do not fail for missing `en.json` (`pt-br.json` only).

**Bounce:** reproduce post-deploy scenario first. Reproduced → Fail (+ media ids). Cannot reproduce → say what you tried; unrebutted production evidence still Fail unless a newer fix cleared it. Prefer e2e locking the regression.

## 6. Out of scope / re-run

No author code fixes; no funnel move/approve; no related-improvements search; no measure gates / MCP dump rebuild. One Pass/Fail per diff unless user retries (`gates.md` re-run budget).

## 7. Return to coordinator

<<<<<<< HEAD
Leave unrelated local changes untouched. If a checkout would overwrite them, stop and report the blocker.

## 5. Temporary E2E CAPTCHA

Follow **Temporary E2E CAPTCHA** in `~/git/olie/prompts/implementation.md` §7. Short form: Google's public **test secret** in local `api-main` `.env` + optional **test site key** in `packages/management/.env.development.local` for browser login. Do not stub the management API. Do not comment out or delete `RecaptchaValidate` / front `getToken()` code. Never commit those env overrides.

## 6. What to verify

- The behavior matches the card, including the edge cases the card states.
- When the change charges a card or depends on payment authorization, pay with the numbers in **Payment test cards** in `~/git/olie/prompts/workflow-policy.md`. Do not use a real card. Cover the outcomes the card requires (success, unauthorized, processing then success, processing then failure).
- The pull request contains that behavior and does not smuggle unrelated changes.
- Light and dark theme text contrast both hold on the screens the card changes.
- Do not edit `en.json`, and do not fail the review for missing or outdated English strings there. English translations are resolved later. A new key in 'pt-br.json' without a matching 'en.json' entry is not a defect.

### Production return (`bounce=yes`)

When §2 classified a bounce:

1. **Reproduce the bounce scenario first** (conditions from post-deploy media/comments: viewport, header compact, modal vs card play, production host if that is where the evidence was filmed — or the closest honest local equivalent). Do not skip this because the author could not reproduce — their handoff is why you are trying.
2. If you **reproduce** the defect → **Fail**. Findings must describe the still-broken behavior and cite the bounce media ids / log path. Do not Pass on “the original PR looked correct” or “host-card happy path works under different conditions.”
3. If you **cannot reproduce** after a real attempt at that scenario → say so explicitly in the return (what you tried, where). Unrebutted production video that still shows the bug after deploy remains a **Fail** unless you can show the shipped build no longer matches that evidence (e.g. a newer fix landed). Local green alone does not clear production evidence. The author’s “não consegui reproduzir” does **not** clear it either.
4. Merged PRs / empty `develop...HEAD` are normal here — review the **shipped tip**, not “is there an open PR to approve for first merge.”

### Author reproduce-handoff gate (before any Pass)

Before returning **Pass**, answer all three. If any answer is missing, return **Fail** (or blocked with an honest attempt) — do **not** Pass:

1. **Handoff:** quote the author “não consegui reproduzir” / leave-in-QA comment, or write `Author reproduce-handoff: none`.
2. **Attempt:** what bounce scenario you ran (viewport, route, production vs local) when `bounce=yes` or a handoff exists.
3. **Media:** for each post-deploy defect media id — reproduced / could not reproduce after attempt / cleared by newer shipped fix (cite evidence).

**Anti-Pass checklist (any yes → cannot Pass):**

- [ ] I treated “não consegui reproduzir” / “deixar em QA/CR pra você” as if the bug were gone.
- [ ] I passed on host-card happy path without attempting the bounce package.
- [ ] Unrebutted post-deploy video/comment still shows the defect and I have no newer-fix evidence.

If `olie-fronts` changed, the e2e tests in section 3 cover the requested frontend behavior, or you say which case could not be automated and why. On a bounce, prefer extending e2e to lock the **regression that caused the return**, not only the original happy path.

## 7. Out of scope

- Do not fix the author's code.
- Do **not** move the card to 'Corrigir' or 'Validação' / approve — the dispatcher applies **Colleague review outcome** after all parallel gates finish.
- Do not treat a local-only success as the production check. That check is 'Revisão de Produção'.
- Do not search for related improvements in this pass. This is a review only.
- Do not run `test-gap-analysis.md` or `mutation-testing.md` from here when the dispatcher already launched them.

## 7b. Re-run budget

Do not re-walk media, PRs, or acceptance paths “to confirm” after this core gate already returned Pass/Fail in this chat on the same branches. Re-open only if the user asks to retry or the branches/media changed. Shared rule: **Expensive re-run budget** in `~/git/olie/prompts/workflow-policy.md`.

## 8. Return to the dispatcher

- Card {{ code }}.
- Assigned owner(s) from the card ('atribuído a').
- Repositories and branches reviewed.
- **Bounce:** yes / no — reconstructed funnel path from logs; post-deploy media ids if yes.
- **Author reproduce-handoff:** yes (quote) / none — required every return; if yes, include the Pass triad (handoff + attempt + media disposition) or Fail.
- **Colleague verdict:** Pass or Fail, with the requirement that failed or passed (on bounce: state whether the bounce scenario was reproduced). **Never Pass** solely because the author could not reproduce.
- Contrast result for light and dark themes.
- E2E tests added or extended, and the 'main' commit if one was pushed — or which case could not be automated and why.
- Payment / CAPTCHA checks when relevant (ok / N/A / blocked).
- Checks that did not run, and why.

If fail: write the findings into the card content through OlieFlowAi (findings only; no prompt paths — see **Card content vs chat** in `workflow-policy.md`). Do **not** approve PRs on a fail.

A failed requirement is a failed colleague review. Return that verdict to the dispatcher; do not call the card ready for 'Validação' yourself.
=======
Code · owners · repos/branches · bounce path/media · Pass/Fail (+ bounce reproduce?) · UX/E2E/payment/CAPTCHA · checks skipped. Fail → write findings on card; do not approve.
>>>>>>> experiment/host-cards-no-vm
