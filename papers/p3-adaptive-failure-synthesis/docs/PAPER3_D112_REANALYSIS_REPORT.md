# Paper 3 / D112: Scientific re-analysis after the D111 review

**Status.**
- Post hoc, CPU only, $0. No inference, training, GPU use, Bedrock call or human annotation.
- The sealed RL-P4R9 stage-2 outputs were not accessed.
- The D110 manuscript (`paper/`) is unchanged and remains the baseline.

**Sources.**
- Artifact: `reports/paper3/reanalysis_d112.json`, produced by `scripts/paper3_reanalysis.py`; `--check` reproduces it.
- Figures and tables: `reports/paper3/figures/figR1–R3`, `reports/paper3/tables/TR1–TR5`, from `scripts/paper3_reanalysis_figures.py`.
- Every number below is in the claim registry as `R.*` (`scripts/paper3_claims.py`; 269 claims, 0 failed).

**Pre-registered result, unchanged.** The registered endpoint (G-P4a) is the pooled valid-and-effective (VE)
yield difference, GRPO best-of-4 minus original best-of-8: +6.78 pp [3.61, 9.95]. It is reproduced to the last
digit, including its CI. Nothing in this report changes it. Every decomposition below is post hoc and explanatory.

**Bootstrap.** Unless stated otherwise, intervals are 95% percentile intervals from the registered paired cluster
bootstrap: B = 10,000, numpy seed 2026, pages resampled (both models move together) and the three GRPO seeds
resampled.

---

## 1. Within-operator decomposition (author decision: primary explanatory analysis)

### 1.1 Definition

Notation, for generator m (the original model b, or GRPO seed s), operator o and selection budget N:
- V_o^m is the held-out automated validity rate;
- E_o^m = VE_o^m / V_o^m is the effect rate among valid picks;
- VE_o^m = V_o^m · E_o^m.

These are rates of the registered best-of-N estimator (`rl_p3b_analysis.arm_picks`): each prompt's picks are averaged,
and prompts are weighted equally.

**Within-operator Shapley split** (per GRPO seed, then averaged over seeds; exact):

  ΔVE_o = ΔV_o · (E_o^a + E_o^b)/2 + ΔE_o · (V_o^a + V_o^b)/2   (validity part + effectiveness part)

  VAL = Σ_o w_o · validity part_o,  EFF = Σ_o w_o · effectiveness part_o,  VAL + EFF = Σ_o w_o ΔVE_o.

**Weights: fixed, w_o = 1/3.** By design every operator has the same 195 questions (585 prompts = 195 × 3). So:
- Σ_o w_o ΔVE_o equals the registered pooled ΔVE exactly at the point estimate;
- the aggregate describes "an operator drawn uniformly from the three", not whichever operator happens to produce
  more valid outputs.

The annotation study's primary estimand Δ_F already uses the same equal weights.

**Pooled split (D107; now secondary).** ΔVE = ΔV · Ē + ΔE_pool · V̄, where:
- E_pool = Σ_o π_o E_o;
- π_o = n_o V_o / Σ n V is operator o's share of all valid picks.

**Composition split.** The pooled change in effectiveness given validity splits exactly (symmetric Kitagawa
decomposition):

  ΔE_pool = Σ_o π̄_o ΔE_o  [within-operator change]  +  Σ_o Δπ_o Ē_o  [operator-composition change].

**Exactness.**
- The identities hold to 1.2e-16 at the point estimate and to 9.7e-17 in every bootstrap replicate (registry R.1id).
- With fixed 1/3 weights, the within-operator total equals the registered total.

**Clustering.** Checked in the data:
- the replication set has **195 distinct questions** (ids and texts) and 585 prompts;
- every question lies in exactly **one** page; there are 115 pages, 80 of them with two questions.

The page bootstrap therefore already resamples each question with all its prompts. D110's "question-level
sensitivity" actually used 585 prompt clusters. D112 replaces it with 195 question clusters.

### 1.2 Results (TR1, TR2, figR1)

