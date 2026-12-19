# Terminology migration: Reader → Evaluator (2026-12-19)

Decision: Paper 3 decision log **D105**. A terminology-only change: no method, model, inference parameter, reward
definition or weight, matcher behaviour, metric, result or conclusion changes, and no experiment was rerun. CPU only;
no AWS, Bedrock or GPU use.

## 1. Canonical terminology

| Old | New |
|---|---|
| Reader / LLM reader / reader model | Evaluator / LLM evaluator / evaluator model |
| Training reader / held-out reader / reference reader | Training / held-out / reference evaluator |
| Reader panel / reader response / reader capability | Evaluator panel / evaluator response / evaluator capability |
| Reader-dependent effectiveness | Evaluator-dependent effectiveness |
| Cross-reader agreement / transferability | Cross-evaluator agreement / transferability |
| Reader robustness | Evaluator robustness |

**Architectural definitions:**

| Component | Role |
|---|---|
| **Generator** | generates the synthetic failure evidence |
| **Evaluator** | answers the question from the supplied evidence, so that failure effectiveness can be measured. Not necessarily an LLM-as-a-judge: its role is to produce observable downstream answering behaviour |
| **Validity judge** | decides whether the evidence meets the failure operator's validity requirements |
| **Answer matcher** | classifies evaluator responses against the reference answers and the behavioural categories |
| **Reward function** | combines the evaluation signals into the scalar RL reward |

**Name collision resolved.** Before D105, Paper 3 also used "evaluators" for the whole held-out set (judges,
retrievers and readers). In the files migrated here that broader sense became **"evaluation models"** (held-out) or
**"training-time scoring models"**, so "evaluator" alone always means the answering model. Frozen documents keep the
old broad sense.

## 2. Migration summary

| Area | What changed |
|---|---|
| Paper 3 code (`scripts/`, `training/`, `tests/`) | identifiers (variables, functions, constants, classes, module names), comments, docstrings and `argparse` help text; about 420 token edits; 42 files including the new modules and shims |
| Module / script names | `training/reader_effect.py` → `training/evaluator_effect.py` (facade, see §4); `training/reader_panel.py` → `training/evaluator_panel.py`; `scripts/rl_p4r_readers.py` → `scripts/rl_p4r_evaluators.py` |
| CLI | `--readers` → `--evaluators`, `--closed-book-readers` → `--closed-book-evaluators`; the old flags stay as aliases |
| Platform (`src/ragfailbench/`) | 3 comments (injector, LLM operators, Bedrock backend). No code or prompt change |
| Paper 3 documents | prose in the README, the living design documents and the phase reports / analyses (34 files, about 370 changed lines); code spans, links, paths and quoted keys untouched; README gains a terminology section |
| Paper 3 infrastructure | one comment in `infra/aws.env` |
| Paper 3 decision log | new entry D105; earlier entries unchanged |

**Renamed or added files:**
- added `training/evaluator_effect.py`, `training/evaluator_panel.py`, `scripts/rl_p4r_evaluators.py`;
- `training/reader_panel.py` and `scripts/rl_p4r_readers.py` are now legacy shims;
- `training/reader_effect.py` is unchanged (frozen, §5).

The full list of modified files is the commit's file list (82 files).

## 3. Remaining "reader" references and why

Counts after the migration (case-insensitive occurrences / files):

