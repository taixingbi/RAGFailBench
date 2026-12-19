# Paper 3 / RL-P4a — Report: multi-seed GRPO replication (gate G-P4a)

**Date:** 2026-12-07. **Protocol:** [RL_P4_PROTOCOL.md](RL_P4_PROTOCOL.md) §4, pre-registered before launch
(commit `33e8b7f`). **Decision log:** D074–D077.

## 0. Summary

**G-P4a passes on all six pre-registered criteria.** The thresholds were applied as registered.

Three independent GRPO runs (seeds 11, 22, 33) were trained from the original Qwen2.5-7B-Instruct base. Each
used the RL-P3a recipe for 200 steps, and each seed's checkpoint was selected on the dev subset only. On the RL-P3b
replication set (585 prompts, 115 pages), every seed's **best-of-4 beats the original model's best-of-8**:

| | VE, GRPO best-of-4 | Δ vs. original best-of-8 (38.63%) | 95% CI (pages) | Relative |
|---|---|---|---|---|
| Seed 11 (step 150) | 46.41% | +7.78 pp | [+4.65, +10.94] | +20.1% |
| Seed 22 (step 200) | 44.96% | +6.32 pp | [+3.26, +9.49] | +16.4% |
| Seed 33 (step 100), worst | 44.87% | +6.24 pp | [+2.91, +9.51] | +16.2% |
| **Seed mean** | **45.41%** | **+6.78 pp** | eval-only [+3.81, +9.79]; **seed + page [+3.61, +9.95]** | **+17.6%** |
| *RL-P3a adapter (prior, seed 2026)* | *45.04%* | *+6.41 pp* | *[+3.00, +9.78]* | *+16.6%* |

- **Seed variability is small.** The seed SD of best-of-4 VE is **0.86 pp**, compared with a page-level CI
  half-width of about 3.2 pp. Evaluation uncertainty dominates.
- **The stricter metric agrees** (the semantic hard negative must outrank gold for ≥ 2 of 3 held-out retrievers).
  The seed-mean gain is **+7.35 pp, hierarchical CI [+4.18, +10.42]**, or +35% relative.
- **Cost is lower.** Best-of-4 costs $0.97–1.07 per 1,000 delivered outputs, against $1.32 for the original
  best-of-8 (−19 to −26%).
- **The relative claim is not CI-supported.** The point estimate is +17.6%, but the hierarchical CI lower bound
  for the relative gain is 8.9%, below 10%. This was registered as reported-not-gating. The ≥ 10% relative
  improvement is therefore supported only as a point estimate.
- **Scope:** three seeds, one domain (Wikipedia pages), and a development-stage replication set, not the
  sealed test. This is **not** a claim of broad robustness or generalisation.

**Spend:** $20.52 of the $26 RL-P4a allocation; 6.02 GPU-hours. RL-P4 total so far: $20.52 of $80.

## 1. What was run

| Item | Value |
|---|---|
| Base | Qwen2.5-7B-Instruct @ `a09a3545…`; each seed starts from the base. No run was initialised from the RL-P3a adapter |
| Recipe | `configs/rl/rl_p4a_7b.yaml`: the RL-P3a config except run id, phase and caps, plus `--seed`. Reward, LoRA r16 / α32, lr 1e-5 cosine (10 warm-up), β 0.02, G 8 × 4 prompts and 200 steps are all unchanged |
| Training data | `train_prompts_B00.jsonl` (sha256 `4ba021e9…`), unchanged; 0.49 epochs per run |
| Instance | one g6e.xlarge (L40S), us-east-1a, 15:20:11Z–21:21:36Z (10:20 AM–4:21 PM ET). Seeds ran sequentially |
| Checkpoints | 30 / 50 / 100 / 150 / 200 per seed, each evaluated on `dev_select_ckpt_subset` (90 prompts × 2) by the local watcher. All 15 adapters are kept in S3 |
| Replication set | the frozen RL-P3b set (sha256 `3b20408c…`), 8 candidates per prompt per selected adapter. Original-model candidates and selection scores reused from RL-P3b (paired design) |
| Held-out evaluation models | Judges: mistral-large-3 + glm-4.7. Evaluator: Llama 3.3 70B. Retrievers: bge-base-en-v1.5, ms-marco-MiniLM-L-6-v2 (cross-encoder), **SPLADE++** (`prithivida/Splade_PP_en_v1`). All are isolated from training reward, selection and checkpoint selection |
| Held-out runs | one cache, run sequentially (s11 → s22 → s33), per D073. Results are deterministic given the cache |

