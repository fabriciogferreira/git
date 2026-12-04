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

1. Assume host-card **open** (no re-`ensure`).
2. **Card Spec** at `~/git/televisao/cards/{{ code }}/` required. Missing → **stop**.
3. Media from dump + analyses; never post analysis to card; commit at close.
4. Use hosts/accounts above. No customer credentials. Do not repeat passwords in the report.

**Re-run budget:** one verdict per deploy (`workflow-policy/gates.md`).

## Verify / Result

Primary + edges on preview. Pass → Concluído; Fail → Corrigir; Blocked → prerequisite. Write `televisao/cards/{{ code }}/review-outcome.json` with `{"version":1,"result":"pass"}` or `"fail"` (Blocked: do not write pass or fail). Do not move. The user runs manager **Finalize**. After a pass artifact: destroy + compose down. Evidence (`workflow-policy/evidence.md`). Meta commit analyses before destroy.