| Category | Occurrences / files | Why kept |
|---|---|---|
| Paper 3 data artifacts (`data/`) | 46,881 / 109 | immutable experiment records: raw evaluator replies, caches (`data/rl_p4r/replies/*.jsonl`), ledgers, manifests; JSON keys such as `reader` |
| Paper 1 (`papers/bigdata2026-ragfailbench/`) | 3,660 / 130 | frozen camera-ready paper; never modified |
| Paper 3 report artifacts (`reports/`) | 3,483 / 39 | generated, committed results (JSON keys such as `cross_reader_concordance`, sheets, views); rebuilding them must stay byte-identical |
| Paper 3 protocols and pre-registered plans | 319 / 17 | registered protocols (`*_PROTOCOL.md`, experiment `*_PLAN.md`); changing their text would rewrite a registration |
| Paper 3 active code | 292 / 40 | string literals only (263): on-disk schema keys, artifact paths, frozen generator / evaluator **prompt text** (in cache keys and template hashes), and display strings of report generators whose committed outputs must rebuild unchanged; plus `csv.DictReader` (22) and legacy aliases (§4) |
| Paper 3 generated case files | 137 / 2 | `REPRESENTATIVE_CASES*.md`: generated, and quote raw model responses |
| Paper 3 hash-frozen code | 87 / 9 | §5 |
| Paper 3 decision log | 61 / 1 | historical entries are kept as written (as for the paper renumbering in CLAUDE.md) |
| Paper 3 run configurations (`configs/rl/*.yaml`) | 17 / 8 | configurations of completed runs; the key `reader_model` is read by the code unchanged |
| Paper 3 annotation instruments | 17 / 4 | `HUMAN_ANNOTATION_GUIDE.md`, `MATCHER_V3_ANNOTATION_GUIDE.md`, `AUDIT_GUIDELINES.md`, `RL_P4R9_ANNOTATION_INSTRUCTIONS.md` (part of the frozen RL-P4R9 protocol) |
| Platform (`src/ragfailbench/`) | 9 / 5 | `csv.DictReader`; prompt text sent to models (`generation/prompts.py`, `failures/llm_operators.py`), which must not change |
| Paper 3 frozen specifications | 5 / 2 | `R1_CANDIDATE_SPEC.md`, `MATCHER_V4_DESIGN.md` (validated under RL-P4R7) |
| Paper 3 active docs | 5 / 5 | inside code spans only: schema keys (`reader_failures_total`) and legacy paths that still resolve |
| `infra/aws.rl_p4r9.env` | 1 / 1 | the executed RL-P4R9 configuration |

## 4. Backward compatibility

- **On-disk formats unchanged.** JSON / JSONL / CSV keys, YAML keys (`reader_model`, `training_reader`,
  `held_out_readers`), artifact paths (`heldout_reader_cache.jsonl`, `reader_overrides.json`) and cache keys are
  legacy keys, read and written exactly as before. The keyword `ss_reader` in `rl_p4r4_learnability.py` is kept
  because it writes an output key.
- **Legacy module names:**
  - `training/reader_panel.py` and `scripts/rl_p4r_readers.py` resolve to the new modules (the same module object).
  - `python scripts/rl_p4r_readers.py …`, as written in the registered protocols, still runs.
- **Facade for the frozen module.**
  - `training/evaluator_effect.py` re-exports the frozen `training/reader_effect.py` and adds evaluator-named aliases
    for every `reader` name.
  - The aliases are the frozen module's own objects, so behaviour is identical.
- **Legacy names kept as aliases:**
  - `make_reader_effect` and `READER_SYSTEM` (`training/reward_bridge.py`);
  - `reader_table` (`scripts/rl_p4r2_panel.py`), imported by frozen scripts;
  - CLI flags `--readers` and `--closed-book-readers`.

## 5. Frozen artifacts preserved

- **Hash-frozen code.** These files are restored byte for byte, and all three manifests verify:
  - RL-P4R7's `reports/rl_p4r7/freeze.json` (matcher v4, R1 and their dependencies) and the same hashes inside the
    RL-P4R7 sealed key.
  - RL-P4R6's `reports/rl_p4r6/sealed/sampling_key.json`.
  - The files:

| File | Frozen by |
|---|---|
| `training/reader_effect.py` | RL-P4R6, RL-P4R7 |
| `training/answer_match.py` | RL-P4R6, RL-P4R7 |
| `scripts/rl_p4r5_match.py` | RL-P4R6, RL-P4R7 |
| `scripts/rl_p4r4_audits.py` | RL-P4R7 |
| `scripts/rl_p4r4_diversity.py` | RL-P4R7 |
| `scripts/rl_p4r5_ablation.py` | RL-P4R7 |
| `scripts/rl_p4r6_blind.py` | RL-P4R7 |
| `scripts/rl_p4r7_match.py` | RL-P4R7 |
| `scripts/rl_p4r7_r1.py` | RL-P4R7 |

  A migration first changed them, and the freeze tests caught it; the change was reverted (§8).