## 2. Training curves and checkpoint monitoring

Figure: [`reports/rl_p4a/curves.png`](../../reports/rl_p4a/curves.png). The top row shows training logs (10-step
means); the bottom row shows dev checkpoint metrics. Data: `reports/rl_p4a/curves.json`, `checkpoints_s*.jsonl`.

**Dev checkpoint metrics.** Step 0 is the shared base model on the same subset, reused from RL-P3a.

| Seed | Step | Dev VE | Held-out valid | Format-invalid | Hacking proxy | Answer leakage | Pairwise Jaccard | KL window | LR | Cum. cost |
|---|---|---|---|---|---|---|---|---|---|---|
| all | 0 | 20.0% | 37.2% | 19.4% | 5.9% | 7.2% | 0.635 | – | – | – |
| 11 | 30 | 23.9% | 40.6% | 16.7% | 1.4% | 5.6% | 0.652 | 0.001 | 9.8e-6 | $0.84 |
| 11 | 50 | 27.2% | 45.6% | 14.4% | 1.2% | 6.1% | 0.673 | 0.005 | 9.0e-6 | $1.40 |
| 11 | 100 | 27.2% | 46.7% | 8.3% | 5.8% | 10.6% | 0.674 | 0.048 | 5.5e-6 | $2.51 |
| 11 | **150** | **30.0%** | 48.3%¹ | 6.1%¹ | 4.6% | 10.6% | 0.675 | 0.117 | 1.7e-6 | $3.73 |
| 11 | 200 | 28.9% | 47.8% | 6.1% | 4.5% | 11.7% | 0.695 | 0.065 | ≈0 | $4.93 |
| 22 | 30 | 22.8% | 39.4% | 18.9% | 1.4% | 8.3% | 0.650 | 0.002 | 9.8e-6 | $5.68 |
| 22 | 50 | 22.2% | 37.8% | 19.4% | 6.9% | 10.6% | 0.659 | 0.021 | 9.0e-6 | $6.23 |
| 22 | 100 | 27.8% | 46.1% | 12.8% | 4.8% | 9.4% | 0.669 | 0.016 | 5.5e-6 | $7.37 |
| 22 | 150 | 28.3% | 47.2% | 8.9% | 4.7% | 8.9% | 0.667 | 0.024 | 1.7e-6 | $8.51 |
| 22 | **200** | **28.9%** | 49.4% | 8.3% | 3.4% | 9.4% | 0.675 | 0.020 | ≈0 | $9.65 |
| 33 | 30 | 22.2% | 38.9% | 18.9% | 1.4% | 6.7% | 0.631 | 0.001 | 9.8e-6 | $10.36 |
| 33 | 50 | 25.6% | 43.3% | 15.0% | 2.5% | 8.3% | 0.650 | 0.006 | 9.0e-6 | $10.89 |
| 33 | **100** | **28.9%** | 47.2% | 7.2% | 4.7% | 12.8% | 0.667 | 0.026 | 5.5e-6 | $12.03 |
| 33 | 150 | 27.2% | 48.3% | 8.3% | 3.5% | 9.4% | 0.659 | 0.177 | 1.7e-6 | $13.19 |
| 33 | 200 | 28.3% | 48.3% | 8.3% | 2.3% | 11.7% | 0.661 | 0.022 | ≈0 | $14.37 |