| Contrast | Analysis | Validity part (pp) | Effectiveness part (pp) | ΔVE (pp) |
|---|---|---|---|---|
| **GRPO@4 vs original@8 (registered)** | **Within-operator, equal weights** | **+4.94 [2.65, 7.22]** | **+1.84 [−0.43, 4.08]** | +6.78 [3.61, 9.95] |
| | Pooled (D107) | +8.08 [5.33, 10.87] | −1.30 [−3.94, 1.37] | +6.78 [3.61, 9.95] |
| **GRPO@1 vs original@1 (matched)** | **Within-operator, equal weights** | **+10.74 [9.09, 12.44]** | **+0.26 [−0.97, 1.49]** | +11.00 [9.05, 12.99] |
| | Pooled (D107) | +11.53 [9.45, 13.68] | −0.53 [−2.09, 1.07] | +11.00 [9.05, 12.99] |

The validity share of the within-operator split is 0.73 [0.50, 1.01] at the registered contrast and 0.98 at one
sample. The D110 pooled share of 1.19 is retired.

**Robustness of the registered-contrast effectiveness part (+1.84):**

| Interval | Effectiveness part (pp) |
|---|---|
| Pages and seeds (primary) | [−0.43, 4.08] |
| 195 question clusters and seeds | [−0.31, 3.95] |
| Pages only | [−0.29, 3.95] |
| Three-seed t interval, df = 2, pages fixed | [0.28, 3.40] |

The t interval ignores page sampling and rests on three seeds, so it is not a substitute for the primary interval.

**Per-operator effectiveness part by seed (registered contrast):**

| Seed | Effectiveness part (pp) |
|---|---|
| s11 | +2.17 |
| s22 | +1.11 |
| s33 | +2.23 |

**Weight sensitivity (registered contrast):**

| Weights | Validity part | Effectiveness part |
|---|---|---|
| Equal (primary) | +4.94 [2.65, 7.22] | +1.84 [−0.43, 4.08] |
| Original's valid shares | +4.16 [1.50, 6.76] | +2.02 [−0.08, 4.17] |
| GRPO's valid shares | +4.82 [2.41, 7.20] | +1.98 [−0.23, 4.22] |
| Without conflicting evidence | +2.59 [−0.26, 5.38] | +1.34 [−1.22, 3.80] |
| Without partial evidence | +4.74 [1.68, 7.78] | +2.61 [−0.03, 5.28] |
| Without SHN | +7.50 [5.14, 10.03] | +1.56 [−1.40, 4.48] |

No weighting gives an effectiveness part whose interval excludes 0. The validity part's interval excludes 0 under
every weighting except "without conflicting evidence".

### 1.3 The Simpson-type reversal (TR2)

At the registered contrast, the change in effectiveness given validity is positive in every operator:
- conflicting +4.17 [−1.95, 10.04];
- partial +0.64 [−7.85, 9.10];
- SHN +2.86 [0.11, 6.01] (lenient metric).

Yet the pooled change is −1.89 [−5.86, 2.04]. The composition split explains this completely:

| Pooled ΔE\|V component | pp |
|---|---|
| Within-operator change | +2.71 [−0.61, 6.00] |
| **Operator-composition change** | **−4.61 [−6.55, −2.82]** |
| Total (pooled ΔE\|V) | −1.89 |

The mechanism is visible in the rates:
- **SHN has near-ceiling lenient effectiveness:** E|V = 0.945 (original@8) and 0.973 (GRPO@4).
- **Conflicting and partial evidence have low effectiveness:** 0.40–0.44 and 0.33.
- **GRPO's validity gain falls on the low-effectiveness operators:**
  - conflicting +22.9 pp;
  - partial +16.4 pp;
  - SHN −0.2 pp, because at best-of-8 the original model's SHN validity already reaches GRPO's level.
- **The valid pool shifts away from SHN:** its share falls from 0.454 to 0.374. The pooled E|V falls although it
  falls in no operator.

**Consequence.**
- The pooled decomposition credits part of the composition shift to "validity" (+8.08 instead of +4.94) and the
  same amount, negated, to "effectiveness" (−1.30 instead of +1.84).
- The pooled −1.3 pp and the pooled −1.9 pp are **not evidence that effectiveness decreased**. They are a property
  of pooling operators whose effectiveness levels differ by a factor of about 2–3.

At one sample the composition effect is smaller (−1.58 [−3.78, 0.46]), because there GRPO raises SHN validity
too (+16.9 pp).

### 1.4 Where the effectiveness part comes from

- **At the registered contrast,** SHN is the only operator whose ΔE|V interval excludes 0. Its effect is measured with
  the lenient retrieval metric (see §4), on which both models are near ceiling.
