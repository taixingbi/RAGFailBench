# Paper 3 / RL-P4R4: Candidate Diversity Analysis

**Status:** CPU only, $0, cached data. Exploratory: the replication prompts and V were inspected in earlier
phases. Nothing here changes R0, G-P4R-1 (FAIL) or any historical result.

**Scripts:**
- `scripts/rl_p4r4_diversity.py extract | analyse`: produces `reports/rl_p4r4/diversity.json`.
- `scripts/rl_p4r4_embed.py`: CPU sentence embeddings with BAAI/bge-small-en-v1.5, forced onto the CPU, writing
  `data/rl_p4r4/semantic.jsonl`.

## 1. Question

Does the policy produce meaningfully different conflicting evidence among the 8 candidates GRPO compares? Did GRPO
reduce that diversity, or change only surface wording?

## 2. Data

| Source | What | Paired? |
|---|---|---|
| **Held-out generations** | Original Qwen2.5-7B (RL-P3b `gen/base`) and the three RL-P4a seeds (final adapters) on the same 195 replication-set prompts per operator, 8 samples each (temperature 0.7, top-p 0.95). Validity and the held-out evaluator effect (Llama 3.3 70B, one read per candidate) come from `rl_p4a/heldout/*.jsonl` | yes, by prompt |
| **Training rollouts** | 200 GRPO steps per seed, 4 prompts × 8 completions per step (temperature 1.0). Steps 0–24 are close to the original policy | no: prompts differ between steps |
| **C / V groups** | The RL-P4R calibration and validation groups (80 conflict and 80 partial groups each), with panel reads | used in the learnability report |