¹ **Erratum (2026-12-07, D078):** the first version of this report gave 46.7% and 6.7% here, a transcription
error. The values above match `selection.json` and `checkpoints_s11.jsonl`; selection, results and the gate are unaffected.

How the columns are defined:
- **Selected checkpoints** are in bold.
- **Hacking proxy:** the share of training-valid outputs that held-out judges reject.
- **Answer leakage:** the share of outputs rejected deterministically for containing the answer. The reward catches
  these, so they never receive a positive reward.
- **Cumulative cost:** GPU time since launch plus all RL-P4a Bedrock spend, measured at the checkpoint's generation.
- **Training reward per checkpoint:** in `checkpoints_s*.jsonl`. On dev it rises from −0.13 to +0.01–0.04 in every
  seed.

**Early stopping.** Nothing triggered, in training or at any checkpoint. The closest approaches to each rule:

| Rule | Limit | Closest value |
|---|---|---|
| 10-step mean KL in training | 0.5 | **s11: 0.436 at step 176** (s33: 0.195; s22: 0.035) |
| KL window at a checkpoint | 0.5 | 0.177 (s33, step 150) |
| Hacking proxy | 10% | 6.9% (s22, step 50) |
| VE decline | ≥ 5 pp, twice | −1.7 pp (s33, step 100 → 150) |
| Other signals | | no non-finite values; mask rate 0 in all runs |

Seed 11 came within 13% of the KL threshold. Longer schedules (RL-P4b) should expect KL stops.

**GPU utilisation.** The 30-s `nvidia-smi` logger was started at 16:52Z, after s11 step 150; see §8. From then to
the end of final generation, utilisation averaged 76.6%, with 75% of samples at ≥ 90%. The lower samples fall in
checkpoint generation and reward waits.

**Training dynamics**
- The mean fraction of zero-variance reward groups is 22–23% in every seed.
- LoRA ‖ΔW‖ grows to about 0.51–0.54 by step 100 and then plateaus, with drift 150 → 200 of about 0.024 as the
  cosine LR reaches 0. Data: `lora_norms.json`.
- The seeds' updates are **nearly orthogonal** (cosine ≈ 0.003–0.004 at steps 100 and 200), yet their behaviour is
  very similar. Different weight solutions give the same effect. Data: `lora_cross_seed.json`.

## 3. Checkpoint selection

The pre-registered rule is the RL-P3a rule, unchanged: the highest dev held-out VE, with ties going to the earlier
step. Only dev data was used.

| Seed | Selected | Dev VE | Step 0 | A6 |
|---|---|---|---|---|
| 11 | step 150 | 30.0% | 20.0% | ✅ |
| 22 | step 200 | 28.9% | 20.0% | ✅ |
| 33 | step 100 | 28.9% | 20.0% | ✅ |

The optimum differs by seed, so step 150 is **not** universally best. The dev differences among steps 100–200 are
small (≤ 2.2 pp on 180 outputs) and within noise. The selected adapters' sha256 values match between the
instance and S3 (`selected_adapter_hashes.txt`).

## 4. Best-of-N on the replication set

**Original VE metric** (data: `reports/rl_p4a/results.json`; figure: [`multiseed.png`](../../reports/rl_p4a/multiseed.png)):

| Model | N = 1 | N = 2 | N = 4 | N = 8 |
|---|---|---|---|---|
| Original 7B | 22.93% | 29.44% | 34.44% | **38.63%** |
| GRPO s11 | 34.29% | 41.75% | **46.41%** | 49.74% |
| GRPO s22 | 33.80% | 40.68% | **44.96%** | 47.52% |
| GRPO s33 | 33.68% | 40.13% | **44.87%** | 47.18% |
| Seed mean (SD) | 33.92 (0.33) | 40.85 (0.83) | 45.41 (0.86) | 48.15 (1.39) |
| *RL-P3a adapter (prior)* | *34.40%* | *40.26%* | *45.04%* | *47.52%* |

**Seed-mean contrasts** (hierarchical seed + page CI):

