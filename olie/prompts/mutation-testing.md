# Mutation testing (agent)

Personal WorkVM stack for **in-scope mutation** on `api-main`. Skip when there is no backend.

**You do not measure.** The user runs **Mutation** in `~/git/manager.sh` (→ `actions/mutation.sh` → `bin/workvm-host-card-mutation`, default one sandbox `--jobs auto`, **packed** mutate: suite `workvm-mutation` + sandbox-only `mutates()` + Pest `--mutate --parallel` = min(nproc-1, 22); sandbox com mem 15g). Mutants stay on **changed executable lines ∩ covered**. That writes the artifact; you only **read it** and, if needed, **tighten tests** (or record true `equivalent`s).

Contract: `~/git/lib/mutation/ARTIFACT.md`  
**Do not** `@` / Read ledger stubs or the XDG ledger for planning — Agent source: `latest.json` only. Manager upserts **pass** rows; for true `equivalent`s the agent upserts via bridge (below), never a sandboxed Path write to XDG.  
Gates: score **in-scope** mutants only (diff hunks). All killed or zero in-scope → `100%`. Behavior-preserving survivors → `equivalent` with mutation ids + why. Do not change production only for mutation. Do not commit temporary `mutates()` / `covers()`. Do not open a PR whose purpose is mutation testing. Pest class-wide `%` may stay below 100% — that is OK.

## What the user does

1. Manager → **Mutation** → project `olie` → card.
2. Script: change-set `*Test.php` → dump/check `mutate/changed-lines.json` → reapply `patch_mutate_plugin.py` on the Pest vendor → packed `pest --mutate --covered-only --parallel` with `WORKVM_MUTATION_CHANGED_LINES` (explicit opt-out `WORKVM_MUTATION_PACK=0` → one `--class` per run with `_by_class` dedupe) → score in-scope UNTESTED from `packed.log` / mutate logs → `latest.json` / upsert **pass** rows. The plugin mutates only covered lines that the card diff changed. Missing/invalid JSON, or a mutate-plugin patch that cannot apply, abort the measure — no fallback to mutating the whole file. `--all` / `WORKVM_MEASURE_ALL=1` skips the JSON filter and keeps stock `--covered-only` on the covered tree. Inject=0, orphan FQCNs, or pack exit ≠ 0 abort as `blocked` — no automatic `--class` fallback; fix the error and remesure. Pest already runs the initial suite and skips mutate on exit ≠ 0; a red/incomplete packed run is `blocked`, never `pass`. First-run replay: `--ignore-ledger` / `WORKVM_IGNORE_LEDGER=1` (also `manager.sh --ignore-ledger`) — no `skip_sha`; pass still upserts.
3. User pastes the path (or asks you to open it).

Default artifact:

```
~/.local/share/project-card-manager/mutation/olie/<code-lower>/latest.json
```

After the user says they ran Mutation (`i run` / pasted path): **confirm a new run** before remediating — `measured_at` / a newer `YYYYMMDD-HHMMSS/` under that folder must be fresher than the previous artifact. Same `measured_at` + no new dir = measure did not start (manager aborted or was not started); do not treat docker `unhealthy` on mut `app` (`sleep infinity`) as the blocker — that was image HEALTHCHECK noise (fixed in `olie/sandbox/compose.slim.yml`).

Infra mutate logs (`notes` / `agent_action` with **job run / ensure_running / subnet pool**, or text `job run sem id` / `fully subnetted`): **do not edit tests**. Ask the user to re-run **Mutation** — create/ensure reclaim foreign `mut-*`/`cov-*` warm pools when the Docker address pool is exhausted. Same for “no Pest summary” when the log is only infra. A packed suite with `Tests: N failed` and no `Mutations:` is **blocked** (initial suite red) — fix the test, then remesure.

