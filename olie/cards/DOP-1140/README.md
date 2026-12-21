# Card dump — DOP-1140

_Generated 2026-12-21T09:12:36-03:00 by `workvm-olie-card-dump` / manager **Card Spec**._

Agent: read these files instead of calling get-project / notebook / media MCP.

- [project.slim.json](./project.slim.json) — **slim** board identity (id, code, name, description, parent_id, children, current step, tags N:N funnel, docs form)
- [project.md](./project.md) — human view of the slim payload
- [notebook/index.md](./notebook/index.md) — Caderno tree + pages
- [media.md](./media.md) — timeline (`filter=default`); Olie **Branch** is the latest `Campo Branch` / `[Gerador de branch]` event
- [cited.md](./cited.md) — stage summary of cards cited in this Caderno/description (one hop)
- [prs.md](./prs.md) — PRs linkados: reviews, threads, comentários, `mergeable`/`mergeStateStatus` e checks das Actions (via `gh`), com `- local:`
- `prs-status.json` — `resolvido` gravado pela correção; o dump reaplica e não apaga
- `pre-qa-docs.json` — written by **implementation** before manager Finalize (answers for form 762)

- Parent dump: [`../DOP-1134/`](../DOP-1134/)
