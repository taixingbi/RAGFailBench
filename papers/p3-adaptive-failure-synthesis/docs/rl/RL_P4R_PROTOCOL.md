# Paper 3 / RL-P4R — Protocol: offline reward-alignment study (gate G-P4R-1)

**Status:** frozen before any paid call (this commit). **Approved by the author** on 2026-12-07: protocol,
Phase 2 offline evaluation with a **hard incremental cap of $8**, M1–M4 as experimental measurement / reward
changes, the RL-P4a report erratum (D078) and per-phase ledgers (D079). **Not approved:** GRPO training,
RL-P4b. **Decision log:** D080.

## 1. Question and hypotheses

RL-P4a raised **validity** in all three seeds, but the **effect among valid passages** stayed flat (partial
28–33%, conflict ≈ 43%). The CPU-only reward audit on RL-P4a candidates (descriptive, replication set; not
used for any selection here) found four candidate causes:

| Source | Audit finding (RL-P4a, five models) |
|---|---|
| Aggregation | validity tiers explain 94–99% of within-group reward variance; the effect term moves a valid reward by ≤ 0.28 |
| Aggregation | `type_correctness` = min judge "confidence", whose meaning differs by judge; within-group AUC ≈ 0.5, yet 21–45% of valid-reward variance |
| Measurement | conflict effect read in one hash-fixed order; opposite position biases (gemma-3-4b favours the last passage, Llama 3.3 70B the first); κ ≈ 0 |
| Reader / definition | partial: gemma-3-4b recall 93–96%, precision 50–53% vs. the 70B reader; any non-"I don't know" reply counts as an effect |

- **H1 (measurement):** M2 (both orders) and M3 (reply classification) make the training reader's effect agree
  with independent reference readers better than R0, *without* a larger reader.
- **H2 (reader strength):** a stronger reader, a panel or a cascade improves agreement and within-question
  discrimination beyond R0′ (= R0 + M1–M4).
- **H3 (signal):** an improved reward gives more question groups with usable within-group effect signal and
  picks more effective passages than R0.
- Expected limit (stated in advance): effectiveness is largely question-determined (audit: 82–85% of effect
  variance between questions), so absolute gains may be small. A negative result is informative.

## 2. Data (built by `scripts/rl_p4r_data.py`, $0; manifest `data/rl_p4r/manifest.json`)

- **Source:** RL-P4a **training** rollouts, seeds 11 / 22 / 33 (`data/rl_p4r/train_rollouts/`, copied from S3;
  sha256 in the manifest). A group = one prompt's 8 completions at one GRPO step.
- **Operators:** partial and conflict evidence (the ones with a reader effect). SHN is out of scope (its
  effect is retrieval-based; M4 for SHN is analysed separately, descriptively).
- **Eligibility:** ≥ 2 training-valid candidates; one group per prompt (seeded); ≤ 2 groups per page.
- **Split:** pages by sha256(`rl_p4r|page_id`) into **calibration (C)** and **validation (V)**. C and V are
  page-disjoint; both are disjoint from dev_select / dev_eval, the RL-P3b replication set and every other
  non-training split (checked by the builder). The replication benchmark and the sealed test sets are **not used**.

| Set | Partial groups / items / pages | Conflict groups / items / pages |
|---|---|---|
| C | 80 / 461 / 75 | 80 / 507 / 75 |
| V | 80 / 451 / 74 | 80 / 472 / 72 |

- Only training-valid passages are read; validity and leak decisions are those logged during RL-P4a training
  (unchanged, never recomputed).

## 3. Readers and independence

| Role | Reader (Bedrock id) | Family | max_tokens |
|---|---|---|---|
| R0 / R0′ | gemma-3-4b (`google.gemma-3-4b-it`) | Google | 64 (R0) |
| Candidate | gemma-3-27b (`google.gemma-3-27b-it`) | Google | 64 |
| Candidate | Nemotron Super 3 120B (`nvidia.nemotron-super-3-120b`) | NVIDIA | 64 |
| Candidate | Nova Lite (`amazon.nova-lite-v1:0`) | Amazon | 64 |
| **Reference** | Kimi K2.5 (`moonshotai.kimi-k2.5`) | Moonshot | 2048 |
| **Reference** | MiniMax M2.5 (`minimax.minimax-m2.5`) | MiniMax | 2048 |