Orphan `running_job` (manager/Cursor abort mid-job; sync ok then `pool: drop … running_job`): **do not edit tests**. The bin reclaims via `workvm-sandbox reclaim-orphan --force` on owned `mut-<code>-*` before mutate. If a stale slot still blocks: `workvm-sandbox reclaim-orphan --force mut-<code>-0` then remesure.

## What you do

1. Open `latest.json` (only after confirming it is the new measure).
2. If `status` is `pass` or `empty` → report clean; next handoff is manager **Tests**, then **Typecheck**, then `finalize.md`, when that owns the chain. Stop.
3. If `needs_work` / `error`:
   - If every blocked file is infra (subnet / ensure / job run sem id / no Pest summary with only infra log): stop and ask remesure Mutation — no test changes.
   - **Batch the whole remaining in-scope set in this turn.** Read every `in_scope_untested` on every `files[]` with `agent_action`. Prefer mutants on the diff hunks of the code this card changed or is reviewing. Do **not** drip one mutant, one `it()`, or one assertion per remesure. Do **not** chase Pest raw `%` or a percentage floor (`+1%` is a Coverage rule, not Mutation). Packed class-wide `%` may rise or stay below 100%; that is OK. The gate is zero in-scope survivors: killed, or true `equivalent`.
   - In the **same** turn, for those listed mutants:
     1. Add or tighten tests that kill every killable mutant. One focused batch in the failing `*Test.php` is enough; do not open a new overlapping save/HTTP test per remaining id.
     2. If a mutant is truly behavior-preserving, write markdown rows (`| \`tests/…\` | \`equivalent\` | … ids + sha:… |`) and upsert via the host bridge (silent sandbox cannot write XDG). Do not leave equivalents queued for a later cycle:

```bash
~/git/bin/workvm-host-card agent-host --project olie --code <CODE> -- \
  ledger-upsert --project olie --kind mutation --rows-file <path-in-workspace>
```

   - `--covered-only` is per mutant: after one neighbor is tested, the next measure may list a sibling mutator on the same line as UNTESTED. If the new list is only those neighbors, or UNTESTED on a line the suite already executes, classify killable vs equivalent and upsert equivalents. Do not add another similar test.
   - Equivalent is per test-file sha: do not mark a via fully `equivalent` while killable in-scope UNTESTED remain on that via.
   - Run the affected Pest files. Then ask for **one** Mutation remesure.
   - Do **not** create sandboxes, do **not** run `pest --mutate`, do **not** chase out-of-scope survivors or Pest raw `%`, do **not** `Path.write` the XDG ledger from the agent Shell.
4. Tell the user to re-run **Mutation** in the manager until `status=pass` (ledger sha match → `skip_sha`).

## Forbidden (agent)

- `workvm-sandbox create` / `job run` for this stack
- `vendor/bin/pest --mutate` / host-card mutate as a substitute for the manager
- Parallel subagent drain / “correct mutations” orchestration
- `--everything` or whole change-set pool on every file
- Drip-feeding one mutant, one `it()`, or one assertion per remesure to climb Pest raw `%`
- Running Pint or any formatter (even though `CLAUDE.md` / `AGENTS.md` mentions it) — manager **Format** owns formatting; if you think a format run is needed, ask the user in chat and wait for their answer
- Jumping to Tests / `finalize.md` while `latest.json` still has `fail` / `blocked` (unless the user explicitly skips mutation)

## Chat commands (this stack)

| Command | Do this |
| --- | --- |
| (user ran Mutation / pasted artifact) | Read `latest.json` and follow **What you do**. |
| `try again` | After they re-ran Mutation: read the new artifact and continue. |
| `skip mutation` | User opt-out: stop this stack. |
| `next prompt` | Only when latest artifact is `pass`/`empty` (or skip). Then tell the user to run **Tests** in the manager (develop handoff). |

Old commands `next mutation` / `correct mutations` mean: **user runs Mutation in the manager** (full drain). Do not re-enter the old sandbox loop.
