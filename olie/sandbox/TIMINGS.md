# Timings — Olie sandbox / manager gates

Problema: o wall-clock do Coverage/Mutation/Pest some no chat; benches
dispersos no `HISTORICO.md` não mostram a fração bootstrap vs Pest. Este
arquivo é o log append-only de medições com breakdown, para não redescobrir
o gargalo a cada card.

Como medir: mtimes do artefato XDG (`plan.json` → `pest/batch-*.log` →
`latest.json`) + `Duration:` nos `batch-N.log` + narrativa do terminal do
manager. Não inventar segundos sem fonte.

Formato de cada entrada: card, gate, data, tip, wall, tabela de fases,
notas. Entradas novas **no topo** (depois deste cabeçalho).

---

## 2026-12-04 — Coverage DOP-1300 (pool frio, 2 jobs)

- **gate:** manager Coverage (`workvm-host-card-coverage`)
- **host:** jarvis host-card `olie-dop-1300`
- **tip:** `fba4a29e` (detached; working tree dirty sync’d)
- **artefato:** `~/.local/share/project-card-manager/coverage/olie/dop-1300/`
  (`20261204-211311`, `measured_at` 2026-12-04T21:14:43-03:00)
- **plan:** 14 app files, `batches=2`, warm pool Via-batch
- **jobs:**
  - batch-0 `cov-dop-1300-0`: MCP + CRUD Via → Pest **16 passed / 2.44 s**
  - batch-1 `cov-dop-1300-1`: MCP Via only → Pest **8 passed / 1.24 s**
- **wall:** ~**92 s** (`plan.json` 21:13:12 → `latest.json` 21:14:44)

| Fase | Tempo (aprox.) | % wall | Fonte |
| --- | ---: | ---: | --- |
| Bootstrap 2 sandboxes (worktree, compose, MySQL provision, testing-db-cache import ×4 schemas, syncs) | ~84 s | ~91% | gap plan→job start ~21:14:36 |
| `pest --coverage` (paralelo; Duration max) | ~2.5 s | ~3% | `batch-0.log` / `batch-1.log` |
| Score + gravar JSON/MD | ~1 s | ~1% | mtime logs → `latest.json` |

### O que engordou o bootstrap

1. Pool **frio** `cov-dop-1300-{0,1}` (create + compose `profile=mutation`).
2. Primeiro **import** do `testing-db-cache` nos 4 DBs novos (hit no `.sql.gz`,
   ainda paga mysql import; re-ensure depois já skip).
3. **Sync** host-card → sandbox repetido várias vezes por slot.
4. Via MCP **rodada 2×** (batch-0 e batch-1) — wall paralelo, custo CPU/DB extra.
5. Tentativa de worktree `olie-fronts` no tip do api-main →
   `fatal: invalid reference` + `ln node_modules` falhou (ruído, não usado pelo Pest).

### O que *não* foi o gargalo

- Pest filtrado quente (~1–2 s).
- MySQL shared `hc-olie-data` já Running.
- Compose start do app (~0.7 s/container).
- Dump da tabela PCOV (~180 KB de log, Total 1.3–1.7%) — I/O de log, não Duration.

### Conclusão desta medição

~9/10 do wall = **sandbox + DB + sync**, não cobertura de código. Re-run com
slots already ready + cache skip deve cair para dezenas de segundos; o
primeiro Coverage do card paga o create completo.

Score do run: `needs_work` (8 pass / 6 fail) — fora do escopo deste log.