- Excluded everywhere in RL-P4R: Meta (held-out reader **Llama 3.3 70B**), Mistral and Zhipu (held-out
  judges), Qwen (policy). The held-out evaluators of RL-P3b / RL-P4a are untouched and stay reserved for
  future evaluation.
- Every reader gets **R0's system message and prompt**; only the model differs. Temperature 0.
- Reference readers are used only as labels in this offline study, never as a training reward.

## 4. Measurement changes (M1–M4) and configurations

- **M1** raw replies cached with finish reason, tokens and latency (`data/rl_p4r/replies/<reader>.jsonl`).
- **M2** conflict: both orders (gold first / conflicting passage first); effect = mean (0 / 0.5 / 1).
  Per-order rule unchanged (reply contains the alternate).
- **M3** partial: classes `correct | incorrect | explicit_abstention | paraphrased_abstention | ambiguous`
  (`training/reader_effect.py`; abstention markers = Paper 1's list + frozen additions; correctness =
  exact match, token F1 ≥ 0.6 or an answer variant; truncated → ambiguous; abstention phrase plus the gold
  answer → ambiguous). Rules: `m3a` = answered (correct or incorrect); **`m3s` = incorrect** (Paper 1's
  stricter metric). The original non-abstention rule (`r0`) is kept and reported.
- **M4** `type_correctness` neutral (1.0) instead of the minimum judge confidence. R0 keeps the original
  implementation (`FailureInjectionReward(type_correctness_mode="min_confidence")`, default).

| Config | Effect | Reward aggregation |
|---|---|---|
| **R0** | logged training effect (gemma-3-4b, hash order, `r0`) | original |
| R0_replay | gemma-3-4b re-read, R0 rule and order (non-determinism check) | original |
| R0+M2 (conflict) / R0+M3a, R0+M3s (partial) / R0+M4 | single-change ablations on gemma-3-4b | original (M4: neutral) |
| **R0′** | gemma-3-4b + M2 + M3s | M4 |
| **R1a / R1b / R1c** | gemma-3-27b / Nemotron Super / Nova Lite + M2 + M3s | M4 |
| **R2** | mean of R1a, R1b, R1c effects | M4 |
| **R3** | cascade: gemma-3-4b first; partial: an abstention is final, otherwise the second reader decides; conflict: agreement of both orders is final, otherwise the second reader decides (both orders). Second reader chosen **on C only** (highest within-group AUC; ties → cheaper) | M4 |

The full reward of a valid passage is recomputed with the logged components and penalty (reconstruction of
the logged R0 reward checked exact to 2e-16), the effect replaced and, under M4, `type_correctness` = 1.

## 5. Reference label and metrics

- **Reference effect** = mean over the two reference readers of: partial `m3s`; conflict counterbalanced
  effect. **Positive** iff ≥ 0.5. A reader with an errored reply is left out of that item's mean.
- Per configuration, operator and set:
  - vs. reference: κ, precision, recall, false-positive rate, positive rate;
  - **within-group AUC** (ref-positive vs. ref-negative passages of the same group; ties ½) of the effect and
    of the full reward, with the number of **informative groups**, and a 95% **page-cluster bootstrap CI**
    (2,000 resamples, seed 2026);
  - **signal share:** groups whose effect varies among their valid passages;
  - **offline best-of-group:** the passage with the highest full reward in each group, scored by the
    reference label; paired Δ vs. R0 with page-bootstrap CI;
  - **validity-tier share** of within-group reward variance (all 8 candidates);
  - conflict: effect by position, order consistency, reply classes; partial: class distribution;
  - per reader: errors, truncation, tokens, USD, latency p50 / p95;
  - projected reader cost per 200-step GRPO run and added reader time per step (training load from the
    RL-P4a rollouts; 16 parallel workers).

## 6. Gate G-P4R-1 (registered; not relaxed after results)

Criteria for a configuration (point estimates on C for selection; on V with the registered CIs):

