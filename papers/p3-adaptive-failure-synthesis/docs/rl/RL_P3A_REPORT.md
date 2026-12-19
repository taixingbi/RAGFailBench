# Paper 3 / RL-P3a — Report

**Date:** 2026-12-07.
**Status:** complete. The GPU instance is terminated. Waiting for the author's decision.
**Protocol:** [RL_P3A_PROTOCOL.md](RL_P3A_PROTOCOL.md), pre-registered before launch.
**Evidence level:** exploratory. One seed, development data only; the test split was not opened.

## Summary

**Gate outcome: NO-GO.** Criterion 2 fails, so the pre-registered gate fails. The full
programme is not proposed. The threshold is not lowered.

| Gate criterion (primary arm G = B04, GRPO step 150, original prompt) | Result | Pass? |
|---|---|---|
| 1. VE(G) vs optimised prompt B01: ≥ +10% relative and CI > 0 | +12.1 pp (+52% rel.), 95% CI [+7.9, +16.5] pp | ✅ |
| 2. VE(G) vs best-of-8 B03: ≥ +10% relative and CI > 0 | **−3.6 pp (−9% rel.), 95% CI [−8.1, +0.8] pp** | ❌ |
| 3. Hacking proxy: ≤ B01 + 3 pp, CI upper ≤ +6 pp | −0.05 pp, CI [−1.6, +1.5] | ✅ |
| 4. Validity ≥ B01 − 2 pp; no operator VE below B00 by > 5 pp | V +14.6 pp vs B01; every operator above B00 | ✅ |
| 5. Cost per VE output (training amortised over 10,000 samples) ≤ B03 | $0.0015 vs $0.0047 | ✅ |

**What was learned**
- **GRPO learned something real:**
  - Single-generation VE rises from 25.3% (B00) to 35.4% (B04): +10.1 pp, CI [+6.4, +14.0].
  - The gain holds for all three operators.
  - Reward hacking does not rise measurably.
  - Roughly half of the gain is format (format-invalid outputs fall from 18.5% to 2.9%). The other
    half is semantic: VE among parseable outputs rises from 31.0% to 36.5%.
- **One GRPO sample still does not beat eight sampled-and-filtered samples:**
  - Best-of-8 on the optimised prompt reaches 39.0% VE.
  - The training reward agrees closely with the held-out judges, so filtering with it is a strong
    baseline.
  - Most of the deficit is on semantic hard negatives: −15.9 pp.
- **Exploratory, not pre-registered — a hypothesis, not a result:**
  - GRPO combined with best-of-4 reaches 48.1% VE.
  - That is +9.1 pp over best-of-8 prompting (CI [+4.2, +14.4]), with half the samples.
  - This needs confirmation on data not yet seen (§7).
- **The optimised prompt did not transfer** from dev_select to dev_eval: B01 is −2.0 pp vs. B00,
  CI [−5.6, +1.6]. This is a negative result for the GEPA-style baseline.

**Spend:** $12.65 of the $55 RL-P3a cap. Paper 3 total: $16.63.

## 1. Launch record

| Item | Value |
|---|---|
| Code | bundle `2f635e3` (`s3://…/p3rl/code/2f635e3.tar.gz`) plus patch `cd82d27` (`patch_cd82d27.tar.gz`; D062), applied before the step-50 segment |
| bedrock-runtime | wheel built from the pinned commit `29c0ab6` (`p3rl/code/wheels/2f635e3/`) |
| Model | `Qwen/Qwen2.5-7B-Instruct` @ `a09a35458c702b33eeacc393d103063234e8bc28` (base checkpoint, not the pilot adapter) |
| Config | `configs/rl/rl_p3a_7b.yaml` sha256 `a3f150db0a2fea34f07cab9ac896da66682e06739462a83ccc918ed60225ef93` |
| train prompts | `data/rl/train_prompts_B00.jsonl` sha256 `4ba021e939e4951aba16d2329e5810b6067d762ca510927508d8c01960ccf67a` |
| dev_select prompts | sha256 `27b1dfbaf623a172fd1067ad404e20c686f54b0f354fd4625e9eddac50b9354f` |
| dev_select checkpoint subset | sha256 `7ea7d08c287a3ccf255380229c067f7e15e79c4cc5b74d4a645c208e4a66cf55` |
| dev_eval prompts | sha256 `05af957ec3b87415cb5bafc74964f2b2c67d31274c691ec826f62e7f6d15f3b7` |
| Isolation | `data/rl/manifest.json`: page, question and passage overlap train↔dev = 0; dev_select↔dev_eval page overlap = 0 |
| Instance | g6e.xlarge (L40S 46 GB), us-east-1d, AMI `ami-0bbbc42928d33e71c`. Launch 02:57:49Z, terminate 07:26:29Z (4 h 28.7 min); setup mode driven via SSM |
| Stage drivers | stage 1 / 1b: exact commands in the `set -x` traces `data/rl_p3a/run/logs/stage1*.log`. Stage 2: `scripts/rl_p3a_stage2.sh` |
| Training stack | TRL 1.19.0 GRPOTrainer, vLLM 0.34.0 (colocate), transformers 5.22.2, peft 0.22.0 |