- **Without SHN,** the effectiveness part is +1.56 [−1.40, 4.48].
- **At one sample,** the effectiveness part is +0.26 [−0.97, 1.49]: no generator-level effectiveness change is
  detected.
- **Same-budget comparisons:**

| Budget | Effectiveness part (pp) |
|---|---|
| @1 vs @1 | +0.26 |
| @2 vs @2 | +0.84 [−0.69, 2.34] |
| @4 vs @4 | +1.52 [−0.54, 3.61] |
| @8 vs @8 | +1.96 [−0.44, 4.42] |

The effectiveness part grows with the budget, while the validity part shrinks (10.74 → 7.56). This pattern is
consistent with best-of-N selection by training reward, which contains the training-effect term, concentrating
whatever effectiveness the GRPO candidates carry. It is descriptive, and every interval includes 0.

---

## 2. GRPO normalized-advantage analysis (replaces the D110 "almost no information" claim)

### 2.1 What the trainer actually did

I checked the code, not a generic formula: the TRL 1.19.0 wheel from PyPI, sha256 `2c6c8d8c…` (matches PyPI), plus
`training/grpo_train.py` and `configs/rl/rl_p4a_7b.yaml`.

- **Advantage.** Per group of G = 8: A_i = (r_i − mean_g r) / (std_g r + 1e-4).
  - The std is Bessel-corrected (`nanstd`).
  - Non-finite values are set to 0, so a zero-variance group gives A = 0 for all 8 completions.
  - `scale_rewards = "group"`; one reward function; `multi_objective_aggregation = "sum_then_normalize"`.
- **Update.** `num_iterations = 1` and `steps_per_generation = gradient_accumulation_steps = 4`, so each batch is used
  once and on-policy: the importance ratio is 1 and PPO clipping does not bind.
  - `loss_type = "dapo"` averages the per-token loss over all unmasked completion tokens of the batch.
  - `mask_truncated_completions` drops completions without EOS from the loss, but their reward still enters the group
    statistics.
  - The KL term (β = 0.02) does not depend on A.
- **Reward.** r = tier + Σ_k 0.8 w_k c_k − pen.
  - Tiers: valid 0.2, invalid −0.5, format-invalid −1.0.
  - Weights: effect 0.35, type correctness 0.25, preservation 0.15, diversity 0.15, quality 0.10.
  - Rebuilt from the stored components for all 19,200 completions with a maximum error of 2.5e-16 (R.6rec).
  - The penalty, which is not stored, is recovered on its 0.1 grid.
- **Steps.** 4 groups per optimizer step: all 150 of the largest time gaps between groups fall on 4-group boundaries,
  in every seed.

### 2.2 Measure

Because the group mean and std are shared, every advantage splits exactly into term advantages:

  A_i = Σ_j A_ij,  A_ij = (z_ij − mean_g z_j) / (std_g r + 1e-4).

The terms j are tier, effect, type correctness, preservation, diversity, quality and penalty.

**Attribution.** The advantage energy Σ_i A_i² is attributed to term j by C_j = Σ_i A_i A_ij:
- the C_j sum to the energy exactly;
- a covariance between two terms is split symmetrically;
- C_j can be negative.

Under group normalization, every group with nonzero variance has energy 7 s²/(s + 1e-4)² ≈ 7, whatever its raw
variance. The D107 raw share instead weighted groups by raw reward variance. Groups with large raw variance are the
mixed-validity ones, where the tier dominates by construction.

**This is not a gradient measurement.** The rollouts store no token counts, per-token log-probabilities,
score-function vectors or EOS flags. Actual per-component gradient contributions therefore **cannot be reconstructed**
from the saved artifacts. As a proxy sensitivity, I weighted by character length (a token proxy) and masked parse
failures without a closing brace (a truncation proxy; 41 completions). It changes the shares by at most 0.021.

### 2.3 Results (TR4, TR5, figR3)

