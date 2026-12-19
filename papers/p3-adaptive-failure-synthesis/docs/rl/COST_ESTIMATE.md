# Paper 3 / RL-P0 — Training and inference cost estimate

**Prices (2026-12-06, us-east-1, read-only Price List API):**
- g6e.xlarge $1.861/h; g5.xlarge $1.006/h; g6.xlarge $0.805/h (on demand);
- S3 Standard $0.023 / GB-month;
- Titan Text Embeddings v2 $0.02 / M tokens;
- Bedrock LLM prices: `../../configs/bedrock_prices_us-east-1_2026-12-06.json`.

**Per-call verification cost** (P2, measured): ≈ $0.00045 per verified completion (two judges);
evaluator calls ≈ $0.00005 (gemma-3-4b). GPU step times come from
[GRPO_TRAINING_DESIGN.md](GRPO_TRAINING_DESIGN.md) §4 and are **±50% until measured in RL-P2**.

**Spent so far on Paper 3:** $1.41 (P1 $0.07, P2 $1.35), under the current $20 cumulative cap.
The RL direction needs a new budget approval.

## 1. RL-P2 pilot (one g6e.xlarge, on demand)

| Item | Assumption | Expected $ |
|---|---|---|
| Bootstrap, model download, environment check | 0.75 h | 1.40 |
| Memory / throughput profiling (7B: G 4 / 8, completion 256 / 384) | 1.0 h | 1.86 |
| Debug GRPO, Qwen2.5-1.5B, 50 steps | ≈ 0.3 h | 0.56 |
| 7B GRPO, 30 steps at ~90 s | ≈ 0.75 h | 1.40 |
| Checkpoint kill / resume test | 0.25 h | 0.47 |
| B00 / B01 sanity generation on dev (vLLM) | 0.25 h | 0.47 |
| Buffer (debugging, re-runs) | 1.5 h | 2.79 |
| *Optional:* g5.xlarge QLoRA profiling | 1.5 h | 1.51 |
| Bedrock reward calls (≈ 2,600 completions; 70% reach the judges) | | 1.3–2.0 |
| Held-out judge subsample on dev evaluations | | 0.2–0.5 |
| EBS 200 GB gp3, a few days; S3; CloudWatch | | 1.0–2.0 |
| **Pilot total** | | **≈ $12–16 expected; ≤ $25 with overruns** |

**Proposed pilot cap: $30**, enforced by the GPU-hours guard and Bedrock `BudgetGuard`; AWS
Budgets alerts at 50 / 80 / 100%.

## 2. RL-P3 controlled experiments + RL-P4 confirmatory evaluation

| Block | Assumption | GPU h | GPU $ | Bedrock $ |
|---|---|---|---|---|
| B02, B03 GRPO × 3 seeds | 6 runs × 400 steps × ~90 s ≈ 10 h each | 60 (40–90) | 112 (74–168) | 54 (6 × 400 × 64 × 0.7 × $0.0005) |
| Ablations: β = 0, R-attack, R-valid-only (1 seed) | 3 × 10 h | 30 | 56 | 27 |
| B01 prompt optimisation (GEPA-class), 3 operators | ~3,000 rollouts / operator on vLLM; reflection LM on Bedrock | 3 | 6 | 15–25 |
| B04 SFT × 3 seeds | best-of-8 data on train (36k generations) + 1.5 h training each | 6.5 | 12 | 13 |
| B05 best-of-N (N up to 16) on test | 28.8k generations | 1.5 | 3 | 10 |
| Held-out evaluation, 12 systems × 1,200 test inputs × 3 operators | generation on GPU; 2 held-out judges ($0.0006) on all; 2 held-out evaluators ($0.002) on valid outputs | 3 | 6 | 26 + 60 |
| Storage (S3), monitoring, EBS during runs | | | 15 | |
| Overhead for debugging / re-runs (20% of GPU) | | 15 | 28 | |
| **Total, core (without ablations)** | | **≈ 89** | **≈ $180** | **≈ $180–190** |
| **Total, with ablations** | | **≈ 119** | **≈ $235** | **≈ $205–215** |

**Range for RL-P3 + RL-P4: $300–550.**
- Core design at expected step time: ≈ $360.
- With ablations: ≈ $450.
- The bounds reflect ±50% GPU step time and evaluator / judge token counts.

The estimate is refined after RL-P2 measures actual step time and reward cost.

## 3. Cost-reduction levers (not assumed above)

- Shorter prompts (passage ≤ 400 tokens) and completions (≤ 256): about −25% GPU time.
- G = 4 with more prompts per step if the variance allows: lower generation cost.
- Evaluate behavioural effects on a 50% subsample of valid outputs: −$30.
- Skip test-x for B02 (keep it for B00 / B01 / B03 / B05): −15% evaluation.

## 4. Inference economics (RQ5)

Each method is reported as valid samples per $ at deployment, plus a **break-even volume**: the
number of samples after which GRPO's training cost is recovered relative to B01 or B05.

**Inference cost of a self-hosted 7B on g6e** with vLLM: at ≈ 1,500–2,500 tokens/s batched and
≈ 300 tokens per sample, ≈ 18–30k samples per hour, i.e. ≈ $0.00006–0.0001 per raw sample.

This is cheaper than the Bedrock generators in P2 ($0.0001–0.0008 per sample), but needs a
running GPU. Verification, at ≈ $0.00045 per sample, dominates either way, as in P2.

## 5. RL-P1 update: pilot budget proposal and measured verification savings

**Proposed RL-P2 budget: $30 incremental**, accounted separately from the $1.41 already spent
(ledger phase `RL-P2`; total cap $31.41).

| Item | Expected |
|---|---|
| GPU, g6e.xlarge, ≈ 4.5–6 h | $8.4–11.2 |
| Bedrock reward verification + judge tests | $1.5–2.5 |
| EBS / S3 / CloudWatch | $1–2 |
| Optional g5.xlarge profiling | $1.5 |
| **Pilot total** | **$12–16 expected, ≤ $25 with overruns** |

**Measured offline in RL-P1** (`reports/rl_p1/`):
- deterministic pre-filter: 16–35% of outputs never reach the judges;
- cascade with short-circuit: 0–8% saving on P2-like data (*(Corrected 2026-12-19, D107: previously 0–4%)* (more for a weaker policy);
- cache: ≈ 10% duplicate requests;
- local NLI pre-filter: no saving (0 / 28 judge rejections caught).

**Revised RL-P3 + RL-P4 verification and evaluation:** ≈ $140–160, down from ≈ $205. This uses
caching, plus held-out evaluators and judges on a stratified 50% subsample. The revised total is
≈ $260–500 and is not requested now.

