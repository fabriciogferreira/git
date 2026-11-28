# Televisão Workflow Policy — Card context

Load for Caderno/Card Spec, media, deferred decisions, PR feedback, card vs chat.

Index: `~/git/televisao/prompts/workflow-policy.md`

## Reading the project notebook (Caderno)

**Default:** manager **Card Spec** → `televisao/cards/<CODE>/notebook/` (index + every page). Read that. Do **not** MCP-walk the Caderno when the dump exists.

Older prompts called this the project **forum** / **threads** — same object (`get-notebook-tool` / `read-notebook-page-tool`).

If the dump is **missing** and the prompt still requires Caderno: **stop** and tell the user to run **Card Spec** (implementation / correction / colleague). Do not rebuild via notebook MCP unless the user explicitly asks to bypass. Never Bearer-curl Caderno; `workvm-olie-management-read.sh` only under **MCP auth** when a rare non–Card-Spec path still needs it.

## Project media

**Default:** `televisao/cards/<CODE>/media.md` from **Card Spec**. If missing: stop → Card Spec. Live refresh only when the user asks — MCP `get-project-media-tool` with **`filter: "default"`** only.

## Card branch name

Televisão does not store the git branch in the card. Build it. Use the same name in every repository the card changes.

`{type}/{code}-{english-slug}`

- `type` is `feature` or `bug`. Read `project.tags[].name`. A tag named Melhoria (any case) means `feature`. A tag named Bug means `bug`. If both are present, stop and report the tags. If neither is present, infer `feature` or `bug` from the card name, description, and threads, and say why.
- `code` is the card code in lowercase (`TV-24` → `tv-24`).
- `english-slug` is the card `name` translated to English, then lowercased. Separate words with `-`. Keep only letters and numbers. Drop punctuation, accents, and extra dots (`L.ogin!!!!!!` → `login`).

Example: type `feature`, code `TV-24`, name `adicionar Botão de login na tela de L.ogin!!!!!!` → `feature/tv-24-add-a-login-button-to-the-login-screen`.

Tags come with the project. MCP `get-project-details-tool` includes `tags`. If they are missing, call that tool again (or `index-projects-tool` then details). Prefer MCP over management HTTP. Never hard-code the project UUID. Never paste a Bearer token.

## Closing PR review feedback

GitHub exposes review feedback in two shapes. Agents must close both; chat-only “done” is not enough.

| Shape | How it appears | How to close |
| --- | --- | --- |
| **Inline thread** | Line/file conversation; has **Resolve** | After the fix **and** the validation stack for this return (at least `implementation-validation`; when backend changed also gap → coverage → mutation → Pest parallel as applicable): mark the thread **Resolved** (`resolveReviewThread` / MCP). |
| **Review body** | Summary on `CHANGES_REQUESTED` / substantive `COMMENTED` with **no** inline threads | GitHub has **no** Resolve on the body. After every actionable point is addressed **and** that same validation stack has passed: post **one** public PR audit comment listing each point (`✅` / `⬜` + reason) with commit SHAs on the **pushed** tip. Do **not** dismiss the review to fake closure. |

**Timing (do not invert):**

1. **`correction.md`** — implement fixes + local regression tests; draft the audit checklist in the chat report. Do **not** Resolve threads, do **not** post the audit comment, and do **not** treat commit/push as “closing the review” in that paste.
2. **`implementation-validation.md`** (then gap → coverage → mutation → `pest-parallel` when backend changed; Televisão may insert `recommendation.md` before validation per that project’s flow).
3. **`pre-qa.md` §5.0** — commit/push if needed, then Resolve + audit comment, then move to 'QA/CR'.

Marking a finding “resolved” on GitHub before those validations is a miss: the reviewer would see green closure on an unvalidated tip.

Loading feedback for correction / return to 'QA/CR':

1. Resolve associated PR URLs (**Code review form** / card PR fields / project content).
2. Read **threads** (`get_review_comments` / `reviewThreads`) **and** **reviews** (`get_reviews`). Empty threads alone ≠ “no PR feedback”.
3. Triage every actionable thread comment and every actionable body bullet like any other finding.

`correction.md` §8b prepares the close (draft only). `pre-qa.md` §5.0 **owns** the public close (Resolve + audit) before the move back to 'QA/CR'.

## Code review form

The card's code-review form holds **Revisor(es)**, **Pull Request (front)**, and **Pull Request (back)**. Read and write it with MCP `olie-flow-ai`. Do not call `dynamic-forms/get-form-answers` or `system/bulk-update/answer_pool`. Never hard-code form ids, funnel ids, or field ids. Never paste a Bearer token.