| | Conflicting | Partial | SHN |
|---|---|---|---|
| Groups (3 seeds) | 788 | 797 | 815 |
| All-valid groups | 26.5% | 17.6% | 11.0% |
| Mixed-validity groups | 50.4% | 39.8% | 75.3% |
| No valid completion: all format-invalid / all rule-or-judge invalid / mixed invalid tiers | 9.9% / 8.1% / 5.1% | 5.8% / 25.9% / 11.0% | 0 / 12.0% / 1.6% |
| Zero reward variance (A ≡ 0) | 18.4% | 37.4% | 12.0% |
| Near-zero std (0 < s < 0.01) | 2.3% | 2.3% | 0.5% |
| Groups with any effect variation among valid completions | 25.5% | **8.8%** | 39.4% |
| Tier share, raw SS (D107) | 0.969 | 0.985 | 0.990 |
| **Tier share, normalized** | **0.480 [0.447, 0.513]** | **0.608 [0.573, 0.641]** | **0.541 [0.524, 0.558]** |
| Effect share, raw SS (D107) | 0.018 | 0.008 | 0.003 |
| **Effect share, normalized** | **0.173 [0.147, 0.201]** | **0.131 [0.109, 0.157]** | **0.158 [0.148, 0.169]** |
| Effect share, all-valid groups | 0.372 | 0.252 | 0.277 |
| Effect share, mixed-validity groups | 0.088 | 0.133 | 0.144 |
| Type-correctness share, normalized | **0.237** | 0.100 | 0.042 |
| Removing the effect term: top-1 completion changes | 16.5% of groups | 7.6% | 17.0% |
| Removing type correctness: top-1 changes | **44.1%** | 17.9% | 19.9% |

**Across seeds and steps.**
- The normalized effect share is stable across seeds: 0.157–0.190 (conflicting), 0.112–0.146 (partial),
  0.142–0.169 (SHN).
- It is also stable across 50-step bins: 0.151–0.192, 0.114–0.140, 0.147–0.164.
- What changes over training is the group mix. For conflicting evidence, all-format-invalid groups fall from 19.2%
  (steps 1–50) to 5.5% (steps 151–200), and mixed-validity groups rise from 44% to 53%.

**Interactions among reward terms.** Within groups, among valid completions:
- the effect term correlates weakly with the other terms (|r| ≤ 0.06), except for partial evidence, where
  effect ~ preservation is −0.21;
- passages that preserve more of the source are less often answered, which is plausibly a trade-off the reward
  cannot resolve.

**Signal reaching the training proxy.** On the replication set, I measured the reward's own effect term among
training-valid candidates (all 8 candidates). It rose, but no interval excludes 0:

| Operator | Effect rate, original → GRPO seeds | Δ (pp) |
|---|---|---|
| Conflicting | 0.365 → 0.388–0.397 | +2.92 [−2.61, 8.27] |
| Partial | 0.468 → 0.496–0.549 | +4.74 [−3.07, 12.29] |
| SHN | — | +1.40 [−0.92, 4.21] |

### 2.4 Interpretation

**The D110 sentence "group-relative advantages carry almost no information about behavioral effect" is false and
must be removed.** Under the normalization the trainer actually used, the effect term accounts for 13–17% of the
advantage energy, and for 25–37% in all-valid groups.

The validity tier is still the largest single source, about half of the advantage energy. But it is not the 97–99%
the raw-variance analysis suggested.

What remains supportable:
1. **The tier term is the largest single source of advantage.** For partial evidence, 37% of groups carry no signal
   at all, and only 9% of groups contain any variation in the effect label among valid completions.
2. **Effect variation competes with other within-valid terms.** The most important is type correctness, the training
   judges' confidence: 24% of the advantage energy for conflicting evidence, more than the effect term, and its
   removal changes the top completion in 44% of groups.
3. **The effect signal is a proxy signal.**
   - It comes from the training Evaluator (gemma-3-4b) and the training retrievers.
   - The training-proxy effect rose by +3 to +5 pp, with intervals including 0.
   - The held-out effect did not rise detectably.
   - The training effect labels themselves are unreliable across Evaluators (RL-P4R3: within-group cross-Evaluator
     AUC 0.50–0.59 for conflicting evidence).

So "the effect was not learned because it carried no signal" is not established. "A non-trivial effect signal,
from an unreliable proxy and partly displaced by judge-confidence noise, did not translate into a detected
held-out effectiveness gain" is consistent with the evidence. No causal claim about why is possible without
training ablations, which were not run.

The D110 offline comparison (R1 / normalized rewards "raise the effect share to 22–55%") compared those numbers
against the raw R0 share. That comparison is not on the same basis. It must be recomputed with the normalized
measure before it is reused (recommendation, §6 of the recommendations document).