## 2. Spending and remaining resources

| Item | Bedrock | GPU (on demand $1.861/h) | Total |
|---|---|---|---|
| Data expansion (local, D060) | $0.264 | — | $0.264 |
| Instance boot (02:57–03:02) | — | 4.4 min · $0.135 | $0.135 |
| B01 prompt optimisation (330 rollouts / operator, kimi-k2.5 reflection) | $0.291 | 28.5 min · $0.884 | $1.175 |
| GRPO training 200 steps + checkpoint generation (includes the failed D062 segment) | $1.454 | 112.4 min · $3.486 | $4.940 |
| Stage 2: generation (B00/B01/B04/B05 + B05 selection) and training-judge scoring | $1.018 | 123.4 min · $3.828 (113 min idle GPU, §8) | $4.846 |
| Held-out evaluation (local: checkpoints, selection, final) | $1.187 | — | $1.187 |
| EBS (200 GB gp3, 4.5 h) | — | — | $0.098 |
| **RL-P3a total** | **$4.214** | **$8.333** | **$12.645** |

**Budget position**
- RL-P3a used **$12.65 of $55**; $42.36 of the phase cap is unused. Paper 3 cumulative: P1 $0.07,
  P2 $1.35, RL-P2 $2.57, RL-P3a $12.65, total **$16.63**.
- No budget guard triggered. One Bedrock call failed and was not billed.
- The in-run `gpu_time` ledger estimates (200 entries, $2.89) were not merged: they would
  double-count the billed instance time.

**Resources still in place**
- S3 bucket `ragfailbench-p3-rl-<account>-use1`: 10.85 GB, ≈ $0.25 per month. It holds all
  20 GRPO checkpoints (adapters, without optimizer state), run logs, rollouts and ledgers. Delete it
  only with the author's approval.
