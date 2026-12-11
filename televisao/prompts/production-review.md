# Production Review

Card `{{ code }}` in logical `production-review`. Verify on the **hosted preview** — local is not evidence.

Tooling fail → stop + chat commands (`workflow-policy/tools.md`) — treat it as a signal that **this prompt needs updating**. MCP auth: no `mcp_auth`. **Do not** `@` ledgers / whole `workflow-policy/` tree.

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

1. Assume host-card **open** (no re-`ensure`). Manager **Prepare** on 'Revisão de produção' starts the execution — do not start one from chat.
2. **Card Spec** at `televisao/cards/{{ code }}/` required. Missing → **stop**. Read `project.md` + `notebook/`.
3. Media from dump + analyses; never post analysis to card; commit at close.
4. Use hosts/accounts above. No customer credentials. Do not repeat passwords in the report.

**Re-run budget:** one verdict per deploy (`workflow-policy/gates.md`).

## Plan (chat, before preview)

From Card Spec: prefer the Caderno page titled exactly **`Como validar em produção`**, then `project.md` / other notebook / PR bodies / relevant media. List **3–7 acceptance criteria** in chat. Do **not** open the preview until that list is written.

For each criterion note the **surface**:

- **UI** — observable on Dashboard / Meet flows
- **API/state** — no dedicated UI → prove via the UI that exposes it, or **Blocked** if nothing on the preview can show the behavior (do not Pass on “page loads”)

## Deploy gate

Confirm the card’s change is **on the hosted preview** (merged PR tip + behavior visible, or equivalent). Merged but not live → **Blocked** (not Fail). Local/host-card success is not deploy proof.

## Verify / Result

Execute the plan on the preview. Per criterion: URL/area, action, expected vs observed (redact). Happy-path browsing without the plan is not a Pass.

Pass → every planned criterion ok + deploy confirmed → Concluído. Fail → Corrigir. Blocked → missing access/data/deploy/observable surface. Write `televisao/cards/{{ code }}/review-outcome.json` with `{"version":1,"result":"pass"}` or `"fail"` (Blocked: do not write pass or fail). Do not move. The user runs manager **Finalize**. After a pass artifact, leave the host-card in place; login `purge-done` destroys it later. Evidence — **Production review** template in `workflow-policy/evidence.md`. Meta commit analyses at close.