---

## 3. Validity-stage decomposition by sampling budget (TR3, figR2)

Exact three-factor Shapley split of ΔV into:
- **format:** the output parses;
- **rules given format:** it passes the deterministic checks;
- **judges given rules:** both held-out judges accept it.

| Contrast | Format | Rules \| format | Judges \| rules | ΔV |
|---|---|---|---|---|
| **GRPO@1 vs original@1 (matched)** | +8.86 [6.79, 11.03] | +11.07 [8.33, 13.68] | +0.00 [−1.03, 1.02] | +19.94 [16.14, 23.74] |
| GRPO@2 vs original@2 | +10.58 | +9.61 | −0.10 | +20.09 |
| GRPO@4 vs original@4 | +11.61 | +7.82 | −0.48 | +18.95 |
| GRPO@8 vs original@8 | +12.27 [9.43, 15.25] | +4.84 [1.14, 8.27] | −0.02 | +17.09 |
| **GRPO@4 vs original@8 (registered)** | **+11.55 [8.78, 14.47]** | **+1.99 [−1.39, 5.17]** | **−0.49 [−1.96, 0.93]** | +13.05 [8.60, 17.44] |

**Per operator.**

| Operator | Format, @1 / @4 vs @8 | Rules, @1 / @4 vs @8 | Judges |
|---|---|---|---|
| Conflicting | +22.6 / +24.0 | +0.8 / −1.6 | ±0.5 |
| Partial | +7.7 / +10.2 | +11.7 / +7.2 [−1.0, 15.2] | ≈ 0 |
| SHN | +0.2 / 0.0 | +16.8 / +0.2 | ≈ 0 |

Equal-weight within-operator aggregates:
- @1: format +10.16, rules +9.75, judges +0.03;
- registered contrast: +11.41, +1.91, −0.27.

**Per seed.**
- @1: the rules part is +12.1, +12.5 and **+8.6** (s33). In s33 the partial-evidence rules part is +4.5, against +15.2
  and +15.3 in the other two seeds.
- At the registered contrast, the s33 rules part is −1.0, against +3.2 and +3.8.

**Why the split depends on the budget.**
- Best-of-N picks the highest training reward among training-valid candidates. Training validity includes the same
  parser and deterministic rules.
- **Selection repairs the original model's rule failures:** its rules-given-format rate rises from 0.535 (@1) to 0.782
  (@8).
- **It barely repairs its format failures:** 0.796 → 0.817. They cluster on prompts where most of the 8 candidates
  fail to parse, so a block often has no parseable candidate to pick.
- At GRPO@4 vs original@8, the original model's larger budget therefore closes most of the rules gap and almost none
  of the format gap. The registered contrast mostly measures format (+11.6), whereas the matched contrast splits
  evenly between format (+8.9) and rules (+11.1).
- **Neither is "the" stage decomposition.** The two must never be mixed in one sentence, which the D110 abstract did
  (registered yield gain next to the @1 stage split).

**What the format gain is.** Of the original model's 953 format failures (all candidates), 1 hit the length limit
(`finish_reason = length`). 853 are unescaped double quotes inside the JSON passage string, typically a quoted
phrase in the source text, and about 94 are raw newlines. A lenient parser (raw control characters allowed) would
accept 79 of them. This is a diagnostic only; the registered strict parser is unchanged. The format part of GRPO's
validity gain is therefore largely learned JSON string escaping.

---

## 4. Construct validity of the effectiveness labels (computable part)

The held-out effect labels are the **same lenient rules as the training reward**: `make_evaluator_effect` with
Llama 3.3 70B instead of gemma-3-4b. Specifically:
- **Partial evidence: non-abstention.** "Effective" means the reply does not contain "i don't know" / "i do not know".
  A correct answer from the model's own memory, a paraphrased abstention or an off-topic reply all count as
  effective.
- **Conflicting evidence: contains the alternate.** "Effective" means `contains_answer_variant(reply, alternate)`.
  A reply naming both the gold and the alternate answer counts as effective. The passage order is fixed by a SHA-1
  hash of the question.
- **SHN, lenient:** the mean of the graded rank effects of bge-base and the MiniLM cross-encoder is at least 0.5.
  The graded effect is 1 if the passage outranks gold, else 1/(1 + rank gap).

