# Mutation testing (agent)

Personal stack for **in-scope mutation** on `LocavApi`. Skip when there is no backend.

**You do not measure.** The user runs **Mutation** in `~/git/manager.sh` (→ `actions/mutation.sh` → `bin/workvm-host-card-mutation`, default one sandbox `--jobs auto`, **packed** mutate: suite `workvm-mutation` + sandbox-only `mutates()` + Pest `--mutate --parallel` = min(nproc-1, 22); sandbox com mem 15g). Mutants stay on **changed executable lines ∩ covered**. That writes the artifact; you only **read it** and, if needed, **tighten tests** (or record true `equivalent`s).

Contract: `~/git/lib/mutation/ARTIFACT.md`  
**Do not** `@` / Read ledger stubs for planning — Agent source: `latest.json` only. True `equivalent`s: `workvm-host-card agent-host … -- ledger-upsert` (never sandboxed Path write to XDG).  
Gates: score **in-scope** mutants only (diff hunks). All killed or zero in-scope → `100%`. Behavior-preserving survivors → `equivalent` with mutation ids + why. Do not change production only for mutation. Do not commit temporary `mutates()` / `covers()`. Do not open a PR whose purpose is mutation testing. Pest class-wide `%` may stay below 100% — that is OK.

## What the user does

1. Manager → **Mutation** → project `locav` → card.
2. Script: change-set `*Test.php` → dump/check `mutate/changed-lines.json` → reapply `patch_mutate_plugin.py` on the Pest vendor → packed `pest --mutate --covered-only --parallel` with `WORKVM_MUTATION_CHANGED_LINES` (explicit opt-out `WORKVM_MUTATION_PACK=0` → one `--class` per run) → score in-scope UNTESTED from `packed.log` / mutate logs → `latest.json` / upsert **pass** rows. The plugin mutates only covered lines that the card diff changed. Missing/invalid JSON, or a mutate-plugin patch that cannot apply, abort the measure — no fallback to mutating the whole file. `--all` / `WORKVM_MEASURE_ALL=1` skips the JSON filter and keeps stock `--covered-only` on the covered tree. PHPUnit vias cannot host `mutates()`; inject=0, orphan FQCNs, or pack exit ≠ 0 abort the run as `blocked` — no automatic `--class` fallback. Fix the error (convert the via to Pest, or set `PACK=0` on purpose) and remesure. Pest already runs the initial suite and skips mutate on exit ≠ 0; a red/incomplete packed run is `blocked`, never `pass`. First-run replay: `--ignore-ledger` / `WORKVM_IGNORE_LEDGER=1`.
3. User pastes the path (or asks you to open it).

Default artifact:

```
~/.local/share/project-card-manager/mutation/locav/<code-lower>/latest.json
```

## What you do

1. Open `latest.json`.
2. If `status` is `pass` or `empty` → report clean; next is manager **Tests** (`tests-parallel.md`) → **Typecheck** (`typecheck.md`) → Tests → Typecheck → `finalize.md) when that owns the chain. Stop.
3. If `needs_work` / `error`:
   - **Batch the whole remaining in-scope set in this turn.** Read every `in_scope_untested` on every `files[]` with `agent_action`. Prefer mutants on the diff hunks of the code this card changed or is reviewing. Do **not** drip one mutant, one `it()`, or one assertion per remesure. Do **not** chase Pest raw `%` or a percentage floor (`+1%` is a Coverage rule, not Mutation). Packed class-wide `%` may rise or stay below 100%; that is OK. The gate is zero in-scope survivors: killed, or true `equivalent`.
   - In the **same** turn: add or tighten tests that kill every killable mutant (one focused batch in the failing `*Test.php` is enough), **and** upsert true `equivalent`s with ids + why via `workvm-host-card agent-host … ledger-upsert`. Do not leave equivalents queued for a later cycle.
   - `--covered-only` is per mutant: after one neighbor is tested, the next measure may list a sibling mutator on the same line as UNTESTED. If the new list is only those neighbors, or UNTESTED on a line the suite already executes, classify killable vs equivalent and upsert equivalents. Do not add another similar test.
   - Equivalent is per test-file sha: do not mark a via fully `equivalent` while killable in-scope UNTESTED remain on that via.
   - Run the affected Pest files. Then ask for **one** Mutation remesure.
   - Do **not** create sandboxes, do **not** run `pest --mutate`, do **not** chase out-of-scope survivors or Pest raw `%`.
4. Tell the user to re-run **Mutation** in the manager until `status=pass`.

## Forbidden (agent)

- `workvm-sandbox create` / `job run` for this stack
- `vendor/bin/pest --mutate` as a substitute for the manager
- Parallel subagent drain / “correct mutations” orchestration
- `--everything` or whole change-set pool on every file
- Drip-feeding one mutant, one `it()`, or one assertion per remesure to climb Pest raw `%`
- Jumping to Pest / `finalize.md` while `latest.json` still has `fail` / `blocked` (unless the user explicitly skips mutation)

## Chat commands (this stack)

| Command | Do this |
| --- | --- |
| (user ran Mutation / pasted artifact) | Read `latest.json` and follow **What you do**. |
| `try again` | After they re-ran Mutation: read the new artifact and continue. |
| `skip mutation` | User opt-out: stop this stack. |
| `next prompt` | Only when latest artifact is `pass`/`empty` (or skip). Then `tests-parallel.md` on develop handoff. |

Old commands `next mutation` / `correct mutations` mean: **user runs Mutation in the manager** (full drain). Do not re-enter the old sandbox loop.