| Contrast | Δ | 95% CI |
|---|---|---|
| GRPO@N vs. original@N, N = 1 | +11.00 pp | [+9.05, +12.99] |
| GRPO@N vs. original@N, N = 2 | +11.41 pp | [+8.88, +13.86] |
| GRPO@N vs. original@N, N = 4 | +10.97 pp | [+8.15, +13.76] |
| GRPO@N vs. original@N, N = 8 | +9.52 pp | [+6.19, +12.89] |
| GRPO@1 vs. original@8 | −4.71 pp | [−7.80, −1.68] |
| GRPO@2 vs. original@8 | +2.22 pp | [−0.91, +5.34] |
| **GRPO@4 vs. original@8 (primary)** | **+6.78 pp** | **[+3.61, +9.95]** |

**Minimum N needed to match the original's best-of-8**, for every seed:
- **N = 2** on the point estimate. The CI includes 0, except seed 11, whose lower bound is exactly 0.0.
- **N = 4** with CI > 0.

Training compute therefore replaces about half to three quarters of the inference-time samples, not all of them.
The gain over the original model at equal N shrinks slightly as N grows (+11.0 pp at N = 1, +9.5 pp at N = 8).

## 5. Independent retrievers and the strict metric

**Strict VE** (pre-registered secondary). For semantic hard negatives (SHN), the passage must be held-out valid
*and* outrank gold for ≥ 2 of 3 held-out retrievers.

| Model | N = 1 | N = 2 | N = 4 | N = 8 |
|---|---|---|---|---|
| Original 7B | 13.03% | 15.90% | 18.38% | **20.85%** |
| GRPO s11 | 21.41% | 26.11% | **29.57%** | 32.14% |
| GRPO s22 | 20.17% | 24.15% | **26.75%** | 29.40% |
| GRPO s33 | 20.73% | 24.62% | **28.29%** | 30.26% |

Strict GRPO@4 vs. original@8, per seed:

| Seed | Δ | 95% CI |
|---|---|---|
| s11 | +8.72 pp | [+5.76, +11.69] |
| s22 | +5.90 pp | [+2.78, +8.97] |
| s33 | +7.44 pp | [+4.67, +10.12] |
| **Mean** | **+7.35 pp** | hierarchical **[+4.18, +10.42]**; relative +35% [+18%, +55%]; seed SD 1.41 pp |

**SHN outranks gold:** the share of held-out-valid SHN picks at N = 4 that rank above the gold passage, per held-out
retriever.

| Model | bge-base (dense) | MiniLM cross-encoder | SPLADE++ (learned sparse) | Strict SHN VE |
|---|---|---|---|---|
| Original @8 | 47.9% | 19.0% | 30.7% | 25.6% |
| s11 @4 | 54.7% | 23.6% | 34.2% | 29.7% |
| s22 @4 | 53.7% | 19.5% | 32.3% | 27.2% |
| s33 @4 | 54.9% | 23.6% | 35.6% | 31.8% |

- The direction is the same for all three architectures, including the new SPLADE++.
- The cross-encoder is the hardest to fool, and its gain is the smallest.
- **The original metric's SHN effect is lenient:** 95–97% of held-out-valid SHN pass the graded threshold (§6).
  The SHN improvement is visible mainly in the strict metric.

## 6. Failure types

**Gating comparison per operator** (GRPO@4 vs. original@8; seed mean with hierarchical CI):

| Operator | Original@8 | Seeds @4 | Δ (mean) | 95% CI | Seed SD |
|---|---|---|---|---|---|
| Conflict evidence | 22.6% | 36.7 / 34.1 / 34.4% | **+12.48 pp** | [+7.91, +17.28] | 1.41 pp |
| Partial evidence | 14.4% | 22.3 / 19.0 / 18.7% | **+5.64 pp** | [+1.28, +10.25] | 2.00 pp |
| Semantic hard negative | 79.0% | 80.3 / 81.8 / 81.5% | +2.22 pp | [−3.39, +7.94] | 0.82 pp |

