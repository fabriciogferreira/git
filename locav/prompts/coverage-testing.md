# Coverage testing (agent)

Personal stack for **patch (diff) line coverage** on `LocavApi`. Skip when there is no backend `app/` PHP.

**You do not measure.** The user runs **Coverage** in `~/git/manager.sh` (→ `actions/coverage.sh` → `bin/workvm-host-card-coverage`). That writes the artifact; you only **read it** and, if needed, **implement tests**.

Contract: `~/git/lib/coverage/ARTIFACT.md`  
**Do not** `@` / Read ledger stubs or `~/.local/share/project-card-manager/ledgers/locav/coverage-ledger.md` — manager upsert only. Agent source: `latest.json` only.  
Gates: cover 100% of in-scope executable hunks; **new/small** (≤80 executable lines) → File raw `100%`; **large** → File raw ≥ `prev + 1` pp (capped at 100%). Do not change production only to satisfy coverage. Do not commit temporary `covers()`. Do not open a PR whose purpose is coverage reporting.

## What the user does

1. Manager → **Coverage** → project `locav` → card.
2. Script measures (change-set, Via batches, `pest --coverage`, score, ledger upsert for **pass** rows). Default = one sandbox (`--jobs auto`, Via packs=1, Pest `--parallel` = nproc-1, no cap). Locav always uses the sandbox pool (host-card is shared-data-only / no app compose). First-run replay: `--ignore-ledger` / `WORKVM_IGNORE_LEDGER=1` (skips `skip_sha` + ratchet; pass still upserts). You still **do not** measure.
3. User pastes the path to `latest.json` / `latest.md` (or asks you to open it).

Default artifact path:

```
~/.local/share/project-card-manager/coverage/locav/<code-lower>/latest.json
```

## What you do

1. Open `latest.json` (or the path the user gave).
2. If `status` is `pass` or `empty` → report clean; recommend mutation next only if that owns the handoff. Stop.
3. If `status` is `needs_work` or `error`:
   - For each `files[]` with `agent_action` not null: implement the **smallest** test change under `LocavApi` that satisfies that action (Via test or sibling). Prefer assertions that execute the named lines.
   - **Via hygiene (Mutation wall):** use the card’s own `*Test.php` (or a tiny new test). **Do not** dirty large unrelated suites with a bare `use FQCN` / `class_exists` just for Via — Mutation remutates that FQCN per dirty test.
   - Do **not** create sandboxes, do **not** run `pest --coverage`, do **not** rewrite ledger tables by hand (next manager run stamps the XDG coverage ledger).
4. Tell the user to re-run **Coverage** in the manager. Repeat until `status=pass`.

## Forbidden (agent)

- `workvm-sandbox create` / `job run` for this stack
- `vendor/bin/pest --coverage` as a substitute for the manager
- Parallel subagent drain / “correct coverages” orchestration
- Treating Pest suite `Total: X%` as the gate
- Jumping to mutation / Pest / `finalize.md` while `latest.json` still has `fail` / `blocked` / `no_related_test` (unless the user explicitly skips coverage)

## Chat commands (this stack)

| Command | Do this |
| --- | --- |
| (user ran Coverage / pasted artifact) | Read `latest.json` and follow **What you do**. |
| `try again` | After they re-ran Coverage: read the new `latest.json` and continue implementing remaining `agent_action`s. |
| `skip coverage` | User opt-out: stop this stack; they own the skip. |
| `next prompt` | Only when latest artifact is `pass`/`empty` (or skip). Then `mutation-testing.md` on develop handoff. |

Old commands `next coverage` / `correct coverages` mean: **user runs Coverage in the manager** (full drain). Do not re-enter the old sandbox loop.
