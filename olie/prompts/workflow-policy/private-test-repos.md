# Private test repositories (branch per card)

## Problem

Private front suites used to live only inside the workvm **meta-repo** tip
(`olie/olie-front-tests`, legacy `olie-e2e`). Every host-card shared the same
commit. When one card migrated API/front routes (e.g. funnel REST on DOP-1291)
and updated expectations, **Tests** went red on cards still on the old
contract — and the reverse after updating the shared tip.

## Direction (Olie pilot)

1. Extract the suite into a **private GitHub repo owned only by you**
   (`fabriciogferreira/…`). Do **not** transfer to `olie-ai` or share with the
   company org — product stays in company remotes; this suite is personal.
2. Use **branches** aligned with product card branches.
3. Host-card ensure / manager Tests check out the matching suite branch. If
   that branch does not exist yet, create it locally from `main` — do **not**
   leave reviewer work on `main`.

Pilot repo: **`fabriciogferreira/olie-fronts-tests`** (Playwright + Vitest for
`olie-fronts`).

## Naming

Pattern: `{project}-{repository}-{scope}` with `scope = tests`.

If `{repository}` already includes the project prefix, **do not** double it:

| Wrong | Correct |
| --- | --- |
| `olie-olie-fronts-tests` | `olie-fronts-tests` |

Examples:

| Product repo | Private suite repo |
| --- | --- |
| `olie-fronts` | `olie-fronts-tests` |
| `televisao-front` (later) | `televisao-front-tests` |

Docker **service** names on the card (`olie-e2e`, …) can stay for compatibility;
they are not the GitHub repo name.

## Branch convention

| Situation | Suite branch |
| --- | --- |
| Card `feature/DOP-1291-…` | same name on `olie-fronts-tests` |
| No suite branch yet | create local card branch from `main` |
| After product merge / card Concluído | merge suite branch → `main` (see auto-merge) |

Do **not** put private suite paths, Playwright meta, or this repo name on company
PR bodies / Caderno / card content (same rule as today’s Private E2E policy).

## Auto-merge on host-card purge (login destroy)

When login/`project-start` runs **purge-done** (`lib/host_card_purge_done.py`):
cards in **Concluído** for ≥ N days (default **10**) are destroyed locally.
That is also the hook to fold private suite branches into `main`.

### Intended behaviour

1. Same gate as purge (Concluído ≥ N days; skip dirty / errors as today).
2. For each private test repo of that project (pilot: `olie-fronts-tests`),
   look for a remote branch with the **same name** as the product card branch
   (or containing the card `CODE` if the exact name is missing).
3. Try merge into the suite **`main`**: prefer **ff-only**; otherwise a clean
   merge commit. Do **not** force-push.
4. On success: delete the remote feature branch.
5. On conflict / push failure: **log and continue** — never block destroy of
   the host-card.
6. Optional later: only merge if the product branch already landed on
   `develop`/`main` (avoids promoting suite contract before product).

### Status

Hook point + TODO in `lib/host_card_purge_done.py`
(`merge_private_test_branches_for_card`). Implementation still pending.

## Migration status (Olie)

| Step | Status |
| --- | --- |
| Create private repo `fabriciogferreira/olie-fronts-tests` | Done |
| Push migrated tree from meta | Done |
| Remove versioned fake tree from meta; path is a **clone** | Done (path still `olie/olie-front-tests` for SB_E2E) |
| Document naming + branch idea | This file + suite `README.md` |
| Host-card checkout suite branch = product card branch | Done (ensure; fallback `main`) |
| `CLONE_REPOS` / ensure always clones this remote | Done (`post-clone` + host-card ensure) |
| Finalize commit + push suite tip (no company PR) | **Done** (`lib/pre_qa`) |
| Purge-done auto-merge suite branch → `main` | **TODO** (hook stubbed) |

Agents write specs in the **clone** at `olie/olie-front-tests` (remote
`fabriciogferreira/olie-fronts-tests`). Never re-version the suite inside meta.

**Finalize (manager):** when the suite clone is dirty, Phase A must include an
`olie-front-tests` entry in `finalize-commits.json`. If the clone is still on
`main` (card branch not created yet), Finalize checks out the card branch,
then **commits + pushes** that tip (same card branch name). It does **not**
open a company PR, toggle checklist, fill PR forms, or approve — the suite
stays personal. A Validação re-run after a Pass that skipped this commit
repairs leftover dirty suite work. Path resolution: `worktree/olie-front-tests`
or `worktree/git/olie/olie-front-tests` (see `lib/pre_qa/plan.py`).

## Related

- Private E2E policy (paths, tiers): `workflow-policy/host.md`, `frontend-testing.md`
- Why Tests failed on DOP-1291: front/API REST vs suite still on old routes in the shared tip