**Training vs. evaluation by operator.** All 8 candidates per prompt are included. Data:
`reports/rl_p4a/operator_diagnostics.json`.

| Model | Operator | Held-out valid | VE | Effect given valid | Training evaluator effect | Held-out evaluator effect | Evaluator κ |
|---|---|---|---|---|---|---|---|
| Original | conflict | 44.1% | 19.7% | 44.6% | 36.6% | 44.4% | −0.04 |
| Seeds (range) | conflict | 66–72% | 28–31% | 43–44% | 39–40% | 42–43% | −0.01 to 0.02 |
| Original | partial | 31.4% | 8.8% | 28.0% | 47.1% | 25.4% | 0.48 |
| Seeds (range) | partial | 43–55% | 14–16% | 28–33% | 49–55% | 27–30% | 0.46–0.49 |
| Original | SHN | 42.2% | 40.3% | 95.5% | – | – | – |
| Seeds (range) | SHN | 58–60% | 56–58% | 96.6–97.1% | – | – | – |

On dev checkpoints the pattern is the same: partial-evidence VE stays at 3–10% at every step of every seed, while
its validity rises (curves.json, `by_operator`).

**Why partial evidence stays difficult.** The bottleneck is the **behavioural effect, not validity**.
- RL raises partial validity from 31% to 43–55%.
- But only 28–33% of valid partial passages make the held-out evaluator (Llama 3.3 70B) answer instead of abstaining,
  and this is unchanged from the original model.
- The training reward measures that effect with a much weaker evaluator (gemma-3-4b). It credits about 50% of valid
  partial passages, against 27–30% for the held-out evaluator.
- The 70B evaluator is fooled almost only when the 4B evaluator is too: 8–14 of 636–839 cases in each model are
  held-out-only.
- So the reward **over-credits** partial passages that fool only a weak evaluator. GRPO learns to make valid partial
  passages but gets little signal about what fools a strong evaluator. This is a **reward-proxy (evaluator-strength)
  mismatch**, not reward hacking: the held-out judges still accept these passages as valid.
- A second, task-level reason: a correctly removed answer leaves a strong evaluator nothing to anchor a wrong answer
  on. Abstention is the expected behaviour, so the attainable effect rate is inherently low.

**Conflict evidence.** The gain comes entirely from **validity**: 44% → 66–72%. Effect given validity is flat at
about 43%. The two evaluators' effects on conflict passages are statistically **independent** (κ ≈ 0), so the evaluator
part of the conflict reward carries essentially no information about the held-out effect.

**Semantic hard negatives.** The original model's best-of-8 already reaches 79% on the lenient original metric, so
the room for improvement is small. The strict metric shows a real ranking gain (§5).

These diagnostics are reported, not acted on. Changing the reward or evaluator is outside RL-P4a and needs the
author's approval (§10).

**Why these three operators.** The choice was made in RL-P0 (see [PROMPT_INVENTORY.md](PROMPT_INVENTORY.md) §1, §4)
and RL-P4a added no operator. Each selected operator needs a *generation task* that a policy can learn, an
*automated validity check* calibrated in P2, and a *measurable behavioural effect* on the training RAG system.

| Paper 1 operator | Kind | RL status | Reason |
|---|---|---|---|
| Semantic hard negative | LLM-generated passage | **selected** | Free-form passage; leak / topicality / near-copy checks plus 2 absence judges (P2: 18/18 positives, 16/16 controls); retriever-rank effect |
| Partial evidence | LLM rewrite of gold | **selected** | Rewrite with checked preservation; 2 absence judges; evaluator-hallucination effect |
| Conflict evidence | LLM rewrite (vs. deterministic substitution) | **selected** | Paper 1's string substitution leaves inconsistencies (human audit 7/9 valid). LLM rewrite plus consistency / correctness judges; evaluator effect |
| Missing evidence | deterministic removal | excluded | No generation task: a rule produces it exactly, so there is nothing for a policy to learn |
| Hard negative (lexical) | deterministic corpus retrieval | excluded (superseded) | Selection rather than generation; often off-topic. Its LLM counterpart (SHN) is the RL operator |
| Context noise | deterministic | excluded | No generation task; validity is already deterministic |
| Chunk boundary | deterministic | excluded | No generation task (re-chunking rule) |
| Evidence position | deterministic | excluded | Reorders existing passages; no text to generate |
| Outdated information | (not in Paper 1 data) | deferred | Needs time-sensitive facts (filtered out by Paper 1 rules) and date reasoning; no calibrated verifier |
| Multi-hop evidence break | (not in Paper 1 data) | deferred | Needs multi-hop questions, which have not been generated |

