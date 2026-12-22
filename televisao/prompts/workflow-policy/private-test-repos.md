# Private test repositories (branch per card)

## Problem

Private front suites used to live only inside the workvm **meta-repo** tip
(`televisao/televisao-front-e2e`, `televisao/televisao-meet-front-e2e`). Every
host-card shared the same commit. When one card changed a route or expectation,
**Tests** went red on cards still on the old contract — and the reverse after
updating the shared tip.

## Direction

1. Extract each suite into a **private GitHub repo owned only by you**
   (`fabriciogferreira/…`). Do **not** transfer to `TelevisaoHope` or share with
   the company org — product stays in company remotes; this suite is personal.
2. Use **branches** aligned with product card branches.
3. Host-card ensure / manager Tests check out the matching suite branch. If
   that branch does not exist yet, create it locally from `main` — do **not**
   leave reviewer work on `main`.

Repos:

| Product repo | Private suite repo | Host-card folder |
| --- | --- | --- |
| `televisao-front` | `fabriciogferreira/televisao-front-tests` | `televisao-front-e2e` |
| `televisao-meet-front` | `fabriciogferreira/televisao-meet-front-tests` | `televisao-meet-front-e2e` |

## Naming

Pattern: `{project}-{repository}-{scope}` with `scope = tests`.

If `{repository}` already includes the project prefix, **do not** double it:

| Wrong | Correct |
| --- | --- |
| `televisao-televisao-front-tests` | `televisao-front-tests` |

Docker **service** names on the card (`televisao-front-e2e`, …) stay for
compatibility; they are not the GitHub repo name. Local folder names also stay
`televisao-*-e2e` so compose / MCP / Tests keep working.

## Branch convention

| Situation | Suite branch |
| --- | --- |
| Card `feature/tv-274-…` | same name on the private suite |
| No suite branch yet | create local card branch from `main` |
| After product merge / card Concluído | merge suite branch → `main` (see auto-merge) |

Do **not** put private suite paths, Playwright meta, or this repo name on company
PR bodies / Caderno / card content.

## Auto-merge on host-card purge (login destroy)

When login/`project-start` runs **purge-done** (`lib/host_card_purge_done.py`):
cards in **Concluído** for ≥ N days (default **10**) are destroyed locally.
That is also the hook to fold private suite branches into `main`.

Hook point + TODO in `lib/host_card_purge_done.py`
(`merge_private_test_branches_for_card`). Implementation still pending.

## Migration status (Televisão)

| Step | Status |
| --- | --- |
| Create private repos `televisao-front-tests` / `televisao-meet-front-tests` | Done |
| Push migrated tree from meta + Vitest `unit/` | Done |
| Remove versioned fake tree from meta; path is a **clone** | Done (folder still `televisao-*-e2e`) |
| Document naming + branch idea | This file + suite `README.md` |
| Host-card checkout suite branch = product card branch | Done (ensure) |
| `post-clone` / ensure always clones these remotes | Done |
| Finalize commit + push suite tip (no company PR) | Done (`lib/pre_qa`) |
| Purge-done auto-merge suite branch → `main` | **TODO** (hook stubbed) |

Agents write specs in the **clone** at the card workspace
`televisao-front-e2e` / `televisao-meet-front-e2e`. Never re-version the suite
inside meta.

**Finalize (manager):** when a suite clone is dirty, Phase A must include that
folder name in `finalize-commits.json`. If the clone is still on `main`,
Finalize checks out the card branch, then **commits + pushes** that tip (same
card branch name). It does **not** open a company PR. A Validação re-run after
a Pass that skipped this commit repairs leftover dirty suite work. Path
resolution prefers the card meta clone
(`worktree/git/televisao/televisao-*-e2e`).

## Related

- Private E2E policy: `workflow-policy/host.md`, `frontend-testing.md`
- Olie pilot: `~/git/olie/prompts/workflow-policy/private-test-repos.md`
