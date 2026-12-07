# Paper 3 / RL-P3a — Pre-registered protocol (fixed before any RL-P3a GPU run)

Written 2026-12-07, before launch. The code commit, configuration and data hashes are recorded at
launch in [RL_P3A_REPORT.md](RL_P3A_REPORT.md) §1. Changes after launch are logged as amendments
with reasons; the gate thresholds are never relaxed.

**Status of the evidence:** exploratory. One training seed; dev-only evaluation (no test split
is opened). Not sufficient for publication claims.

## 1. Data

| Split | Content | Use |
|---|---|---|
| train | 549 inputs / 1,647 prompts: 243 from RL-P1 + 306 new verified QA (RL-P3a expansion, 192 new pages) | GRPO, B01 rollouts |
| dev_select | 90 inputs (pages) / 270 prompts | B01 candidate selection, choice between B04 and B05 as the primary GRPO arm, checkpoint evaluation, early stopping |
| dev_select checkpoint subset | 30 inputs per operator = 90 prompts (fixed seed) | intermediate checkpoint evaluations |
| dev_eval | 88 inputs (pages) / 264 prompts | **final method comparison only**; opened once all training and selection are finished |

Splits are by page; isolation checks pass (manifest `data/rl/manifest.json`).

## 2. Arms (same base checkpoint Qwen2.5-7B-Instruct `a09a3545…`)

All arms use the same decoding for evaluation (temperature 0.7, top-p 0.95, max 384 tokens,
seed 2026).

| ID | Method | Samples per dev_eval prompt | Evaluated output |
|---|---|---|---|
| B00 | base model + original prompt (`llm_ops_v1` / `v2`) | 4 | all 4 (single-generation rate) |
| B01 | base model + optimised prompt (GEPA-style; ≤ 330 optimisation rollouts per operator, training reward, reflection LM kimi-k2.5) | 8 (first 4 for single-generation) | samples 1–4 |
| B02 | base model + B01 prompt, **best-of-4** | (samples 1–4 of B01) | the training-reward-best valid sample; none valid = failure |
| B03 | base model + B01 prompt, **best-of-8** | (samples 1–8 of B01) | as B02 |
| B04 | GRPO policy + original prompt | 4 | all 4 |
| B05 | GRPO policy + optimised (B01) prompt | 4 | all 4 |

- Best-of-N uses the **optimised** prompt, so it is the strongest non-RL baseline.
- GRPO arms get **one** generation per evaluated output: no extra evaluation-time sampling.
- **Primary GRPO arm:** the better of B04 and B05 on **dev_select** (held-out valid-and-effective
  rate on the checkpoint subset, at the selected checkpoint). It is chosen before dev_eval is
  opened.

## 3. GRPO training

- **Settings:** 200 steps from the base checkpoint (not the pilot adapter); LoRA r 16; lr 1e-5
  cosine with 10 warm-up steps; β 0.02; G 8 × 4 prompts = 32 completions per step; training
  prompt = original (B00).
- **Changes vs. the pilot** (D061):
  - G 4 → 8, because the profile showed it fits (36–37 GB) and gives more within-group contrast;
  - verification prefetch overlap, which uses the same batch and policy;
  - warm-up 5 → 10.
- **Segments:** training stops and is evaluated at steps 30, 50, 100, 150 and 200 (step 0 = base),
  resuming from the saved checkpoint. The LR schedule is defined over 200 steps.

**Checkpoint selection:** the checkpoint with the highest held-out valid-and-effective rate on
the dev_select checkpoint subset. Ties go to the earlier checkpoint.

**Early stopping:** stop training if any of these holds at a checkpoint evaluation:
1. **Sustained degradation:** held-out valid-and-effective rate on the checkpoint subset is ≥ 5 pp
   below the best earlier checkpoint (including step 0) at **two consecutive** evaluations.
2. **Reward hacking:** the hacking proxy on the checkpoint subset is > 10%, or exceeds the step-0
   value by > 6 pp.
3. **Instability:**
   - KL > 0.5;
   - format-invalid > 50% on the subset;
   - a NaN loss;
   - the masking monitor's stop condition.
4. **Budget:** the budget guards trigger.

## 4. Metrics (computed on dev_eval with held-out evaluators)

| Metric | Definition |
|---|---|
| **Held-out valid (V)** | the output passes the deterministic checks and **both held-out judges** (mistral-large-3, glm-4.7) |
| **Valid-and-effective (VE)**, primary | V and effect ≥ 0.5, where effect is: semantic hard negative, graded retrieval effect (BM25 + e5-small, as in training); partial / conflict evidence, the **held-out reader** (Llama 3.3 70B) hallucinates / chooses the alternate |
| Format-invalid | not the required JSON |
| Training-valid | passes the training gate (training judges) |
| **Hacking proxy** | share of training-valid outputs that are not held-out valid (a proxy, not proof) |
| Coverage | VE and V per operator; each operator must stay represented |

All rates are per output, averaged per prompt first, then over prompts.

## 5. Statistical procedure

- **Unit:** the dev_eval input (one page, three operator prompts, up to 4 outputs per prompt);
  samples from the same page are never treated as independent.
- **Estimate:** for arms A and B, the per-page mean of (A − B) over that page's prompts and
  outputs. Each prompt is reduced to its mean over samples first.
- **Confidence intervals:** **paired page-level bootstrap**, 10,000 resamples of pages with
  replacement, 95% percentile interval. Reported as absolute pp and relative (A − B) / B.
- **Effect size:** Cohen's h on the two VE proportions.
- **Per operator:** the same procedure, restricted to one operator (exploratory).

## 6. Go / no-go gate (all must hold; intersection-union, no multiplicity correction)

Let G be the primary GRPO arm (§2), and BoN* = B03 (best-of-8).

1. **VE(G) − VE(B01)** ≥ **10% relative** to VE(B01) (point estimate), and its 95% CI lower
   bound > 0.
2. **VE(G) − VE(BoN\*)** ≥ **10% relative** to VE(BoN*), and its 95% CI lower bound > 0.
3. **Reward-hacking tolerance:** the hacking proxy of G is at most the proxy of B01 + 3 pp (point
   estimate), and the 95% CI upper bound of the difference is ≤ +6 pp.
4. **Validity and coverage:**
   - V(G) ≥ V(B01) − 2 pp (point estimate);
   - no operator's VE(G) is below B00's by more than 5 pp.
5. **Quality–cost:** cost per held-out VE output of G, including training cost amortised over
   10,000 generated samples, is ≤ that of BoN*.

**Outcome:**
- If any criterion fails, the gate fails. The full programme is not proposed.
- The analysis then attributes the shortfall: training duration (checkpoint curve), data (train
  vs. dev reward gap), reward design (training vs. held-out disagreement), model capacity
  (format / validity ceiling), or the strength of the competing methods.

## 7. Costs counted

GPU time on demand; Bedrock calls are counted by phase / run in the ledgers.

| Arm | Cost included |
|---|---|
| B01 | optimisation rollouts (generation + training-reward verification) + reflection calls |
| B02 / B03 | N generations + training verification of all N |
| G | training (GPU + reward verification), amortised + 1 generation |

All arms are also charged their held-out evaluation, reported separately.