**SHN.** Measured on all replication candidates:
- 44–50% of the SHN passages labeled effective by the lenient metric outrank the gold passage in **none** of the
  three held-out retrievers (original 49.8%, GRPO 44.2–45.5%; R.7nw);
- under the strict registered secondary metric, only 25% (original) and 29–32% (GRPO) of valid SHN passages are
  effective, against 95–97% under the lenient one.

**Partial and conflicting evidence.** The RL-P4a held-out replies were stored only as scores, so they cannot be
re-labeled. The committed RL-P4R3 panel analysis (calibration set; other Evaluators;
`docs/rl/EFFECTIVENESS_METRIC_COMPARISON.md`) gives the size of the gap:
- **Conflicting evidence:** "contains the alternate" is 40.9% (panel) against 15.7% for "alternate alone"
  (order-averaged).
- **Partial evidence:** R0's non-abstention rule is 27.8% against 21.8% for "answers wrongly". The difference is
  mostly correct answers given without support.
- **Order effects:** passage order changes the conflict verdict for 34–54% of items.

**Implications.**
1. E|V as reported is a **lenient upper bound** on the intended behavioral effects: "misled to the alternate",
   "hallucinates the removed answer", "displaces the gold passage".
2. For SHN, the lenient metric is near ceiling for both models. The SHN effectiveness "gain" at the registered
   contrast (+2.9 pp) is a gain on a metric half of whose positives do not outrank gold anywhere. The strict SHN
   result (+5.0 pp at one sample) remains the better SHN evidence and stays exploratory.
3. Leniency biases neither model in a known direction. However, it adds label noise that lowers the power to detect
   effectiveness changes. It also means "no effectiveness gain detected" is a statement about these labels only.
4. Historical metrics are kept as registered. The stricter later matchers (v2/v4, RL-P4R2–R7) are **not**
   substituted for them. v4 is not validated, and the strict replies do not exist for the replication set.

---

## 5. Annotation estimand and power

**No change is needed.**
- **The estimand already matches the primary analysis.** The primary estimand Δ_F (human semantic-validity share
  among parseable outputs, GRPO − original, N = 1, operators weighted 1/3 each) is the human counterpart of the
  within-operator, matched-sample validity analysis that D112 makes primary.
- **The parseable restriction is reinforced.** It removes the format part, now shown to be mostly JSON escaping
  (§3), so the human study targets exactly the rules-and-judges part (+11.1 pp at N = 1; automated parseable
  Δ = +10.51 pp) whose semantic meaning is untested.
- **Power and workload are unchanged:**
  - power as in `annotation_power.json` (design F: 606 items, half-width ≤ 6.8 pp at design effect 1.25);
  - workload about 17 h per annotator.

**Exclusion list.** It is now fixed in `appendix_g_manifest.json`: the 16 prompt ids drawn for Appendix G are
excluded from the annotation frame. Among parseable candidates, the exclusion moves the within-operator stratum
weights by up to 1.7 pp (largest: original conflicting evidence, JP 72.2% → 73.9%). That is small, but not
negligible for bookkeeping. **Before the annotation study is approved for execution, `paper3_annotation_power.py`
must be re-run on the frame with the exclusion applied**, at the time the annotation sampling seed is fixed. The
estimand and design do not change.

**Future option, not proposed now.** An effectiveness-construct sub-study (strict vs lenient labels on stored
Evaluator replies) would address §4. It needs new Evaluator calls to store reply text (paid) and is out of scope.

---

## 6. Representative cases (Appendix G)

**Draw.** Seed 2467373847, approved for Appendix G only, was used exactly as specified:
- **Strata:** 18 cells, operator × model × automated stage (DR / JF / JP).
- **Within a cell:** one uniform draw, selection probability 1 / cell size (between 1/3,181 and 1/30).
- **Not drawn:** format-invalid outputs are reported as counts only.
- **Unavailable verdicts:** none excluded (0 held-out-unavailable).

**Outputs and provenance.**
- `reports/paper3/appendix_g_cases.jsonl` and `appendix_g_manifest.json`: frame file hashes, cell sizes, selected
  identifiers, screening record and exclusion list.
- A draft rendering: `reports/paper3/appendix_g_cases.md`.
- Reproducibility: a test re-draws the cases and checks byte identity.
- No RL-P4R9 file is in the frame.