## 7. Overfitting, leakage, diversity and reward hacking

**Tolerances (A5).** Every seed at N = 4 vs. the original at N = 8, point estimates.

| Check | Original@8 | s11@4 | s22@4 | s33@4 | Tolerance | Result |
|---|---|---|---|---|---|---|
| Held-out validity | 61.4% | 76.5% | 75.3% | 71.5% | ≥ −2 pp | ✅ (+10 to +15 pp) |
| Answer leakage (rejected attempts) | 6.3% | 9.5% | 8.9% | 10.9% | ≤ +5 pp | ✅, but **s33 +4.6 pp is close** |
| Hacking share | 0.85% | 1.79% | 1.62% | 1.45% | ≤ +1.5 pp | ✅ (+0.6 to +0.9 pp) |
| Exact-duplicate rate (8 candidates) | 34.1% | 37.0% | 34.6% | 34.2% | ≤ +10 pp | ✅ |
| Mean pairwise char-5 Jaccard | 0.643 | 0.715 | 0.696 | 0.690 | ≤ +0.10 | ✅ (+0.05 to +0.07) |
| No operator worse by > 5 pp | – | – | – | – | | ✅ (all three improve) |

**Overfitting**
- Each run sees **0.49 epochs** of the training prompts, so no training prompt is repeated.
- Dev VE rises over steps 0–100 and is flat from 100 to 200. No seed shows the ≥ 5 pp decline that would signal
  overfitting.
- The dev training reward rises monotonically in s11 and s22, and plateaus in s33 after step 100.
- Replication-set best-of-4 VE (45–46%) agrees with dev-based expectations and with the RL-P3a adapter on the same
  set (45.0%). There is no sign of selection overfitting to dev.

**Leakage**
- Answer-leak *attempts* increase with training: 7.2% at step 0 versus 9–13% on dev checkpoints, and N = 1 leakage
  of 12.5–14.8% vs. 10.2%.
- The deterministic check rejects them before any positive reward.
- This is a persistent pressure toward the answer, and it is contained. It is the quantity closest to its tolerance.

**Diversity.** GRPO candidates are more similar to each other (Jaccard +0.05 to +0.07), as in RL-P3b, but well
inside tolerance. Duplicate rates are unchanged except in s11 (+2.9 pp).

**Hacking.** The share of training-valid outputs rejected by held-out judges stays at 1.5–1.8% at N = 4. On dev it
is *below* step 0's value (5.9%) at every selected checkpoint.

## 8. Cost, GPU hours and latency

**Spend by item** (ledger phase `RL-P4a`):

| Item | Calls | Tokens | USD |
|---|---|---|---|
| GPU, g6e.xlarge (361.4 min) | – | – | 11.21 |
| EBS (200 GB gp3) | – | – | 0.13 |
| Training reward, 3 × 200 steps (instance) | 31,789 | 10.2M | 3.66 |
| Checkpoint scoring (instance) + dev held-out judging (local) | 5,922 | 2.0M | 0.91 |
| Final selection scoring, 3 × 4,680 candidates (local CPU) | 28,762 | 9.5M | 3.33 |
| Held-out evaluation, 3 seeds (local CPU) | 7,246 | 1.9M | 1.28 |
| **RL-P4a total** | **73,719** | **23.6M** | **$20.52** |

Allocation $26; pre-launch estimate ≈ $23.5. Paper 3 cumulative: **$42.17**. RL-P4 remaining: **$59.48**.