1. `get-model-dynamic-forms-tool` with `model` `project` and `model_id` the project UUID (not the card code).
2. Copy, unchanged, the funnel-form `target` whose fields include those three labels.
3. `get-form-answers-tool` with that `target`.

**Revisor(es).** `answer` is a JSON string of an array of `{id, name}`. Those items are the PR reviewers. Do not use every collaborator, and do not drop the assignee unless that person is absent from this list. Parse the string. `gh --reviewer` needs a GitHub login that is a collaborator on that repository. Add a person only when their `name` matches exactly one collaborator login. When a name matches none, or more than one, do not add that person and do not stop the pull request. If `answer` is null, the array is empty, or nobody matches, open the pull request with no reviewers. Report each skipped name in the final report.

**Pull request links.** After each PR exists and `gh pr view` confirms it, write the URL with `set-form-answers-tool` on the same `target`. Send only the fields that change. **Pull Request (front)** gets the `televisao-front` PR URL. **Pull Request (back)** gets the `televisao-api` PR URL. A changed `televisao-meet-front` or `televisao-meet-core` PR goes only into a field whose label names that repository. Use each field's `id` from `get-form-answers-tool`. The value is an array of one URL, `["https://..."]`, not a bare URL. If that repository has no PR, do not send that field. Then `get-form-answers-tool` again and confirm each written URL is stored.

**PRs without a form field.** The code-review form only covers front/back. When this card also has a verified PR for another repository (typically `televisao-meet-front` or `televisao-meet-core`) and no form field label matches that repository, **do not invent a field**. Append those URLs to the **project content** (card description) with MCP `edit-project-tool`: read the current description from `get-project-details-tool`, keep all existing text, and append a short Brazilian Portuguese block listing each unmatched repo name and its PR URL. Also list those URLs in the final report. Never wipe the prior description.

## Pull request body

The body of each pull request is `.github/pull_request_template.md` in that repository, with every section filled. Paths: `~/git/televisao/televisao-api/.github/pull_request_template.md`, `~/git/televisao/televisao-front/.github/pull_request_template.md`, `~/git/televisao/televisao-meet-front/.github/pull_request_template.md`, `~/git/televisao/televisao-meet-core/.github/pull_request_template.md`. Keep the headings and the checklist items. Replace the HTML comments that ask for content. Do not replace the template with a short summary. If a repository has no template file, stop and report; do not invent the body.

- **Link do card na Olie:** `https://esolie.olie.ai/projects/{CARD_PROJECT_ID}/details/overview`, with the project UUID.
- **PR(s) relacionados:** the other repositories' pull request URLs when this card changes more than one. After every required PR exists, `gh pr edit` each body so that line has the real URLs. When this card changes only one repository, mark **Não se aplica**.
- **Descrição da solução técnica:** what changed in this repository, in Brazilian Portuguese.
- **Pontos em aberto:** the open points, or **Não se aplica** when there are none.
- Check a checklist box only when that item was done for this change. Leave it unchecked when it does not apply.

The title stays English. `gh pr view` must still show the template headings, the card link, and the related pull request URL when one exists.

## Prompt templates (`{{ code }}`)

Files under `~/git/*/prompts/` are paste templates. The repo keeps the literal placeholders (`{{ code }}` and other mustache paste placeholders). Replacing them with a real card code happens only in the chat paste, never in the versioned file.

When committing or pushing the meta-repo `~/git` (e2e or any other path):

- Do **not** stage, commit, or push a prompt whose only “edit” is a substituted card code (e.g. a real card code instead of `{{ code }}`).
- If a prompt is dirty that way, restore it (`git checkout -- path`) before the commit.
- Intentional prompt wording changes are fine; leave `{{ code }}` (and the other placeholders) intact.

## Deferred decisions on the card

Card text sometimes **defers** a product or design choice to whoever implements (the human in this develop chat). That is an open decision — **not** permission for the agent to pick alone.

Signals in the card description, tasks, acceptance criteria, media notes, or Caderno:

- Explicit handoffs: “decidir”, “a critério do implementador”, “deixar em aberto”, “confirmar com…”, “TBD”, “TODO decisão”
- Alternatives joined by **ou** / **or** that read as a choice the implementer must make (e.g. “usar X ou Y”, “endpoint A ou B”, “manter no front ou mover para a API”)
- Soft forks that still need a pick: “preferencialmente”, “idealmente”, “se fizer sentido”, “pode ser…” when two paths remain viable

When you find any of these **before the plan is finished** (and again if one appears mid-implementation or mid-correction):

