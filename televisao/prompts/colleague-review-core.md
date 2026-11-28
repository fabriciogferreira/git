# Colleague review — core (miolo)

Review card {{ code }} while it sits in 'QA/CR'. This is the **review body** only: decide pass/fail, e2e when needed, write fail findings. Do **not** apply the funnel move, approve/merge, or recommend sequential next pastes — the dispatcher `~/git/televisao/prompts/colleague-review.md` owns those.

Launched by that dispatcher (often in parallel with `test-gap-analysis.md` / `mutation-testing.md` / `coverage-testing.md`). If the user pastes this file alone, still do the review body, then tell them to paste `colleague-review.md` for the combined outcome.

If MCP, requests, shell, Docker, or other tooling this prompt assumes will work **fails or stalls too long**: stop, report the objective error, and treat it as a signal that **this prompt needs updating**. Do not silently work around it. Exception: `olie-flow-ai` `needsAuth` while the Cursor desktop already shows that server authenticated is **MCP auth** in the shared workflow policy. Do not call `mcp_auth` and do not ask the user to sign in again. Shared detail: `~/git/televisao/prompts/workflow-policy/tools.md`.

## 1. Objective

Decide whether the implementation does what the card requested. Report the result. Do not implement the card.

The Card Spec dump under `~/git/televisao/cards/{{ code }}/` is the source of truth. Missing → **stop**; user runs **Card Spec**. Do not MCP-rebuild Caderno/media.

## 2. Context

Read from the dump (+ MCP only for live PRs/funnel):

- `project.md` — description, requirements, acceptance, repos/branches/forms.
- `notebook/` — every page (`notebook/index.md`).
- `media.md` — timeline; per-id analyses under `televisao/cards/{CODE}/`.
- Open PRs / commits on the author branches (GitHub MCP).

Do not review from the card title alone. Do **not** call `get-project-details-tool` / notebook / `get-project-media-tool` to rebuild the dump.

### Card media review (required before the verdict)

Before deciding pass or fail, **review the card's media** from `media.md` + per-id analyses. Do not judge from text alone when images or videos show expected or broken behavior.

1. Use `media.md` from Card Spec (already on disk).
2. For each image, video, or audio that supports requirements or a finding:
   - If `~/git/televisao/cards/{CARD_CODE}/{MEDIA_ID}.md` exists and is non-empty → **Read** it. Do not re-analyze.
   - If that file is **missing** → analyze now: `televisao-project-image-analysis` / `televisao-project-video-conversion` (API first; agent-local fallback). Write the `.md` under `~/git/televisao/cards/{CARD_CODE}/`.
3. Re-analyze **only** when the user asks to redo a specific media id.
4. Cite media ids in the report when evidence comes from media.
5. **Never** post analysis to project content. No commit/push mid-media-pass (closing meta / `pre-qa.md` §4.3).

## 3. What you may change

Do not edit product repositories. That includes `televisao-api`, `televisao-front`, `televisao-meet-front`, and `televisao-meet-core`.

You may change only the meta-repo Playwright suites. Those trees are not part of the company remotes and are not cloned for other developers' WorkVMs:

- `~/git/televisao/televisao-front-e2e` when the author changed `televisao-front`
- `~/git/televisao/televisao-meet-front-e2e` when the author changed `televisao-meet-front`

If the author changed that front, **add** end-to-end tests there for the frontend behavior the card requested. If those tests already exist and a requested point is uncovered, add the missing tests. Do not rewrite tests that already cover the card. Do **not** fail the review because the author's company branch lacks e2e — they cannot push those suites. Do **not** cite these suites on the card, Caderno, company repos, or PR bodies (**Running Playwright** / private E2E in `workflow-policy/host.md`); fail notes describe missing product behavior only.

For `~/git/`, do not create a card branch. At the **end** of this review (closing meta step — not during the media pass), commit and push e2e changes and any new card media analyses under `televisao/cards/` together to the live meta branch. If there is no e2e change but new media analyses exist, still commit/push those analyses in that closing step.