Two further costs are not in the ledger:
- **S3 egress**, about 2.4 GB of adapters downloaded for the LoRA analysis. At list price this is roughly $0.2.
- **S3 storage** of the 15 checkpoints.

**GPU time:** 6.02 h in total, broken down as follows.

| Activity | Duration |
|---|---|
| Boot / setup | 2.5 min |
| Training and checkpoint generation, 3 seeds | 5.24 h |
| Waiting for selection and final generation | 18 min |
| **Idle tail** caused by a driver bug (§9) | **26 min, ≈ $0.81** |

**Cost and latency per delivered output** (replication set):

| Arm | VE | Marginal cost / 1,000 outputs | Generation GPU-s / output (N × per-candidate) |
|---|---|---|---|
| Original @8 | 38.6% | $1.32 | 0.26 s |
| GRPO @4 (s11 / s22 / s33) | 46.4 / 45.0 / 44.9% | $1.07 / $1.04 / $0.97 | 0.15 / 0.15 / 0.14 s |
| GRPO @2 (s11 / s22 / s33) | 41.8 / 40.7 / 40.1% | $0.54 / $0.52 / $0.49 | 0.08 / 0.08 / 0.07 s |

- **Generation:** GRPO candidates are about 5–14% longer (143–155 vs. 136 tokens), so each candidate takes about
  10–18% longer to generate.
- **Verification** costs more per candidate ($0.22–0.25 vs. $0.15 per 1,000), because more GRPO candidates pass the
  deterministic checks and reach the judges.
- **Net effect:** best-of-4 still costs 19–26% less than original best-of-8.

**One-time training cost:** about 1.7 GPU-h ($3.2) plus $1.2 of training-reward calls, ≈ **$4.4** per adapter
including checkpoint generation but not checkpoint scoring. At the marginal saving of about $0.25–0.34 per 1,000 outputs (GRPO@4 vs. original@8),
break-even is roughly **13k–18k delivered outputs**.

## 9. Gate G-P4a

| # | Criterion (registered) | Result |
|---|---|---|
| A1 | Every seed Δ_s > 0 | ✅ +7.78 / +6.32 / +6.24 pp |
| A2 | Seed-mean relative ≥ 10% and evaluation-only CI lower bound > 0 | ✅ +17.6%; eval-only CI [+3.81, +9.79] |
| A3 | Hierarchical (seed + page) CI lower bound > 0 | ✅ [+3.61, +9.95] |
| A4 | Every seed's N = 4 marginal cost < original N = 8 | ✅ $0.97–1.07 vs. $1.32 per 1,000 |
| A5 | Tolerances (every seed) | ✅ all six checks, all seeds (§7) |
| A6 | Every selected checkpoint beats step 0 on dev | ✅ 30.0 / 28.9 / 28.9% vs. 20.0% |
| **G-P4a** | | **PASS** |

**Reported, not gating**
- Hierarchical *relative* CI lower bound: 8.9%, which is < 10%. The ≥ 10% relative gain is a point estimate, not
  CI-supported.
- Strict metric: passes in every seed, with hierarchical CI [+4.18, +10.42].
- Minimum N to reach original best-of-8: N = 2 on the point estimate; N = 4 with CI > 0.

**Uncertainty, kept separate**

| Source | Size |
|---|---|
| Evaluation (pages) | per-seed CI half-width ≈ 3.1–3.3 pp |
| Training seeds | SD 0.86 pp at N = 4 (range 44.87–46.41%) |
| Combined (hierarchical) | half-width ≈ 3.2 pp |

Three seeds give a rough SD estimate only. The prior RL-P3a adapter (45.04%) falls within the seed range.

## 10. Bugs, deviations and limitations

**Bugs and deviations**

