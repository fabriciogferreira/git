# Workday

Use this at the start of the day, and again whenever the current card is no longer the next action. Text inside single quotes is a board label or a field name. Do not rename it.

If MCP, requests, shell, Docker, or other tooling this prompt assumes will work **fails or stalls too long**: stop, report the objective error, and treat it as a signal that **this prompt needs updating**. Do not silently work around it. Exception: `olie-flow-ai` `needsAuth` while the Cursor desktop already shows that server authenticated is **MCP auth** in the shared workflow policy. Do not call `mcp_auth` and do not ask the user to sign in again. Shared modules: `workflow-policy/tools.md` (MCP auth / tooling failures) · index `workflow-policy.md`.

This paste is **only the workday order**. Do not invent a full implementation or review workflow here. When a stage needs execution, open the matching file under `~/git/olie/prompts/` (or wait for the user to paste it).

Resolve the live board labels and IDs through OlieFlowAi as described in `~/git/olie/prompts/workflow-policy/board.md`. The labels below are examples, not a substitute for the live funnel.

## Order

1. Review colleagues' cards in 'QA/CR'.
2. Review cards in 'Revisão de Produção'.
3. Only then develop: continue a card already in progress, or take the next card from 'Não iniciado'.

Do not start development while a card is waiting in step 1 or step 2.

## Board

| Stage | Who acts | What happens |
| --- | --- | --- |
| 'Não iniciado' | Tech lead places the card. You take it when it is your turn to develop. | The field 'atribuído a' says who must solve it. |
| 'Em progresso' | You | Execute the card. |
| 'QA/CR' | A teammate, or you when the card is a colleague's | Quality review before a tech lead sees it. Manager Card Spec (+ Gap when any product/test repo changed; Coverage/Mutation when backend; and Tests), then paste `colleague-review.md`. Classifies findings (`tests_only` / `simple_fix` / `product_change`). Product fail → Corrigir with **Testes esperados**; reviewer may close only tests/simple fixes then ask for gates. Records Pass, Corrigir, or reviewer-fix; does not move. `finalize` applies it: Pass → commit dirty + Format + push → 'Validação'; fail → move-only 'Corrigir'. |
| `changes-requested` (normally 'corrigir ou melhorar') | The person who owns the card | The review failed. Fix it. |
| 'validação' | Tech lead | Approve or send it back. Use `~/git/olie/prompts/validation.md`. |
| 'Revisão de Produção' | You, once the change is in production | Confirm production behavior. Local success is not enough. The review records Pass, Fail, or Blocked and does not move. `finalize` applies a Pass → 'concluído' or a Fail → 'corrigir'. |
| 'concluído' | — | `finalize` after a production Pass. |

## 1. Colleague QA/CR

Review cards sitting in 'QA/CR' that belong to colleagues. Use `~/git/olie/prompts/colleague-review.md`. Do not open a pull request on a company repository for them.

For each colleague card in 'QA/CR': run manager **Prepare** (starts the execution), **Card Spec** (and **Gap** when any product/test repo changed, **Coverage** / **Mutation** when backend, plus **Tests**), then paste `~/git/olie/prompts/colleague-review.md`. That coordinator:

1. Reads the Card Spec dump (`olie/cards/<CODE>/`); does not MCP-rebuild.
2. Runs `colleague-review-core.md` (product review + e2e + finding classes), then Gap seed, then classifies.
3. **Corrigir branch** (Core Fail / `product_change`): findings + mandatory **Testes esperados** (Gap/Coverage/Mutation expectations); no product fix by reviewer. **Reviewer branch** (`tests_only` / `simple_fix`): plan → commit tests/simple fixes → ask you for Coverage → Mutation → Tests → Typecheck (agent does not measure).
4. Prints one scoreboard and applies **Colleague review outcome** in `workflow-policy/gates.md`. Do not approve PRs and do not move. The user sends `finalize` (`~/git/olie/prompts/finalize.md`):
   - Pass → the Finalize script approves the open PRs and moves to 'Validação'. Phase B only confirms `approvals`. Do not `gh pr review`.
   - Fail (product) → move to 'Corrigir' (author uses the test packet).
   - Reviewer-fix: core Pass but gates still open → stay 'QA/CR'.

## 2. Production review

Review cards in 'Revisão de Produção' that are already in production with `~/git/olie/prompts/production-review.md`. For each: run manager **Prepare** (starts the execution), **Card Spec**, then paste the production-review prompt. Order inside that prompt: **plan** (prefer Caderno **Como validar em produção**) → **deploy gate** → **setup scenario on gui1** (reviewer creates funnel/automation/card as needed) → verify → evidence table. Credentials: **Production verification** in `~/git/olie/prompts/workflow-policy/host.md` (env file, not the prompt).