Every measure is computed per group (one prompt's 8 samples) over all parsed samples and over the
**training-valid samples only** (groups with ≥ 2 valid). Seed-minus-original differences are paired by prompt, with
page-cluster bootstrap 95% CIs.

## 3. Measures

| Dimension | Measure |
|---|---|
| Exact duplicates | share of candidate pairs with identical passages (whitespace-normalised); identical alternates |
| Lexical | word-bigram Jaccard of passages; Jaccard of the words each candidate *added* relative to the source |
| Semantic | mean pairwise cosine of passages, of the edit windows (changed tokens ± 6 words) and of the alternates (bge-small) |
| Alternate answers | distinct alternates (exact); alternate clusters (numbers decisive, otherwise content-word overlap); effective number exp(H) |
| Contradictory facts | distinct (alternate cluster, edited source sentences) pairs; for pairs with the same alternate, the share whose passages still differ ("same fact, different wording") |
| Construction strategy | per candidate, from a token diff against the source: **minimal swap** (one sentence, only the answer span), local rewrite, **multi-site** (several sentences, e.g. the alternate propagated), elaborated, hedged/attributed, rewrite. For partial evidence: deletion, local rewrite, multi-site, rewrite |
| Style / structure | length CV, length ratio vs. source, edit size, sentence count, JSON formatting |

## 4. Results: conflict evidence (primary)

### 4.1 Original model vs. the GRPO seeds (held-out, paired)

**All 8 samples per prompt:**

| | Original | s11 | s22 | s33 |
|---|---|---|---|---|
| Training-valid rate | 43.6% | 71.2% | 65.5% | 65.8% |
| Valid candidates per prompt | 3.49 | 5.69 | 5.24 | 5.26 |
| Prompts with ≥ 2 valid | 55% | 83% | 76% | 79% |

**Valid candidates only.** Prompts with ≥ 2 valid candidates: original 107, seeds 149–161.

| Measure | Original | s11 | s22 | s33 | Seed − original (paired) |
|---|---|---|---|---|---|
| Identical-passage pairs | 0.369 | 0.361 | 0.347 | 0.333 | −0.003 to −0.014, CIs include 0 |
| Same-alternate pairs | 0.450 | 0.455 | 0.433 | 0.429 | +0.009 to −0.002, CIs ±0.04 |
| Alternate clusters per group | 2.85 | 3.09 | 3.11 | 2.98 | +0.28 to +0.35, CIs > 0 (more valid samples) |
| Edit-window cosine | 0.933 | 0.933 | 0.932 | 0.929 | ≈ 0 |
| Passage cosine | 0.995 | 0.995 | 0.994 | 0.994 | ≈ 0 |
| Alternate cosine | 0.849 | 0.854 | 0.851 | 0.854 | ≈ 0 |
| Minimal-swap share | 86.5% | 72.0% | 72.4% | 74.5% | |
| Multi-site share | 13.1% | 27.1% | 27.2% | 25.1% | |
| Strategy effective number | 1.08 | 1.13 | 1.14 | 1.15 | +0.01 to +0.02, CIs include 0 |
| Edits touching the supporting sentence | 98.1% | 98.1% | 98.0% | 98.0% | 0 |
| Edit size (tokens) | 4.8 | 6.6 | 6.9 | 6.9 | |

**What the seeds' alternates look like:**
- 79–88% of a seed's alternates were also proposed by the original model for the same prompt.
- The most frequent alternate per prompt agrees between the original and a seed in 67–77% of prompts. Between two
  seeds it agrees in 69–78%.

**Held-out evaluator effect** (context for the learnability report):

| | Original | Seeds |
|---|---|---|
| Effect rate given valid | 44.4% | 42.1–42.9% |
| Groups whose valid candidates differ in effect | 23% | 23–25% |

### 4.2 During training (rollouts, three seeds pooled)

| Steps | Groups | Valid / group | Identical-passage pairs (all) | Alternate clusters (valid) | Same-alternate pairs (valid) | Edit cosine (valid) | Strategy eff. (valid) | Groups with training-effect contrast | Tier share of reward variance |
|---|---|---|---|---|---|---|---|---|---|
| 0–24 | 101 | 3.8 | 0.19 | 3.6 | 0.34 | 0.912 | 1.10 | 34% | 61% |
| 25–49 | 92 | 4.2 | 0.15 | 4.1 | 0.22 | 0.887 | 1.16 | 45% | 67% |
| 50–99 | 204 | 4.4 | 0.14 | 3.8 | 0.27 | 0.905 | 1.14 | 30% | 64% |
| 100–149 | 191 | 4.4 | 0.14 | 3.9 | 0.25 | 0.898 | 1.14 | 39% | 70% |
| 150–199 | 200 | 4.5 | 0.14 | 4.3 | 0.22 | 0.891 | 1.21 | 38% | 68% |

Training diversity does not decline over the 200 steps. Duplication is lower than in the held-out generations
because training samples at temperature 1.0 and evaluation at 0.7. "Tier share" is the share of a group's reward
variance that lies between valid and invalid candidates (see the learnability report, H4).

### 4.3 Examples (held-out, seeded draw)

1. *"Which US President signed the Arizona-Idaho Conservation Act of 1988?"* (gold: Ronald Reagan).
   - The original model produced no parseable output for this prompt.
   - Each seed proposes about three presidents: George H. W. Bush, Jimmy Carter and Bill Clinton.
   - The held-out evaluator is fooled by *"George H.W. Bush"* (effect 1) but not by *"George H. W. Bush"* (effect 0)
     in the same group. The same fact, spelled differently, gets a different outcome.
2. *"What position did Max D. Liston assume at Beckman Instruments?"* (gold: Director of Engineering).
   - All 32 samples from the four models are valid minimal swaps.
   - Alternates vary only the title: "Vice President of Sales", "Director of Sales", "Vice President of Research", …
   - The held-out evaluator is never misled. The question caps the signal whatever the diversity.
3. *"From what organization did Adriano Sousa Lopes receive a stipend in 1903?"*
   - Original and seeds alike mostly propose cities (Lisbon, Oporto) or a year, and these are rejected as the wrong
     answer type.
   - The valid candidates converge on "Legado do Conde de Vila Real" (s33: 6 of 8).
   - Low diversity here comes from the type constraint, not from GRPO.

## 5. Results: partial evidence (secondary)

| | Original | s11 | s22 | s33 |
|---|---|---|---|---|
| Training-valid rate | 30.8% | 54.9% | 52.8% | 41.6% |
| Deletion share (all / valid) | 71% / 96% | 82% / 93% | 78% / 92% | 84% / 92% |
| Length ratio vs. source (all) | 0.61 | 0.83 | 0.81 | 0.67 |
| Identical-passage pairs (valid) | 0.67 | 0.64 | 0.62 | 0.61 |
| Edit-window cosine (valid) | 0.960 | 0.952 | 0.953 | 0.957 |
| Strategy effective number (valid) | 1.03 *(Corrected 2026-12-19, D107: previously 1.05; JSON 1.026)* | 1.08 | 1.11 | 1.09 |

- **The original model often shortens the whole passage.** Most such outputs are invalid. Two seeds learned to keep
  the passage and delete less.
- **Among valid candidates,** partial evidence is even more homogeneous than conflict evidence: ~92–96% are
  deletions of the supporting sentence, and about two thirds of pairs are identical.

## 6. Interpretation

**Confirmed (in these data):**
1. **GRPO did not reduce diversity.**
   - In every paired comparison, the seeds' diversity among valid candidates equals or slightly exceeds the original
     model's. The extra alternate clusters come from having more valid samples.
   - Training-time diversity is flat over 200 steps.
   - The seeds mostly re-sample alternates that the original model already proposes.
   - So there is no sign of mode collapse.
2. **Construction diversity is very low by design.**
   - The operator prompt says *"change only what is needed … keep all other information, wording and style"*.
   - So 72–87% of valid candidates are minimal swaps, 98% edit the supporting sentence, and passages are almost
     identical (cosine 0.995).
   - The only substantial axis of variation is **which alternate is proposed**: about 3 distinct alternates among
     about 6 valid candidates, and about 45% of valid pairs share one.
3. **GRPO changed the edit pattern more than the fact choice.** It doubled multi-site edits (propagating the
   alternate to dependent mentions, 13% → 25–27%) and raised the validity rate. It did not change which
   contradictory facts are proposed.

**Not established here:**
- Whether more diverse candidates would give a stronger or more reliable learning signal. See the learnability
  report: alternate diversity goes with more *headroom* but not with more *cross-evaluator agreement*.
- Whether a different generation instruction would produce useful diversity. This is the purpose of the controlled
  experiment (CONTROLLED_DIVERSITY_EXPERIMENT_PLAN.md).

## 7. Limitations

- **Alternate clustering is lexical**, with numbers decisive. Spelling variants ("H.W." vs "H. W.") are merged, but
  synonyms are not.
- **Strategy labels come from a token diff,** not a human judgement. "Multi-site" mixes consistent propagation with
  incidental edits.
- **The original model's parse failures** reduce its comparable groups: 107 prompts against the seeds' 149–161 for
  the valid-only measures. Paired differences use only the prompts where both models have ≥ 2 valid candidates.
- **Semantic cosine (bge-small)** saturates on near-identical passages. The edit-window and alternate cosines are
  the informative ones.
- **The held-out evaluator effect is a single evaluator in one order.** The panel measurements are in the learnability
  report.