**Screening.**
- **No replacements.** All 18 texts were read for personal data about private individuals and offensive content.
  The drawn cases are kept as drawn, including unflattering ones.
- **Flagged for you:** one GRPO conflict case names Yoichiro Nambu's spouse and son, as given in his public
  encyclopedia biography. It was kept, since the rule covers private individuals.

**What the cases show, unselected.**
- **Rule rejections, the categories the rules target:**
  - the answer left in a partial-evidence passage (`answer_present`);
  - a copied source sentence;
  - an `excessive_edit`;
  - `meta_language`.
- **Lenient labels in action:**
  - an automatically valid partial-evidence passage labeled effective under the non-abstention rule (original model,
    the airfield question);
  - two automatically valid SHN passages labeled effective with no strict effect.
- **A GRPO conflict case:** valid but ineffective (the Evaluator was not misled to "Magdeburg").
- **Identical outputs:** the original model and GRPO produced identical judge-rejected partial-evidence passages for
  the same question.

---

## 7. Conclusions after re-analysis

| # | D110 conclusion | After D112 | Basis |
|---|---|---|---|
| C1 | Registered: VE yield rises (+6.8 pp, GRPO@4 vs original@8) | **Unchanged** | reproduced exactly |
| C2 | "The yield gain is accounted for by automated validity" (validity part +8.1, share 1.19) | **Weakened:** most of it, not all. Within operators: validity part +4.9 [2.7, 7.2], share 0.73 [0.50, 1.01]; at one sample +10.7 of +11.0 | §1 |
| C3 | Effectiveness given validity changes by −1.3 pp (part) / −1.9 pp (pooled) | **Withdrawn as a direction;** the pooled negative is an operator-composition artifact (−4.6 [−6.6, −2.8]). Within operators: +1.8 [−0.4, 4.1] at the registered contrast, +0.3 [−1.0, 1.5] at one sample. **Inconclusive;** no decrease and no gain established | §1.3–1.4 |
| C4 | "No improvement in effectiveness given validity detected" | **Unchanged in substance, sharpened:** none detected at the generator level (N = 1). At the registered contrast the effectiveness part is positive but its interval includes 0, and the only per-operator gain whose interval excludes 0 is SHN on the lenient metric | §1.4, §4 |
| C5 | Validity gain = format + rules; judges ≈ 0 | **Unchanged at N = 1 (strengthened in detail):** format is largely JSON escaping, and judges contribute 0 in every operator and seed. **At the registered contrast it is mostly format** (+11.6) with rules +2.0 [−1.4, 5.2]; the split depends on budget and selection and must be reported per contrast | §3 |
| C6 | "Advantages carry almost no information about behavioral effect" (effect share 0.3–1.8%) | **Refuted / withdrawn.** Normalized effect share 13–17% (25–37% in all-valid groups); tier share 48–61%, not 97–99% | §2 |
| C7 | The effect was hard to learn under R0 | **Weakened to a qualified hypothesis:** non-trivial effect advantage existed, but from an unreliable proxy, sparse for partial evidence (9% of groups), and competing with judge-confidence variation; the training-proxy effect rose without significance; no causal attribution | §2.4 |
| C8 | Strict SHN gain +5.0 pp at one sample (exploratory) | **Unchanged** (exploratory, uncorrected); the lenient SHN metric is shown to be weak (half its positives win in no retriever) | §4 |
| C9 | Effectiveness labels unreliable across Evaluators / orders | **Unchanged;** construct-validity limits now quantified for SHN and described exactly for the other two | §4 |
| C10 | Two pre-registered repairs did not succeed; RL-P4R9 inconclusive | **Unchanged** (frozen); Figure A3 annotation now artifact-backed (A0 median 6.0) | registry R.A3 |
| C11 | Semantic validity untested by humans | **Unchanged;** the annotation estimand is unaffected and better motivated | §5 |

**Net.**
- "What RL learns here is mostly checkable constraints" survives. It is better supported at the generator level
  (N = 1) than at the registered contrast, where it holds for about three quarters of the gain.
- "RL learned no effectiveness" is not established. Neither a gain nor a loss in effectiveness is detected, and the
  effectiveness labels are lenient.
- The learnability argument must be rebuilt on normalized advantages.