## 3. Choose a card

After steps 1 and 2:

- If you already have a card in 'Em progresso', continue that card.
- Otherwise take a card from 'Não iniciado'. A card whose 'atribuído a' is you comes before any card with 'atribuído a' empty.
- Do not take a card assigned to someone else.

Execute the card with `~/git/olie/prompts/implementation.md` (that prompt moves 'Não iniciado' → 'Em progresso' when needed).

## 4. Hand off (your card in 'Em progresso')

After implementation (or correction) on the card:

1. **Implementation validation** — `~/git/olie/prompts/implementation-validation.md` (reviewers only; no full suite; no PRs/forms/commits required).
2. **Test gap analysis** (any product or test repo the card changed: `api-main`, fronts, backoffice, landing, websocket, `olie-front-tests`) — user runs **Gap** in `~/git/manager.sh` (needs Card Spec); agent follows `~/git/olie/prompts/test-gap-analysis.md` on the seed. Skip only when no such repo changed. Close listed gaps before coverage / PRs.
3. **Coverage testing** (personal, only if the card changed `api-main`) — user runs **Coverage** in `~/git/manager.sh`; agent follows `~/git/olie/prompts/coverage-testing.md` on `latest.json` (implement gaps only). Skip when no backend (or no `app/` PHP). Do not open mutation / Tests parallel / finalize while the artifact is `needs_work`.
4. **Mutation testing** (personal, only if the card changed `api-main`) — user runs **Mutation** in `~/git/manager.sh`; agent follows `~/git/olie/prompts/mutation-testing.md` on `latest.json`. Skip when no backend. Do not open Tests parallel / finalize while the artifact is `needs_work`.
5. **Tests** (any repo the card changed: `api-main` Pest, fronts/backoffice/landing/websocket lint+typecheck+tests, e2e) — user runs **Tests** in `~/git/manager.sh`; agent follows `~/git/olie/prompts/tests-parallel.md` on `latest.json` only if red or on `i run`.
6. **Typecheck** — user runs **Typecheck** in `~/git/manager.sh`; agent follows `~/git/olie/prompts/typecheck.md` and fixes only the findings in the artifact. The agent does not run PHPStan, `vue-tsc`, or `tsc`.
7. **Finalize** — after manager **Typecheck**, your `i run` makes the agent write `pre-qa-docs.json` + `finalize-commits.json` and **run `finalize.md` Phase A automatically** (no second paste). Same Author exit for **implementation and correction**. The agent then says **`Pode rodar o script Finalize`** (or lists blockers). You run manager **Finalize** once (behavior commit + Format commit + push tip + PRs + checklist + move to 'QA/CR'); agent does Phase B on the artifact. When any product/test repo changed: Gap first; when backend also changed: Coverage → Mutation; then Tests → Typecheck (manager green) before that `i run`.

Colleague 'QA/CR' uses `~/git/olie/prompts/colleague-review.md`.

Board **'validação'** (tech lead, after colleague QA/CR) uses `~/git/olie/prompts/validation.md` — PRs, forms, and handoff readiness. Do not use it right after implementation.

- Tech lead approves: the card goes to 'Revisão de Produção'.
- Tech lead rejects: the card returns to 'corrigir' ou melhorar.

## 5. Fix loop

When your card is in `changes-requested`, run manager **Prepare** (moves to `in-progress`) then follow `~/git/olie/prompts/correction.md`. That prompt does not move the card.

Then hand it off with `finalize` to 'QA/CR' again (same Author script as implementation: commit + Format + push + PR). Repeat until the card leaves 'corrigir' ou melhorar toward 'validação', and the tech lead sends it to 'Revisão de Produção'.

## 6. Production

When the card reaches 'Revisão de Produção' and the change is in production, review it as in step 2 (plan → deploy → evidence). That prompt records Pass, Fail, or Blocked. `finalize` moves a Pass to 'concluído' or a Fail to 'corrigir'.

## Several cards at once

The Opbed Job page (`/job`) starts project executions from `board_executions`, one card at a time, for each card's 'Tempo que eu acho'. This chat does not call that request. It does not replace steps 1–6 for a normal single card.

## Out of scope

- Do not skip colleague 'QA/CR' or 'Revisão de Produção' to start a new card.
- Do not move a card to 'validação', 'concluído', or 'Revisão de Produção' except by `finalize` after the matching verdict.
- Do not implement during a review pass. Related-improvements discovery (`~/git/olie/prompts/recommendation.md`) only applies while executing a card, and only when that prompt is in use.

## Done when

The report says which queue you worked, which card you touched, which stage it is in now, and whether production was actually checked. If a queue was empty, say so.