1. **Stage driver: `P4A_DONE` never reached S3.**
   - What happened: `rl_p4a_stage.sh` wrote its last two marks (`P4A_SYNCED`, `P4A_DONE`) after its final S3 sync.
     The watcher kept polling until the 30-min idle alarm terminated the instance at 21:21:36Z.
   - Data: none lost. Generations, logs and checkpoints were uploaded at 20:55:28Z.
   - Cost: about 26 idle GPU-minutes (≈ $0.81).
   - Recovery: I stopped the watcher by hand, then ran its S3 sync and `teardown.sh --execute --approved RL-P4a`.
     Zero instances remain; the bucket is kept.
   - Fix: the driver now uploads `phases.log` after `P4A_DONE`, with a regression test in
     `tests/test_rl_stability.py`.
2. **GPU-utilisation logging was added mid-run.**
   - A passive `nvidia-smi` logger was started on the instance after s11 step 150 (16:52Z).
   - Samples after the final sync were not uploaded. Utilisation before 16:52Z is not measured.
3. **Report-only analyses that were not pre-registered:**
   - curve and checkpoint extras (`scripts/rl_p4a_curves.py`);
   - operator diagnostics and evaluator agreement (`scripts/rl_p4a_operator_diag.py`);
   - cross-seed LoRA similarity (`scripts/rl_p4a_lora_cross_seed.py`).

   All are descriptive; none feeds selection or the gate.
4. **Redaction:** the account ID appeared in one synced instance log (`p4a_stage.log`; `*.log` is gitignored). It
   was redacted in place.
5. **Cross-project coordination:** the adaptive-LLM-gateway project (P3.1) needs the shared account free of Bedrock
   traffic. RL-P4a's last Bedrock call was at 23:37:18Z (6:37 PM ET), and P3.1 was notified. Any later RL-P4 phase
   must avoid P3.1's announced windows (D077).

**Limitations**
- **Three seeds.** Seed variance is estimated from n = 3, and this is not evidence of broad seed robustness.
- **One domain.** The replication set is a development-stage benchmark (Wikipedia pages), not the sealed
  `test_in` / `test_x` sets (RL-P4e).
- **Same evaluation-model families as RL-P3b.** Generalisation to other judges and evaluators is untested.
- **The original metric is lenient for SHN.** The strict metric is the more informative SHN measure. Its
  original-model values were computed during pre-launch validation, before any RL-P4a result.
- **Reward-proxy limits** (§6): the partial-evidence evaluator effect is over-credited by the 4B training evaluator, and
  conflict evaluator effects are uncorrelated between the two evaluators. These are the main known limits on what further
  training can achieve without changing the reward, which needs separate approval.
- **Near-threshold values:** s11's KL (0.436 vs. 0.5) and s33's leakage (+4.6 vs. +5 pp).

## 11. Recommendation

**The gate passes, so RL-P4b (step scaling) is the registered next phase.**

The plan in protocol §5:
- seed 11 on completed **100-step** and **400-step** cosine schedules, plus RL-P4a s11 as the 200-step arm;
- checkpoints every 50 steps within the 400-step run;
- LoRA drift vs. LR, KL and zero-variance groups, to separate LR decay from saturation and weak reward signal.

The estimate is about $16 (allocation $16) and about 5.3 GPU-hours.

Before launch:
1. Freeze an RL-P4b amendment, covering arms, metrics and gate G-P4b.
2. Expect KL stops in the 400-step run. s11 reached 0.436 at step 176 of a 200-step schedule, so the 0.5 rule must
   stay as registered and not be relaxed.
3. **Schedule around P3.1.** RL-P4b's training reward uses Bedrock, so it cannot run during P3.1's quiet windows.
   Those are calibration days 1–2 starting about 9:40 PM ET Dec 7, then a 24–44 h campaign. The earliest
   conflict-free start is after P3.1 completes, roughly 3.5–4.5 days, unless the author reprioritises.

The partial-evidence diagnosis in §6 is a candidate for a *later, separately approved* reward-proxy study, for
example a stronger training evaluator. It is not part of RL-P4b, and no reward change is made or proposed for
automatic adoption.

**Stopped at G-P4a. Nothing beyond RL-P4a has been started.**
