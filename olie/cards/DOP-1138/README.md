# Card dump — DOP-1138

Agent: read these files instead of calling get-project / notebook / media MCP.

- [project.slim.json](./project.slim.json) — **slim** board identity (id, code, name, description, parent_id, current step, docs form)
- [project.md](./project.md) — human view of the slim payload
- [notebook/index.md](./notebook/index.md) — Caderno tree + pages
- [media.md](./media.md) — timeline (`filter=default`)
- `pre-qa-docs.json` — written by **implementation** before manager Pre-QA (answers for form 762)

Parent (`parent_id`): re-run Card Spec (`workvm-olie-card-dump --with-parent`) to dump the parent folder too.
