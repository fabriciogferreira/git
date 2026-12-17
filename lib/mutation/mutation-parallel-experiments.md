# Mutation parallel experiments log

**Goal:** mutar vários arquivos do change-set em paralelo **num sandbox** (estilo coverage + suite PHPUnit), não um *Test.php*/`--class` por vez.

---

## SOLUÇÃO (PASS) — TV-281 · 2026-12-17

**Job:** `20261217T160701-2062013` · sandbox `mut-tv-281-0` · tip TV-281

| Métrica | Valor |
| --- | --- |
| Wall | **~12s** (Pest mutate 7.31s + baseline ~3s) |
| Baseline | 66 passed (163 assertions), Parallel 24 |
| Mutantes | **101 Mutations for 3 Files** |
| Score Pest | 86.14% (87 tested / 14 untested) |
| Aceite packing | **PASS** — 3 FQCNs num único `pest --mutate` |

### Receita

1. **Suite temp** `workvm-mutation` (N vias → 1 path; ParaTest).  
   Gerador: `lib/mutation/phpunit_temp.py`  
   Spike: `lib/mutation/spikes/tv-281/` (`.workvm-mutation-phpunit.xml`, `apps.txt`, `vias.txt`)
2. **`mutates(FQCN)`** em **cada** Via (sandbox only) — **não** multi-`--class`.
3. Um comando:

```bash
SB=<meta>/bin/workvm-sandbox
$SB job run mut-tv-281-0 -- \
  env PEST_TIA_LOCALLY=0 TMPDIR=/tmp/pest-hc \
  vendor/bin/pest --mutate --covered-only --parallel \
  --ignore-min-score-on-zero-mutations \
  --configuration=.workvm-mutation-phpunit.xml \
  --testsuite=workvm-mutation
```

4. Alvos com mutantes reais (no spike que passou):

| Via | `mutates()` |
| --- | --- |
| `tests/Feature/Job/RecordMissingConsultationFaceFramesTest.php` | `RecordMissingConsultationFaceFrames` |
| `tests/Feature/FaceDiscrepancy/ConsultationFaceDiscrepancyRecordingTest.php` | `ConsultationFaceDiscrepancyService` |
| `tests/Unit/FaceRecognitionClientTest.php` | `FaceRecognitionClient` |

### O que **não** funciona (já descartado)

| Ideia | Resultado |
| --- | --- |
| Multi-`--class` FQCN | 0 Mutations / 0 Files (R7) |
| Vários paths + `--parallel` | ParaTest: `Too many arguments` |
| Suite sem `mutates`/`--class`/`--everything` | ERROR: exige covers/mutates |
| `--everything` sem source estreito | OOS massivo / wall pior (G1 Olie) |
| Classes sem mutante (Event vazio, FaceReasonEnum) | 0 mutantes mesmo com `mutates()` |
| `--class` gordo sem Via (ex. User) | `Argument list too long` |

### Bench 5 arquivos (TV-281) — atual vs nova

**Arquivos:** Job, DiscrepancyService, FaceRecognitionClient, FaceCheckService, LifecycleService  
**Detalhe:** `lib/mutation/spikes/tv-281/bench-5/RESULTS.md`  
**Packed job:** `20261217T161341-2090756`

| Modo | Wall | Mutations | Files |
| --- | ---: | --- | ---: |
| **Atual** — 5× `--class` + `--parallel` (1 sandbox, fila) | **36.1s** | 247 (soma) | 5×1 |
| **Nova** — suite + 5 `mutates()` + `--parallel` | **32.5s** | **248 for 5 Files** | 5 |

**Speedup wall ≈ 1.11×** no host uncapped (ambos já usam Pest `--parallel` 24 procs). Empacotar classes no mesmo Pest ajuda pouco quando cada `--class` já satura CPU; ganho maior esperado vs `--jobs 1` sem parallel interno, ou vs cold multi-baseline. Mutant count alinhado (247≈248).

### Bench 10 arquivos (TV-281) — atual vs nova