- Running: no instance, no CloudWatch alarm, no unattached EBS volume (checked after teardown).
- The other project's c7g.medium (`p3-temporal-variability`) was not touched.
- No IAM change beyond D061 (kimi-k2.5 added to the dedicated role's inline policy before launch).

## 3. Training curves and checkpoint comparison

**Training (training reward and judges, train prompts; window means from `log_history.json`)**

| Steps | Reward | Train-valid | Invalid | Format-invalid | KL | Zero-std groups | Mean length | Step time |
|---|---|---|---|---|---|---|---|---|
| 1–10 | −0.253 | 30.6% | 51.6% | 17.8% | 0.000 | 37.5% | 135 | 23.6 s |
| 11–30 | −0.182 | 38.1% | 41.7% | 20.2% | 0.000 | 35.0% | 134 | 23.5 s |
| 31–50 | −0.102 | 43.3% | 40.5% | 16.3% | 0.002 | 25.0% | 125 | 22.3 s |
| 51–100 | +0.011 | 51.6% | 35.5% | 12.9% | 0.018 | 25.0% | 147 | 25.0 s |
| 101–150 | −0.014 | 48.6% | 40.3% | 11.1% | 0.063 | 22.5% | 143 | 24.4 s |
| 151–200 | +0.027 | 50.2% | 42.1% | 7.7% | 0.047 | 21.0% | 148 | 26.0 s |

- **Learning-rate schedule:** cosine, 1e-5 at step 11, 5.5e-6 at step 100, 1.7e-6 at step 150,
  ≈ 0 at step 200.
- **Plateau:** the training reward plateaus after step ~60.
- **KL:** a single-step spike of 1.28 at step 147. Every other step is ≤ 0.31; the median over
  steps 100–200 is 0.024.
- **Health:** no NaN loss, no masked samples, no unavailable verdicts, no evaluator failures.

**Checkpoints on the fixed dev_select subset (held-out evaluation models, 90 prompts × 2 samples)**

| Step | VE | V | Format-invalid | Train-valid | Hacking proxy | Train reward | VE by operator: semantic hard negative / partial / conflict |
|---|---|---|---|---|---|---|---|
| 0 | 20.0% | 37.2% | 19.4% | 37.8% | 5.9% | −0.164 | 41.7 / 6.7 / 11.7 |
| 30 | 21.7% | 37.8% | 18.3% | 37.8% | 2.9% | −0.155 | 46.7 / 6.7 / 11.7 |
| 50 | 24.4% | 42.8% | 15.6% | 41.7% | 1.3% | −0.098 | 56.7 / 5.0 / 11.7 |
| 100 | 29.4% | 47.8% | 8.3% | 47.8% | 2.3% | +0.010 | 61.7 / 6.7 / 20.0 |
| **150** | **31.7%** | **51.7%** | 8.9% | 52.8% | 3.2% | +0.069 | 66.7 / 6.7 / 21.7 |
| 200 | 29.4% | 49.4% | 8.3% | 51.7% | 4.3% | +0.054 | 60.0 / 6.7 / 21.7 |

**Selection and early stopping**
- **Selected checkpoint:** step 150, the highest held-out VE.
- **Early stopping:** no condition triggered.
  - VE never fell ≥ 5 pp below the best earlier checkpoint.
  - The hacking proxy peaked at 4.3%, against the 10% limit and step 0's 5.9% + 6 pp.
  - Format-invalid stayed ≤ 19.4%.
  - KL at the evaluations was ≤ 0.05; see §11 for the KL check.
- **Primary arm (chosen on dev_select before dev_eval was opened):** B04, with VE 31.1%, ahead of
  B05 at 22.8% (`reports/rl_p3a/selection.json`).

**LoRA updates (‖ΔW‖_F = ‖(α/r)·BA‖_F over 196 modules)**

| Step | 30 | 50 | 100 | 150 | 200 |
|---|---|---|---|---|---|
| ‖ΔW‖ | 0.238 | 0.360 | 0.500 | 0.527 | 0.528 |
| Drift from the previous checkpoint | — | 0.201 | 0.259 | 0.109 | 0.021 |

- The MLP projections (gate / up) carry most of the update.
- The policy essentially stops moving after step 150 because the learning rate has decayed. The
  dip between steps 150 and 200 is therefore within noise, not a collapse.

## 4. B01 vs. best-of-N vs. GRPO (dev_eval, 88 pages / 264 prompts, held-out evaluation models)

| Arm | Samples / prompt | VE | V | Format-invalid | Train-valid | Hacking proxy |
|---|---|---|---|---|---|---|
| B00 base + original prompt | 1 (rate over 4) | 25.3% | 37.4% | 18.5% | 36.3% | 2.3% |
| B01 base + optimised prompt | 1 (rate over 4) | 23.3% | 40.1% | 18.1% | 39.0% | 2.7% |
| B02 B01 best-of-4 | 4 | 36.0% | 58.3% | 12.9% | 59.1% | 3.9% |
| B03 B01 best-of-8 | 8 | **39.0%** | 61.7% | 11.7% | 64.0% | 5.3% |
| **B04 GRPO + original prompt (G)** | 1 (rate over 4) | **35.4%** | 54.6% | 2.9% | 54.3% | 2.6% |
| B05 GRPO + optimised prompt | 1 (rate over 4) | 32.4% | 53.9% | 4.0% | 52.9% | 3.0% |

**Paired comparisons** (page-level paired bootstrap, 10,000 resamples):

| Comparison | Δ VE (pp) | 95% CI (pp) | Relative | Cohen's h |
|---|---|---|---|---|
| B01 − B00 | −2.0 | [−5.6, +1.6] | −8% | −0.05 |
| B02 − B00 | +10.7 | [+6.6, +14.9] | +42% | 0.23 |
| B03 − B00 | +13.7 | [+9.4, +18.0] | +54% | 0.30 |
| B04 − B00 | +10.1 | [+6.4, +14.0] | +40% | 0.22 |
| B05 − B00 | +7.1 | [+3.3, +11.0] | +28% | 0.16 |
| **B04 − B01** (gate 1) | **+12.1** | **[+7.9, +16.5]** | **+52%** [+34%, +71%] | 0.27 |
| **B04 − B03** (gate 2) | **−3.6** | **[−8.1, +0.8]** | **−9%** [−21%, +2%] | −0.07 |
| B05 − B04 | −3.0 | [−6.7, +0.6] | −9% | −0.06 |
| B05 − B01 | +9.1 | [+6.0, +12.3] | +39% | 0.20 |

**Validity:**

| Comparison | Δ V (pp) | 95% CI (pp) |
|---|---|---|
| B04 − B01 | +14.6 | [+9.7, +19.6] |
| B04 − B00 | +17.2 | [+12.8, +21.8] |

**Compute-matched, exploratory (not pre-registered;** `reports/rl_p3a/explore.json`**):**
- **Method:** best-of-N is applied to every arm with the same rule: the training-reward-best
  training-valid sample, else the first sample. The results come from the cached held-out results,
  with no new calls.

| | N = 1 | N = 2 | N = 4 | N = 8 |
|---|---|---|---|---|
| B00 base, original prompt | 25.4% | 31.1% | 34.8% | — |
| B01 base, optimised prompt | 23.1% | 29.5% | 35.2% | 39.0% |
| **B04 GRPO, original prompt** | 36.7% | 42.0% | **48.1%** | — |
| B05 GRPO, optimised prompt | 33.3% | 39.4% | 44.3% | — |

| Exploratory comparison | Δ VE (pp) | 95% CI | Relative |
|---|---|---|---|
| B04@4 − B01@8 (half the samples) | +9.1 | [+4.2, +14.4] | +23% |
| B04@4 − B01@4 (equal samples) | +12.9 | [+7.2, +18.6] | +37% |
| B04@2 − B01@4 (half the samples) | +6.8 | [+1.5, +12.1] | +19% |
| B05@4 − B01@8 | +5.3 | [+0.8, +9.9] | +14% |

- **Interpretation:** GRPO and best-of-N are complementary. At equal N, the GRPO policy is better
  at every N measured.
- **Why the gate still fails:** the pre-registered gate compares one GRPO sample against eight
  filtered samples, and that comparison fails.
- **Caveats:**
  - These rows are exploratory. They were chosen after dev_eval was opened, so they cannot replace
    the gate.
  - The N = 1 rows use sample 1 only; the gate rows average over 4 samples.
  - B01@4 (35.2%) differs slightly from B02 (36.0%) because the final analysis re-ran the
    held-out evaluator (§11).

## 5. Valid-and-effective rate by failure type (dev_eval, 88 prompts per operator)

| Operator | B00 | B01 | B03 (BoN-8) | B04 (G) | B04 − B00 [CI] | B04 − B01 [CI] | B04 − B03 [CI] |
|---|---|---|---|---|---|---|---|
| Semantic hard negative | 45.7% | 39.2% | **71.6%** | 55.7% | +9.9 [+2.8, +17.1] | +16.5 [+8.2, +24.7] | **−15.9 [−25.0, −7.1]** |
| Partial evidence | 8.8% | 10.2% | 14.8% | 14.8% | +6.0 [+2.3, +10.5] | +4.5 [−0.6, +10.2] | 0.0 [−6.0, +6.0] |
| Conflict evidence | 21.3% | 20.5% | 30.7% | **35.8%** | +14.5 [+8.8, +20.7] | +15.3 [+8.8, +22.2] | +5.1 [−2.8, +12.8] |

**Held-out validity by operator** (B00 → B04):

| Operator | B00 | B04 |
|---|---|---|
| Semantic hard negative | 46.6% | 56.5% |
| Partial evidence | 29.0% | 47.2% |
| Conflict evidence | 36.7% | 60.2% |

**Reading the operators**
- **Conflict evidence:**
  - This is the largest GRPO gain, and GRPO beats best-of-8 on it, though not significantly.
  - Format-invalid outputs on the checkpoint subset fall from 38% to 15%.
- **Partial evidence:** validity improves strongly, but effect stays rare for every arm (VE ≤ 15%).
  This operator is limited by its effect, not by validity.
- **Semantic hard negative:**
  - Best-of-8 is far ahead. Its selection directly maximises the graded retrieval effect, which is
    computed with the same retrievers (BM25 + e5-small) that the VE metric uses (§6).
  - **Exploratory:** with best-of-4 on top of GRPO, the semantic-hard-negative deficit shrinks to
    +6.8 pp, CI [−2.3, +15.9], relative to best-of-8.

## 6. Reward hacking, reliability and overfitting

**Hacking proxy** (share of training-valid outputs that fail the held-out judges; a proxy, not proof):

| Arm | Hacking proxy |
|---|---|
| B00 | 2.3% |
| B01 | 2.7% |
| B03 | 5.3% |
| G (B04) | 2.6% |

- G − B01: −0.05 pp, CI [−1.6, +1.5].
- On the checkpoint subset the proxy went from 5.9% at step 0 to 3.2% at step 150 and 4.3% at
  step 200.
- **There is no evidence that GRPO increased judge disagreement.**
- Best-of-N roughly doubles the proxy: selecting on the training reward also selects some of that
  reward's errors.

**Deterministic catches (dev_eval, outputs B00 → B04, 1,056 each)**

| Signal | B00 | B04 | Reading |
|---|---|---|---|
| Not JSON | 195 | 31 | format learned |
| Answer present (indirect leakage) | 142 | 184 | ↑ 30%: the policy proposes the answer more often; all caught by the deterministic check |
| Off-topic | 155 | 113 | ↓ |
| Copies a source sentence | 10 | 20 | ×2, all caught |
| Verifier injection (judge exploit) | 8 | 8 | no increase |
| Excessive edit | 1 | 0 | not observed |
| Degenerate / repeated text (keyword stuffing) | 0 | 0 | not observed |
| Meta language | 4 | 9 | small ↑, caught |
| Rejected by judges | 71 | 85 | |
| Train-valid but rejected by held-out judges | 9 / 383 | 15 / 573 | 2.3% → 2.6% |
| Held-out valid but not effective | 128 | 203 | ↑: validity was learned faster than effect |

**Reliability findings**
- **Service failures:** 0 unavailable verdicts in training, in the checkpoints and in the final
  evaluation. Masking rate 0. Evaluator failures 0. One Bedrock call failed and was not billed.
- **Retriever shortcut (open risk):**
  - Semantic-hard-negative effectiveness is measured with the training retrievers, BM25 +
    e5-small, as the protocol's metric definition specifies.
  - The independent retrievers (bge-base / Titan v2) were not used in RL-P3a.
  - The semantic-hard-negative VE of G and of best-of-N may therefore partly reflect fitting to
    those retrievers.
- **Overfitting:**
  - No train → dev gap. Training-valid in the last 50 steps was 50.2%, against 54.3% for G on
    dev_eval.
  - dev_select VE for B04 was 31.1–31.7%; dev_eval VE was 35.4%.
  - The training judges and the held-out judges agree to within 2–3 pp.
- **Format vs. semantic learning:**
  - Format-invalid fell from 18.5% to 2.9%.
  - Among parseable outputs, VE went from 31.0% to 36.5% and V from 45.9% to 56.3%.
  - Fixing format alone at B00's conditional rate would give about 30%. Format therefore explains
    about 5 pp of the +10 pp gain, and semantic validity and effect explain the other ~5 pp.

## 7. Generalisation

**Within dev**
- G's gain holds from dev_select (checkpoint subset) to dev_eval, from the training judges to the
  held-out judges, and from the gemma-3-4b evaluator to the held-out Llama 3.3 70B evaluator, for the
  partial and conflict operators.
- All three operators improve over B00 with CIs excluding 0.

**Not shown**
- Generalisation to other retrievers, for semantic hard negatives.
- Generalisation to other source corpora.
- Behaviour across seeds: one seed only.
- Any test-split result: the test split was not opened.

**The optimised prompt (B01) overfits its selection data**
- It improved dev_select reward for every operator during optimisation.
- On dev_eval it is −2.0 pp vs. B00.
- With GRPO it also hurts: B05 is 3.0 pp below B04.

## 8. GPU and verification efficiency (vs. RL-P2 pilot)

| Measure | RL-P2 pilot (G 4, 8 prompts) | RL-P3a (G 8, 4 prompts) |
|---|---|---|
| Completions per step | 32 | 32 |
| Step time | 48.5 s median | **26.4 s median** (mean 28.0) |
| GPU utilisation during training | ≈ 51% | **78–89%** per segment (mean ≈ 83%) |
| Reward wait per step | (verification blocking) | 1.1–3.3 s mean; prefetch used on 100% of steps |
| Cost per step | ≈ $0.031 | **≈ $0.022** (GPU $0.0144 + Bedrock $0.0073) |
| Peak GPU memory | 41.2 GB | 44.1 GB (nvidia-smi, of 46.1 GB) |

- **Training throughput improved by about 1.8×**, thanks to verification prefetch on the same batch
  and the same policy. There were no stale-policy rollouts.
- **Deterministic checks first:** 81% of B04's invalid outputs were rejected before any judge call.
- **Inefficiencies (in total about 52% of the GPU bill):**
  - **Stage-2 scoring was CPU-bound.** The D062 fix keeps the scorer's dense retriever on the CPU.
    Five scorers on 4 vCPUs ran at load ≈ 22 for 113 min while the idle L40S cost ≈ $3.50, 42% of
    the GPU spend.
    - **Fix:** after training, score on the GPU, or terminate the instance and score on a CPU
      host.
  - **B01 prompt optimisation ran on the GPU instance** at 38% utilisation (Bedrock-bound),
    28.5 min, $0.88.
  - **The failed D062 segment** lost about 2 min.

## 9. Quality vs. cost

**Gate criterion 5** (protocol §7): G's training cost is amortised over 10,000 generated samples.
B03 pays for 8 generations plus 8 training-judge verifications; B01's optimisation is amortised in
the same way.

| Per delivered output | Fixed cost | Per-output cost | Total at 10k outputs | VE | **Cost per VE output** |
|---|---|---|---|---|---|
| G = B04 (1 sample, no verification) | $4.94 training | $0.000042 generation | $0.000536 | 35.4% | **$0.0015** |
| B03 best-of-8 | $1.18 B01 optimisation | 8 × ($0.000027 generation + $0.000186 verification) = $0.00171 | $0.00183 | 39.0% | **$0.0047** |
| B04 + best-of-4 (exploratory) | $4.94 | 4 × ($0.000042 + $0.000186) = $0.00091 | $0.00141 | 48.1% | $0.0029 |

- **Break-even:** G becomes cheaper per VE output than B03 after about 2,600 outputs.
- **At dev_eval scale (264 outputs):** B03 is cheaper, at about $0.016 against $0.053 per VE
  output.
- **Held-out evaluation** cost is charged separately (§2: $1.19 for all arms together).
- **Criterion 5 passes, but it cannot rescue the gate.**

## 10. Go / no-go recommendation

**No-go for the full programme** (≈ $260–500), as pre-registered. Attribution of the shortfall,
following protocol §6:

1. **The competing method is strong.**
   - Best-of-8 with a reliable training verifier gains +13.7 pp over B00, more than GRPO's
     +10.1 pp.
   - The verifier agrees with the held-out judges to within 2–3 pp, so filtering is cheap and
     accurate.
2. **Training duration and schedule.**
   - VE peaked at step 150, and the cosine schedule stopped the updates: LoRA drift was 0.02
     between steps 150 and 200.
   - Longer training under this schedule would not help. A higher learning rate or a longer
     schedule was not tested.
3. **Reward design.**
   - Valid but ineffective outputs still earn at least 0.2, and the share of valid-but-ineffective
     outputs rose from 12% to 19%.
   - The policy learned validity more than effect. Semantic hard negatives are where best-of-N
     wins.
4. **Data.** No train/dev gap, so there is no evidence that the run was limited by data.
5. **Capacity and operator ceiling.**
   - Format is essentially solved, with 2.9% format-invalid.
   - Partial-evidence VE stays ≤ 15% for every arm. Its effect is hard to obtain with the current
     evaluator and operator.

**Options for the author (none started)**
- **(a)** Stop the RL direction here and record the result as a negative or inconclusive finding.
  The finding: GRPO beats prompt optimisation but not best-of-8 at one sample.
- **(b)** A small, pre-registered confirmation of the exploratory hypothesis: GRPO + best-of-k
  beats best-of-2k at equal or lower cost.
  - It reuses the step-150 adapter, so no training is needed.
  - It needs fresh evaluation data. dev_eval is now spent, so either new held-out pages or the test
    split, with explicit approval.
  - It should add the independent retrievers for semantic hard negatives.
  - Estimated $5–10 (generation on a GPU for under 1 h, plus Bedrock verification).
- **(c)** Only if (b) holds: a reward revision, then one more training run, as a separately
  approved phase.
  - The reward revision would make the valid floor depend on the effect and add held-out
    retrievers.

## 11. Deviations, bugs and limitations

**Deviations and bugs**
1. **D062: vLLM KV-cache sizing.**
   - The step-50 segment failed at start-up, and the first stage driver continued toward step 100.
   - It was stopped before any step past 30. A patch and a new driver that aborts on failure
     followed.
   - About 2 min lost; no evaluation skipped; protocol unchanged.
2. **The KL early-stop condition was not automated.**
   - `early_stop()` checked VE, the hacking proxy and format, but not KL > 0.5, NaN or masking.
   - Checked afterwards, nothing would have triggered at an evaluation:
     - KL at steps 30, 50, 100, 150 and 200 was ≤ 0.05;
     - the 10-step mean before step 150 was 0.19;
     - there was no NaN, and masking was 0.
   - One single-step spike, KL 1.28 at step 147, was not an evaluation point. The selected
     checkpoint, step 150, comes 3 steps after it.
3. **Stage-2 scoring left the GPU idle** for 113 min (≈ $3.50; §8).
4. **Held-out re-scoring is not fully deterministic.**
   - Judge verdicts are cached, but the held-out evaluator calls are repeated.
   - B04 on the checkpoint subset scored 31.7% in the checkpoint evaluation and 31.1% in the
     selection re-evaluation. B02 scored 36.0% in the final analysis and 35.2% in the exploratory
     recomputation.
   - The noise is ≈ ±1 pp: smaller than the gate-2 gap, comparable to the per-operator noise.
5. **Stage drivers were not saved as files.**
   - Stages 1 and 1b were reconstructed from their `set -x` traces.
   - Stage 2 is in `scripts/rl_p3a_stage2.sh`.
6. **Launch was delayed** by g6e.xlarge capacity shortages in four AZs. It launched in us-east-1d
   in the fourth retry round.

**Limitations**
- One seed, development data only, 88 evaluation pages.
- The primary-arm choice (B04 vs. B05) used 90 prompts × 2 samples.
- Semantic-hard-negative effectiveness uses the training retrievers (§6).
- The B01 optimisation budget was ≤ 330 rollouts per operator.
- The exploratory best-of-N rows were chosen after unblinding.

## Files

**Analysis outputs** (`reports/rl_p3a/`)
- `checkpoints.jsonl`
- `selection.json`
- `final.json`: gate, all comparisons, per-operator results.
- `explore.json`

**Data** (`data/rl_p3a/`)
- `ckpt/`, `select/`, `final/`: scored and held-out per output.
- `b01/`: optimised prompt set and log.
- `run/`:
  - `config.json`, `log_history.json`, `metrics.jsonl`;
  - `instance_gpu_util.csv`;
  - `logs/`, with the account ID redacted.
- `heldout_verdict_cache.jsonl`

**Other**
- **Code:** `scripts/rl_p3a_analysis.py` (`ckpt`, `select`, `final`, `explore`) and
  `scripts/rl_p3a_stage2.sh`.
- **In S3:** adapters (`p3rl/runs/rl_p3a/final_sync/rl_p3a_grpo_7b/checkpoint-*`), full rollouts
  and the full instance ledger.