Never stage, commit, or push a prompt file under `~/git/*/prompts/` where `{{ code }}` (or any other `{{ … }}` paste placeholder) was replaced by a real card code. Those placeholders stay in the repo; only the chat paste uses the card code. If a prompt is dirty with a substituted code, restore it (`git checkout -- path`) before the commit — do not include that change in the push. See **Prompt templates** in `workflow-policy/card-context.md`.

Do not commit product code, secrets, or `.env` files. Do not open a pull request on a company repository.

You may update the card content through OlieFlowAi to record the findings of this review; that is not a product edit and does not replace the author's own product fix. Card notes must follow **Card content vs chat (private prompts)** in `~/git/televisao/prompts/workflow-policy/card-context.md` — never recommend prompt paths there.

## 4. Branches to test

Prefer the branch already checked out by the dispatcher. If you must check out yourself:

1. Find the branch the author created on each company repository the card touches.
2. Check it out so you can run the feature.
3. If that branch does not exist yet, create the name from **Card branch name** in `~/git/televisao/prompts/workflow-policy/card-context.md`, from the repository base in `~/git/televisao/prompts/project.md` (`preview`).
4. Do not rename their branch and do not commit on it.

Leave unrelated local changes untouched. If a checkout would overwrite them, stop and report the blocker.

## 5. What to verify

- The behavior matches the card, including the edge cases the card states.
- The pull request contains that behavior and does not smuggle unrelated changes.
- Light and dark theme text contrast both hold on the screens the card changes.

If `televisao-front` or `televisao-meet-front` changed, the e2e tests in section 3 cover the requested frontend behavior, or you say which case could not be automated and why.

If `televisao-api` tests were added or edited and Pest is installed, those files use that Pest. A new PHPUnit test class, or a PHPUnit file the card edited and left as PHPUnit while Pest is installed, is a failed review. Untouched PHPUnit files are not a defect. Do not convert them yourself. If Pest is not installed, do not fail the review for PHPUnit tests.

When the card changed API inputs/outputs: expect Scribe source annotations plus a regenerate (`scribe:generate`) and a **dedicated commit** that only contains generated paths (`.scribe/`, `resources/views/scribe/`, `public/vendor/scribe/`, …) — **Scribe** in `~/git/televisao/prompts/workflow-policy/host.md`. Do **not** line-review that generated commit. Fail if the API contract changed and regenerate/dedicated commit is missing, or if generated Scribe files were mixed into a feature/test/Pint commit.

## 6. Out of scope

- Do not fix the author's code.
- Do **not** move the card to 'Corrigir' or 'Revisado' / approve / merge — the dispatcher applies **Colleague review outcome** after all parallel gates finish.
- Do not treat a local-only success as the production check. That check is 'Revisão de produção'.
- Do not search for related improvements in this pass. This is a review only.
- Do not run `test-gap-analysis.md` or `mutation-testing.md` from here when the dispatcher already launched them.

## 6b. Re-run budget

Do not re-walk media, PRs, or acceptance paths “to confirm” after this core gate already returned Pass/Fail in this chat on the same branches. Re-open only if the user asks to retry or the branches/media changed. Shared rule: **Expensive re-run budget** in `~/git/televisao/prompts/workflow-policy/gates.md`.

## 7. Return to the dispatcher

- Card {{ code }}.
- Assigned owner(s) from the card ('atribuído a').
- Repositories and branches reviewed.
- **Colleague verdict:** Pass or Fail, with the requirement that failed or passed.
- Contrast result for light and dark themes.
- E2E tests added or extended in the meta-repo suite, and the 'main' commit if one was pushed — or which case could not be automated and why.
- If `televisao-api` tests changed and Pest is installed, whether new or edited files use that Pest, or which edited file is still PHPUnit.
- Checks that did not run, and why.

If fail: write the findings into the card content through OlieFlowAi (findings only; no prompt paths — see **Card content vs chat** in `workflow-policy/card-context.md`). Do **not** approve or merge PRs on a fail.

A failed requirement is a failed colleague review. Return that verdict to the dispatcher; do not call the card ready for 'Validação' yourself.