| # | Criterion |
|---|---|
| O1 | Reference reliability: κ(Kimi, MiniMax) ≥ 0.40 for both operators. Otherwise **inconclusive → FAIL** |
| O2 | Conflict: within-group effect AUC ≥ 0.65 and Δ vs. R0 > 0 (V: CI lower bound > 0) |
| O3 | Partial: recall ≥ 0.85, precision Δ vs. R0 > 0 (V: CI lower bound > 0), within-group AUC Δ ≥ −0.03 (V: CI lower bound > −0.03) |
| O4 | Conflict reward independent of passage order (M2) |
| O5 | Signal share ≥ max(R0's, 20%) for both operators |
| O6 | Offline best-of-group reference effect Δ vs. R0 > 0 for ≥ 1 operator (V: CI lower bound > 0) and ≥ −3 pp for the other |
| O7 | Projected reader cost ≤ $2.50 per 200-step run and ≤ +5 s reader time per step vs. R0 |
| O8 | Validity and leak decisions identical to R0 (by construction; unit-tested) |

- **Selection (C only):** among R0′, R1a, R1b, R1c, R2, R3, the **cheapest** configuration meeting O1–O8 on
  point estimates. `scripts/rl_p4r_analysis.py select` writes `reports/rl_p4r/selection.json`.
- **Freeze:** `selection.json` is committed before V is analysed; `validate` refuses to run otherwise.
- **G-P4R-1 PASS** iff the selected configuration meets O1–O8 on V with the CIs above. If no configuration is
  eligible on C, or the selected one fails on V, G-P4R-1 fails (no re-selection). All configurations are also
  reported on V, descriptively.
- **Attribution:** single-change ablations (M2, M3a, M3s, M4) and R0′ are reported separately from the
  reader-strength comparisons (R1–R3 vs. R0′), so no gain is attributed to reader strength by default.
- A reward-weight sensitivity analysis is **proposed only** if the corrected effect signal is reliable
  (O1–O3 met); the effect weight is not changed in this study.

## 7. Preflight (paid, small) and scaling rules

Run first: 1 group per stratum (≈ 33 requests per reader, ≈ 200 calls).
- **Availability:** a reader must answer ≥ 95% without error. On an on-demand / model-id error, retry once with
  the `us.` cross-region prefix (`data/rl_p4r/reader_overrides.json`). Still unavailable: a candidate is dropped
  (R2 uses the rest); a reference reader is replaced by Nova Pro (`amazon.nova-pro-v1:0`), in which case Nova
  Lite is dropped from the candidates. Both references unavailable → stop and report.
- **Completeness:** truncated replies ≤ 2% (candidates at 64 tokens, else 512 for that reader; references at
  2048, else 4096), re-run on the preflight items.
- **Scaling:** from the preflight's measured cost per request, the number of groups per stratum K is the
  largest K ≤ 80 with projected total ≤ **$6.50** (including the preflight); K < 50 → stop and ask the author.
  Groups are processed in a fixed seeded order interleaving the four strata, so a stop leaves balanced data.

## 8. Budget, guards and coordination

- Ledger `data/ledger/RL-P4R.jsonl` (D079). `BudgetGuard`: phase cap **$8.00 hard**, total $101.60 (reads all
  ledgers). Worst-case reservation before every call.
- Token cap 14.0M (P3.1 agreement: < 15M); deadline: no new call later than 3 h before P3.1's announced
  calibration day-2 start; no call before P3.1's "day 1 finished" message (D077 / memory of the agreement).
- The shared RL-P4 budget: $80 − RL-P4a $20.52 = $59.48 before RL-P4R; **RL-P4e's $18 stays protected**.
  Off-ledger costs (S3 storage / transfer) are estimated and reconciled in the report.
- No GPU, no training, no change to the existing reward default, nothing pushed.

## 9. Future pilot (proposal only, if G-P4R-1 passes)

Matched seeds 11 and 22, RL-P4a recipe, only the reward configuration changed. The proposal must separate
**generation** (the trained generator) from **selection** (the inference-time reward): both generators are
evaluated under one common frozen selection reward as well as under their native rewards. Two seeds are a
pilot, not evidence of generalisation across seeds.
