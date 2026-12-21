# Workday

Use this at the start of the day, and again whenever the current card is no longer the next action. Text inside single quotes is a board label or a field name. Do not rename it.

If MCP, requests, shell, Docker, or other tooling this prompt assumes will work **fails or stalls too long**: stop, report the objective error, and treat it as a signal that **this prompt needs updating**. Do not silently work around it. Exception: `olie-flow-ai` `needsAuth` while the Cursor desktop already shows that server authenticated is **MCP auth** in the shared workflow policy. Do not call `mcp_auth` and do not ask the user to sign in again. Shared detail: `~/git/televisao/prompts/workflow-policy/tools.md`.

This paste is **only the workday order**. Do not invent a full implementation or review workflow here. When a stage needs execution, open the matching file under `~/git/televisao/prompts/` (or wait for the user to paste it).

Resolve the live board labels and IDs through OlieFlowAi as described in `workflow-policy.md` → `workflow-policy/board.md`. The labels below are examples, not a substitute for the live funnel.

## Order

1. Review colleagues' cards in 'QA/CR'.
2. Review cards in 'Revisão de produção'.
3. Only then develop: continue a card already in progress, or take the next card from 'Não Iniciado'.

Do not start development while a card is waiting in step 1 or step 2.

## Board

| Stage | Who acts | What happens |
| --- | --- | --- |
| 'Não Iniciado' | Tech lead places the card. You take it when it is your turn to develop. | The field 'atribuído a' says who must solve it. |
| 'Em andamento' | You | Execute the card. |
| 'QA/CR' | A teammate, or you when the card is a colleague's | Quality review before a tech lead sees it. Paste `colleague-review.md` once (dispatcher): core always; Gap when any product/test repo changed; mutation + coverage when backend changed. Move to 'Corrigir' only on colleague-core (or non-test-gate) fail; gap/mutation/coverage alone → reviewer may fix in chat. Full pass: PRs approved/merged and status 'Revisado'. |
| `changes-requested` (normally 'Corrigir') | The person who owns the card | The review failed. Fix it. |
| 'Validação' | Tech lead | Approve or send it back. Use `~/git/televisao/prompts/validation.md`. |
| 'Revisão de produção' | You, once the change is in production | Confirm production behavior. Local success is not enough. After the report, ask yes/no before moving to 'Concluído' (pass) or 'Corrigir' (fail). |
| 'Concluído' | — | Production review passed and the user allowed the move. |

## 1. Colleague QA/CR

Review cards sitting in 'QA/CR' that belong to colleagues. Use `~/git/televisao/prompts/colleague-review.md`. Do not open a pull request on a company repository for them.

For each colleague card in 'QA/CR', paste **once** `~/git/televisao/prompts/colleague-review.md`. That dispatcher:

1. Bootstraps the card/branches and detects backend touch.
2. Launches in parallel: `colleague-review-core.md` (always), plus `test-gap-analysis.md` when any product/test repo changed, plus `mutation-testing.md` and `coverage-testing.md` when the card changed `televisao-api`.
3. Waits for every applicable gate, prints a scoreboard (what ran / passed / failed / skipped).
4. Applies the funnel outcome (**Colleague review outcome** in `~/git/televisao/prompts/workflow-policy/gates.md`):

- Move to 'Corrigir' only after all applicable gates finished **and** colleague core failed (or any failure outside test-gap / mutation / coverage).
- Reviewer-fix path: core Pass but gap/mutation/coverage reported work → stay 'QA/CR'; reviewing user may fix in chat.
- Full pass (colleague passed; gap/mutation/coverage skipped or clean): mark approved PRs (`gh pr review --approve`), merge when all approved, set status 'Revisado'.

Do not paste gap or mutation separately after the dispatcher unless a gate was blocked and the user asks to retry that gate.

## 2. Production review

Review cards in 'Revisão de produção' that are already in production with `~/git/televisao/prompts/production-review.md`. For each: run manager **Prepare** (starts the execution), **Card Spec**, then paste the production-review prompt. Order: **plan** (prefer Caderno **Como validar em produção**) → **deploy gate** → verify → evidence.

## 3. Choose a card

After steps 1 and 2:

- If you already have a card in 'Em andamento', continue that card.
- Otherwise take a card from 'Não Iniciado'. A card whose 'atribuído a' is you comes before any card with 'atribuído a' empty.
- Do not take a card assigned to someone else.

Execute the card with `~/git/televisao/prompts/implementation.md` (that prompt moves 'Não Iniciado' → 'Em andamento' when needed).

## 4. Hand off (your card in 'Em andamento')

After implementation (or correction) on the card:

1. **Related improvements** — `~/git/televisao/prompts/recommendation.md` (analysis only; do not implement suggestions in that paste).
2. **Implementation validation** — `~/git/televisao/prompts/implementation-validation.md` (code only; no PRs/forms/commits required). Run it after the recommendation paste.
3. **Test gap analysis** (any product/test repo the card changed) — user runs **Gap** in `~/git/manager.sh`; agent follows `~/git/televisao/prompts/test-gap-analysis.md` on the seed. Skip only when no such repo changed. List missing use cases in chat (close before coverage / PRs).
4. **Coverage → mutation → Pest parallel** (only if `televisao-api` changed) — `coverage-testing.md`, then `mutation-testing.md`, then `tests-parallel.md`.
5. **Tests → Typecheck → Finalize** — after validation and, when any product/test repo changed, after Gap (plus coverage → mutation when `televisao-api` changed): user runs manager **Tests** then **Typecheck**; agent follows `tests-parallel.md` / `typecheck.md`, then `finalize.md` Phase A. Manager **Finalize** commits, formats, opens PRs, and **manager Finalize moves the card to 'QA/CR'**. The Televisão funnel has no step checklists; do not mark 'Pull request created'.

Colleague 'QA/CR' uses `~/git/televisao/prompts/colleague-review.md`.

Board **'Validação'** (tech lead, after colleague QA/CR) uses `~/git/televisao/prompts/validation.md` — PRs, forms, and handoff readiness. Do not use it right after implementation.

- Tech lead approves: the card goes to 'Revisão de produção'.
- Tech lead rejects: the card returns to 'Corrigir'.

## 5. Fix loop

When your card is in `changes-requested`, follow `~/git/televisao/prompts/correction.md`. That prompt moves it to `in-progress` and applies the review fixes.

Then hand it off to 'QA/CR' again. Repeat until the card leaves 'Corrigir' toward 'Validação', and the tech lead sends it to 'Revisão de produção'.

## 6. Production

When the card reaches 'Revisão de produção' and the change is in production, review it as in step 2. That prompt asks yes/no before moving to 'Concluído' (pass) or 'Corrigir' (fail).

## Out of scope

- Do not skip colleague 'QA/CR' or 'Revisão de produção' to start a new card.
- Do not move a card to 'Validação' or 'Revisão de produção' on your own approval.
- Do not implement during a review pass. Related-improvements discovery (`~/git/televisao/prompts/recommendation.md`) runs after implementation or correction and before implementation-validation. Do not implement its suggestions in that paste.

## Done when

The report says which queue you worked, which card you touched, which stage it is in now, and whether production was actually checked. If a queue was empty, say so.