- **RL-P4R9.** Not changed:
  - the generator templates (`training/rl_p4r9_arms.py`, templates hash `3cea71e9…`);
  - the manifest and request hashes (`rl_p4r9_data.py verify`);
  - `infra/aws.rl_p4r9.env`;
  - the protocol and the annotation instructions.

  The stage-2 outputs remain sealed in S3 and were not opened.
- **Annotation.**
  - The RL-P4R6 and RL-P4R7 sheets, sealed keys, annotation IDs and row checks are unchanged; the sheet tests pass.
  - No blind annotation is active. RL-P4R7's labels are complete (AI-assisted). RL-P4R9's human gate was never
    reached, because stage 1 failed G1–G4 (D104).
- **Paper 1.** Unchanged, and `make check-paper` passes.
- **Unchanged:** experiment IDs, commit hashes, data, reports and registered protocols.

## 6. Tests and validation

| Check | Result |
|---|---|
| `make test` | 544 passed |
| `make lint` | OK |
| `make check-paper` | OK (text outputs byte-identical; fig2 PDF differs by timestamp only, as before) |
| Freeze manifests (RL-P4R6 key, RL-P4R7 `freeze.json` and sealed key) | all hashes match |
| `rl_p4r9_data.py verify` | OK |
| Legacy entry points | old module / script names resolve to the same objects; `--readers` accepted |
| **Behavioural equivalence** | 10 offline analyses run before and after with AWS disabled. All regenerated `reports/` files are byte-identical and every stdout is identical. The analyses: RL-P4R9 stage 1, RL-P4R9 power, RL-P4R9 read plan, RL-P4R8, RL-P4R5 ablation, RL-P4R4 learnability (groups, questions), RL-P4R2 panel analysis and plan, RL-P4R Phase 1 audit |

## 7. Blockers, open issues and deferred changes

1. **Frozen code keeps the old identifiers.** Renaming inside the nine hash-frozen files would make each a "new
   version" requiring fresh validation (RL-P4R7 protocol). Deferred indefinitely; evaluator-named access goes
   through the facade and aliases.
2. **On-disk keys are not renamed.** Renaming would break every committed artifact and the byte-identical rebuilds.
   A future schema version could add `evaluator*` keys, with a reader for both.
3. **Registered protocols, pre-registered plans, specifications, annotation instruments and historical
   decision-log entries keep "reader".** This follows the repository's rule for renamed IDs: old documents are kept
   as written.
4. **Display strings in generators of committed outputs keep "reader".** Examples: `rl_p4r3_cases.py`,
   `rl_p4r4_cases.py`, the RL-P4R2 review view, and the `rl_p4r8_figures.py` labels. Changing them would make the
   committed views and figures differ from a rebuild. New manuscript figures should use the new labels.
5. **No LaTeX manuscript exists yet** (`papers/p3-adaptive-failure-synthesis/paper/` is empty). The new terminology
   applies when it is written.
6. **Pre-existing reproducibility note, found while building the equivalence baseline and unrelated to the
   migration.**
   - Some analyses differ in the last floating-point digits between Python 3.11 (repo `.venv`) and 3.12; Python 3.12
     changed float `sum()`.
   - Two committed outputs are byte-identical only under the interpreter that produced them:
     - `reports/rl_p4r9/stage1_per_question.json`, produced with 3.12;
     - the RL-P4R4 / P4R5 / P4R8 reports, produced with 3.11.
   - Rounded results and gates are unaffected.
7. The `training/evaluator_panel.py` docstring names "Claude Sonnet 5.5" as the third panel member, but the code's
   third member is Mistral Large 3. This predates the migration and is left for the author to confirm.

## 8. Incident during the migration

The first pass changed the nine hash-frozen files, and three freeze tests failed:
- `test_validation_inputs_frozen`;
- `test_committed_sheet_matches_key` (RL-P4R6);
- `test_sheet_blind_and_key_frozen` (RL-P4R7).

Nothing was committed in that state:
- The files were restored from HEAD and the hashes verified.
- The facade and aliases were added in their place.
- No sealed key, sheet, manifest or annotation was modified at any point.
