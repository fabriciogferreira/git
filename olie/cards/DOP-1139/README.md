# Card dump — DOP-1139

_Generated 2026-12-15T17:15:34-03:00 by `workvm-olie-card-dump` / manager **Card Spec**._

Agent: read these files instead of calling get-project / notebook / media MCP.

- [project.slim.json](./project.slim.json) — **slim** board identity (id, code, name, description, parent_id, children, current step, tags N:N funnel, docs form)
- [project.md](./project.md) — human view of the slim payload
- [notebook/index.md](./notebook/index.md) — Caderno tree + pages
- [media.md](./media.md) — timeline (`filter=default`)
- [prs.md](./prs.md) — PRs linkados: reviews, threads, comentários, `mergeable`/`mergeStateStatus` e checks das Actions (via `gh`), com `- local:`
- `prs-status.json` — `resolvido` gravado pela correção; o dump reaplica e não apaga
- `pre-qa-docs.json` — written by **implementation** before manager Finalize (answers for form 762)

- Parent dump: [`../DOP-1134/`](../DOP-1134/)