**Arquivos:** Job, DiscrepancyService, Client, FaceCheckService, Lifecycle, Controller, AppServiceProvider, EntryVerificationStore, DoctorFaceEmbeddingService, DoctorProfilePictureObserver  
**Detalhe:** `lib/mutation/spikes/tv-281/bench-10/RESULTS.md`  
**Packed job:** `20261217T162325-2199802`

| Modo | Wall | Mutations | Files | Baseline |
| --- | ---: | --- | ---: | ---: |
| **Atual** — 10× `--class` + `--parallel` (fila) | **222s** | 325 (soma) | 10×1 | 1833 ×10 |
| **Nova** — suite + 10 `mutates()` + `--parallel` | **41s** | **283 for 10 Files** | 10 | **137 ×1** |

**Speedup wall ≈ 5.41×.** Dominado pelo baseline: `--class` sozinho reexecuta a suíte cheia a cada FQCN; a suite `workvm-mutation` paga o baseline das vias uma vez. Contagem packed < soma serial sob `--covered-only` (vias cobrem menos que a suíte cheia).

### Shipped (medidor) — 2026-12-17

- **`bin/workvm-host-card-mutation`:** default `WORKVM_MUTATION_PACK=1` (suite + inject `mutates()` sandbox-only + 1 pest packed + fan-out). Opt-out `WORKVM_MUTATION_PACK=0`.
- Libs: `lib/mutation/phpunit_temp.py`, `mutates_inject.py` (+ unit tests).
- Docs: `ARTIFACT.md`, prompts mutation (olie/locav/televisao), `olie/sandbox/ORCHESTRATION.md`, `HISTORICO.md`.

Ainda aberto (não bloqueia ship):

- Scorer: Pest raw `%` continua agregado no pack (gates usam UNTESTED in-scope por path/hunk — OK).
- Bench vs multi-sandbox (`--jobs 5`) no mesmo tip (pack já é 1 slot).

---

## Bench anterior (Olie DOP-1141)

**Tip:** `1802006e` · 3 vias leves · baseline serial 50s  
**Artefatos:** `/tmp/mut-parallel-bench-dop1141/` · plano `~/.cursor/plans/mutation_parallel_gambits_618de2c9.plan.md`

| # | Ideia | Wall | Aceite | Por quê |
| --- | --- | --- | --- | --- |
| Serial | 1 slot, 3× um `--class` | 50s | baseline | — |
| G1 | Suite + `--everything --covered-only --parallel` | 489s | FAIL | 1751 mut / 102 files OOS |
| G1b | Suite + `mutates` só (vias sem anotação) | 37s | FAIL | Só 1 file |
| G3a | `--class` namespace | 204s | FAIL | 24 files; score ≠ per-Via |
| G3b | Multi `--class` FQCN | ~1s | FAIL | 0 Mutations for 0 Files |
| Pool3 | 3 sandboxes | **31s** | PASS | ~1.6×; fallback multi-slot |

---

## TV-281 — histórico da sessão (resumo)

| # | Ideia | Wall | Aceite | Nota |
| --- | --- | --- | --- | --- |
| Single Lifecycle | 1 `--class` + 1 Via | 20s | PASS cmd | 45 mut / 1 file |
| Multi-path | 3 `--class` + 3 paths | 0s | FAIL | ParaTest 1 path |
| Suite+3 `--class` | suite + multi-FQCN | 8s | FAIL | 0–1 file só |
| Suite-only | sem class/mutates | 7s | FAIL | ERROR covers/mutates |
| No-path User | class gordo sem Via | 98s | FAIL | ARG_MAX |
| Suite+3 `--class` small | Job/Event/Enum | 2s | FAIL | 0 Mutations |
| Suite+mutates (Job/Event/Enum) | 2s | PARCIAL | 1/3 files (só Job tem mutante) |
| **Suite+mutates×3 + parallel** | **12s** | **PASS** | **101 mut / 3 files** |

Infra: pool TV-281 recriado uncapped (`cpus=0`); `job run` follow (`WORKVM_SANDBOX_JOB_FOLLOW`) no meta do workspace.