1. **Stop** the prompt — do not invent a choice, do not apply your recommendation as if it were decided, do not continue the checklist past that fork.
2. List each open decision with the literal card phrasing and the concrete options you see.
3. Ask the user (the implementer in this chat) what must be done / which option to take.
4. **For every decision you ask about**, end that question with an explicit **recommendation**: which option you recommend and **why**. Before writing that recommendation, load context beyond the current card:
   - **This card:** `project.md`, `media.md`, and `notebook/` from Card Spec (**Reading the project notebook** / **Project media**).
   - **Parent card** (when `project.md` lists parent): that code’s Card Spec dump when present; ask the user to Card Spec it if missing — do not MCP-rebuild by default.
   - **Child cards** (listed in `project.md`): each child’s Card Spec dump the same way.
   Ground the recommendation in those texts **plus** this project's code patterns, conventions, and sibling implementations. Cite which parent/child (CODE) informed the advice when it did. The recommendation is advice only — the user still chooses; never treat it as the answer until they confirm. Missing parent/children or empty Cadernos are fine — note that and continue from what exists (not a tooling failure).
5. Resume only after they answer. Record the chosen option (and a short **motivo** when the choice is not already obvious) in the plan — you will post them on the card at pre-QA.

Do **not** treat an ordinary “or” / “ou” inside a single fixed requirement as a deferral (e.g. “email or phone required” as an already-decided validation rule). When unsure whether a sentence is a deferral, **ask**.

Applies to every card-driven paste that would commit to one of the alternatives — especially `implementation.md` and `correction.md`. Same rule for Olie and Locav.

### Decisions table on project content (pre-QA)

Same contract as Olie (`~/git/olie/prompts/workflow-policy/card-context.md` **Deferred decisions on the card** / **Decisions table on project content**): at the end of **`pre-qa.md`**, when at least one deferred decision was answered in this chat, post `### Decisões — Implementation` or `### Decisões — {N}º Correção` via `save-media-tool` **before** the evidence table (two calls). Columns: `decisão (trecho do card)` | `opções` | `escolha` | `motivo` (motivo required unless the escolha is already obvious). Omit the whole decisions post when none apply. Never description, Caderno, or PR.

## Card content vs chat (private prompts)

Files under `~/git/televisao/prompts/` are private host prompts. Other people on the Olie board cannot open them.

When writing to card content through OlieFlowAi (`save-media-tool`, description, forum, notebook/Caderno, or any project note):

- Write only findings, acceptance gaps, and fix instructions the author can act on without this meta-repo — **plus** the **Decisions table on project content** and the **Evidence table on project content** below (allowed exceptions).
- Do **not** name prompt files or paths (`colleague-review.md`, `colleague-review-core.md`, `test-gap-analysis.md`, `mutation-testing.md`, `coverage-testing.md`, `correction.md`, `~/git/.../prompts/...`, “next paste”, `next prompt`).
- Do **not** tell the author which local prompt to run next.
- Do **not** cite private meta-repo Playwright (`televisao-front-e2e` / `televisao-meet-front-e2e`) — see **Running Playwright**.
- If a gate is clean and there is nothing for the author to change, **do not** post a prose process wrap-up to the card. The **Evidence table** still applies when the trigger says to write it.
- On colleague review, do **not** dump gap / mutation / coverage **findings lists** onto the card during **reviewer-fix** (those stay in chat). Include author-facing findings when bouncing to 'Corrigir' for a failure outside those three gates — see **Project content (gap / mutation / coverage)** under **Colleague review outcome**. The **Evidence table** on Pass or Corrigir bounce is separate and **required** (see below).

Recommend the next prompt **only in the Cursor chat** report.

**No premature commit hints:** after `implementation.md` / `correction.md` (and any gate before `pre-qa.md`), do **not** suggest committing, pushing, or opening a PR for the product repos. Say only the next workflow prompt (`next prompt` / coverage / mutation as applicable). Product commit/push/PR is owned by **`pre-qa.md`** once the handoff stack for that round has finished.

## Card media analyses (meta-repo)

Image/video/audio analyses under `televisao/cards/{CARD_CODE}/` are written to disk during the media pass. **Do not** commit or push them in `implementation.md`, `correction.md`, or mid-media-pass in colleague/production review.

| When | Who commits/pushes |
| --- | --- |
| Develop handoff | `pre-qa.md` §4.3 (required if those paths are dirty) |
| Colleague review | Closing meta step of that prompt (with private e2e when applicable) |
| Production review | Closing meta step of that prompt |

Same rule for Olie / Locav card folders and their media skills. Local `.md` reuse still applies before the push.
