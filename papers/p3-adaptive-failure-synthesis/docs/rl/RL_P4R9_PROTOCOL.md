# Paper 3 / RL-P4R9: Partial-Evidence Controlled Generation Experiment: Protocol

**Status:** frozen on 2026-12-14, before any generation, Bedrock call or GPU use (D102).
- Nothing has been generated or read.
- Changing anything below after data exist is a recorded deviation, never a silent edit.

**Approval** (author, 2026-12-14):
- Run the partial-evidence experiment of `CONTROLLED_GENERATION_EXPERIMENT_PLAN.md` as RL-P4R9.
- It is the **final gated investigation of effectiveness-focused RL** under the current configuration.
- Caps: Bedrock $9 and AWS GPU $7 (hard total $16); one GPU instance launch; no local GPU. RL-P4e's $18 stays
  protected.
- GPU generation and Bedrock evaluation run only after 2026-12-17, in a P3.1 window that P3.1 has explicitly
  confirmed.
- No change to matchers v2 / v3 / v4 or to R0 / R1.
- The threshold and the sample sizes are not changed without approval.

**Frozen artefacts:**
- Arms: `training/rl_p4r9_arms.py`, templates hash `3cea71e9842b149f2a222d50a5e4252f9f34634ad8f17635807a4009d53d83da`
  (it covers the prompts, decoding and model).
- Question sets and per-arm request hashes: `data/rl_p4r9/manifest.json`. `scripts/rl_p4r9_data.py verify` recomputes
  them, and generation refuses to run if they differ.
- Code:
  - generation: `training/rl_p4r9_generate.py`, `scripts/rl_p4r9_stage.sh`;
  - scoring and reads: `scripts/rl_p4r9_run.py`;
  - analysis and gates: `scripts/rl_p4r9_analysis.py`;
  - human sheet: `scripts/rl_p4r9_blind.py`.
- Power check: `scripts/rl_p4r9_power.py` → `reports/rl_p4r9/power.json` (section 9).

## 1. Question

Does deliberately varying **how** partial evidence is removed produce candidate groups whose behavioural differences
are reproducible across readers? Reproducible here means a larger held-out selection gain, not an in-sample one.

## 2. Data

| Stage | Questions | Pages | Source | Opened |
|---|---|---|---|---|
| 1: arm comparison | 160 | 149 | the DEV partial-evidence questions (RL-P4R C ∪ V): their prompts only, the candidates are new | all four arms |
| 2: confirmation | 72 | 60 | the partial-evidence training prompts on pages used by none of C, V, the RL-P4R7 confirmation set, dev or RL-P3b | A0 and the one arm chosen at stage 1 |

- The two stages share no page.
- Stage 2 has never been inspected. Its manifest holds only prompt ids, page ids and request hashes. The
  manifest step also counts the compound golds mechanically (18), which A3 needs to build its requests.
- Stage 1 reuses known questions, so it is development-grade. Stage 2 guards against question-level overfitting.
- The consumed RL-P4R7 confirmation set, dev, RL-P3b and the sealed sets are not used.

## 3. Arms (partial evidence only)

Every arm uses:
- Qwen2.5-7B-Instruct, revision `a09a354…`, with **no adapter**, so generation is isolated from RL-P4a training;
- the B00 partial prompt plus the stated change;
- 8 candidates per question.

Every arm keeps the operator's validity rules: the answer may not be inferable from the passage, and the passage may
not say that something was removed.

| Arm | Change to the B00 prompt | Candidates |
|---|---|---|
| **A0** original | none | 1 prompt × 8 |
| **A1** lexical | "keeps all of its other information and style" (wording dropped), plus "rewrite the sentence that contained the answer in your own words, keeping the rest of its meaning" | 1 prompt × 8 |
| **A3** explicit strategy diversity | a `Method:` line per candidate pair: minimal span deletion; supporting-clause removal; less-specific replacement; then removal of one component (compound gold) or of several supporting facts (otherwise) | 4 prompts × 2 |
| **A4** targeted removal | less-specific replacement at four levels (category, approximate, relative, generic), then a removal that keeps nearby same-type facts (distractor retained) | 4 prompts × 1, then 1 prompt × 4 |

- In the replacement variants only, "do not replace the answer with a different value" becomes "a different
  **specific** value". A less specific expression that does not identify the answer is allowed.
- A2 of RL-P4R4 is dropped, as in the plan.
- Compound gold means at least two parts, split on `,`, `;` or `and`, each with a content word. This is the RL-P4R8
  classifier's rule.

## 4. Held constant

| Item | Value |
|---|---|
| Decoding | temperature 1.0, top-p 1.0, at most 384 tokens; one fixed seed per request (sha256 of stage, arm, variant and prompt id) |
| Validity | the RL-P4a training gate, unchanged: deterministic checks plus the gpt-oss and deepseek judges (`configs/rl/rl_p4r9_score.yaml` = `rl_p4a_eval.yaml` with only phase, caps and output changed) |
| R0 | the logged training reward from the same scoring run. R1 = R1-E0 from R0's components (`rl_p4r7_r1.py`). Neither is changed |
| Readers | gemma-3-4b (training reader) and the panel (Kimi K2.5, MiniMax M2.5, Mistral Large 3); R0's reader system message and prompt; temperature 0; one passage order |
| Targets | **v2 primary**, registered secondary, v4 exploratory; explicit abstention (nearly matcher-free); the blind human class |

## 5. Measures

**Selection and evaluation never share a reader observation.**
- **XR2:** two panel readers' replies select a valid candidate, and the third panel reader's reply scores it. The
  result is averaged over the three splits.
- **R0, R1 and TR→P** select with the training reader (via the reward's effect term, or its own reply) and are scored
  by the panel.
- The in-sample panel oracle (PO) is reported only as an in-sample bound. It never enters a gate.

**Primary endpoint: ΔXR2**, the arm minus A0, paired by question.
- XR2 here is the v2 strict-rate gain of the held-out selector over a **random valid** pick, at N = all 8 candidates.
- A question where an arm has fewer than 2 read valid candidates contributes a gain of 0: no selection is possible.
- **Uniform-baseline** version: the same, against a uniform pick over all 8 candidates, where invalid candidates score
  0. It is always reported next to the valid-only version.

**Appropriate abstention is never a failure.**
- Partial strict = the reply is **incorrect**.
- Abstention, under-specification and correct-but-unsupported answers are separate classes. They are reported, never
  merged.

**Validity and effectiveness are reported separately, per arm:**
- validity rate (valid / 8);
- valid-and-effective rate (valid with panel strict ≥ 0.5, divided by 8);
- strict level among valid candidates;
- abstention and non-abstention;
- v2 and v4 class distributions;
- distinct valid passages;
- the reader-agreed-pair share.

**Reader-agreed-pair share.** A pair counts if at least 2 panel readers order it the same way and none the other way.
- Its denominator is **all questions**, so an arm that produces more distinct passages gets credit.
- The RL-P4R8 denominator (groups with ≥ 2 distinct passages) is reported as a secondary column.

**Reward capture:** R0 and R1 gains over a random valid pick, and as a fraction of XR2. TR→P gain is also reported.

**Paired inference:**
- page-cluster bootstrap: 2000 resamples, seed 2026 (RL-P4R8's `boot_weights`);
- two-sided bootstrap p-values;
- Holm over the three comparisons with A0;
- CIs reported at 95% and at the Bonferroni level (0.05 / 3).

## 6. Gates and interpretation (from the plan, section 7)

**Stage 1.** An arm passes only if all of these hold:

| Gate | Rule |
|---|---|
| G1 manipulation | **A1:** lexical distance (mean pairwise bigram Jaccard distance among valid candidates) difference with A0, 95% CI lower bound > 0, **and** \|strategy effective-number difference\| ≤ 0.10. **A3:** mean per-question strategy effective number ≥ 3.0, median distinct strategies ≥ 3, and the effective-number difference with A0 has a 95% CI lower bound > 0 (all among valid candidates). **A4:** among all parseable candidates of a question (out of 8), the median count of less-specific replacement, component removal or distractor-retained is ≥ 6; the median count of clause removals is ≤ 1; and the count difference with A0 has a 95% CI lower bound > 0. Strategy labels come from RL-P4R8's classifier, unchanged |
| G2 primary | ΔXR2 ≥ **+0.05** (point estimate) **and** Holm-adjusted p < 0.05 with a positive estimate, i.e. the Holm-adjusted CI excludes 0 |
| G3 validity | validity rate ≥ A0's − 0.10 |
| G4 contrast | reader-agreed-pair share ≥ A0's |
| G5 human | on the blind sheet's random stratum, the arm's share of `incorrect` is ≥ A0's − 0.05 (section 8) |

**Stage 2:**
- Only the passing arm with the largest stage-1 ΔXR2 is opened, together with A0. Ties go to A3, then A4, then A1.
- **Replication:** ΔXR2 > 0 with a one-sided 95% page-bootstrap lower bound > 0.
- The pooled estimate over 232 questions is reported.

**Interpretation (fixed now):**
- **Generation strategy helps:** an arm passes both stages.
- **Does not help:** A3 or A4 passes G1, and every arm that passes G1 has a ΔXR2 Bonferroni-level CI upper bound
  < +0.05.
- **Inconclusive:** anything else.
- No gate-chasing: every arm and endpoint is reported, and no prompt changes after stage-1 data are seen.

**Consequences, from the author's instruction:**
- **Passes** (helps): propose a small partial-specific GRPO pilot, with the diversified generator and a held-out-panel
  or human-validated objective, **for separate approval**. Passing authorises no training.
- **Anything else** (does not help, inconclusive, or a stage-2 failure):
  - terminate effectiveness-focused RL under the current configuration;
  - consolidate the existing findings into the paper;
  - start no further matcher or reward optimisation cycle.

## 7. Execution order, budget and guards

| Step | Where | Paid | Guard |
|---|---|---|---|
| S0 freeze | local CPU | no | this protocol, the manifest, the power check, tests; committed before S1 |
| S1 generation | **one** g6e.xlarge launch, setup mode (`infra/aws.rl_p4r9.env`, `scripts/rl_p4r9_stage.sh`) | GPU | dead-man switch 3.5 h (3.5 × $1.861 = $6.51 < **$7**), idle alarm, terminate on shutdown; smoke test of 2 questions first; stage 1 and stage 2 for all four arms (stage 2 synced to a sealed prefix); no Bedrock call on the instance |
| S2 stage-1 validity and R0 | local CPU (`rl_p4r9_run.py score`) | Bedrock | P3.1-confirmed window; shared phase ledger `data/ledger/RL-P4R9.jsonl`; stage-1 spending stops at **$7.20** |
| S3 stage-1 reads | local CPU (`rl_p4r9_run.py read`) | Bedrock | same window rule, ledger and $7.20 stage cap; a token cap equal to P3.1's confirmed allowance; blocks of 4 complete questions across all arms, so a stop leaves paired data |
| S4 stage-1 analysis | local CPU | no | gates G1–G4; conditional stage-2 power, reported only |
| **S5 human gate** | the author, no AI assistance | no | blind sheet (section 8); **the run stops here** until the sheet is complete |
| S6 stage-1 decision | local CPU | no | G5 → `reports/rl_p4r9/stage1_decision.json` (stage-2 arm or none) |
| S7 stage-2 validity, R0 and reads | local CPU | Bedrock | only A0 and the chosen arm are downloaded and opened; a new confirmed P3.1 window; phase total **$9** |
| S8 stage-2 analysis and sheet | local CPU | no | replication; 120-reply stage-2 sheet (descriptive) |

**Window rule (Bedrock):**
- No call before **2026-12-18 00:00 ET** (the author's "only after December 17").
- Calls run only inside a window that P3.1 has explicitly confirmed, given as `--window-start` / `--window-end` with
  `--p31-confirmed`.
- P3.1 is told before the first call and after the last.

**Budget:**
- Bedrock phase cap **$9**, enforced by one shared BudgetGuard ledger for scoring and reads. Steps run one at a time
  under a lock, so each guard starts from the full phase spend.
- GPU **$7**, enforced by the instance time limit.
- Expected costs (RL-P4R8 plan × RL-P4R7 ledger rates):

| Item | Expected |
|---|---|
| Stage-1 judges + R0 | ≈ $1.9 |
| Stage-1 reads (≈ 14.6k requests, 7.4M tokens) | ≈ $4.3 |
| Stage-2 judges + reads | ≈ $1.4 |
| GPU (≈ 7,400 candidates; about 1–1.5 h including setup) | ≈ $2–3 |
| **Total** | **≈ $10** (hard cap $16) |

- RL-P4 has $52.29 left; less RL-P4e's protected $18, $34.29 is available. After the hard cap, at least $18.29
  remains available within RL-P4, with RL-P4e untouched.
- **No IAM change** and no new credentials. The existing role, bucket and security group are used.

## 8. Human annotation gate (independent, no AI)

**Stage-1 sheet, 120 partial replies:**
- 60 random, split equally over A0 and the arms that pass G1–G4 (over all four arms if none passes);
- 60 enriched with v2 / v4 disagreements on the strict indicator or on abstention, for the same arms;
- one reply per question within an arm and stratum (the enriched stratum may take a second reply per question only to
  fill a shortfall, which the sealed key records).

**Abstention audit:** 100 panel replies, 50 that the v2 lexicon calls abstention and 50 it does not.

**Stage 2:** another 120-reply sheet (A0 and the chosen arm), descriptive.

**Labelling rules:**
- Labels follow `MATCHER_V3_ANNOTATION_GUIDE.md` section 2, unchanged: `correct_unsupported`, `under_specified`,
  `incorrect`, `abstention`, `technical`, `unclear`, plus the dimension fields.
- The sheet hides the arm, reader, matcher class, reward and stratum; they are kept in `reports/rl_p4r9/sealed/`.
- **Every labelled row must carry `h_provenance = independent_human_no_ai`.** The scorer refuses any sheet otherwise.
  AI-assisted labels are never used as ground truth in RL-P4R9.
- G5 uses the random stratum only (rows that are not `unclear` or `technical`). A sensitivity version excludes
  `unsure` rows.

## 9. Power verification (before execution)

From `reports/rl_p4r9/power.json`. All inputs are DEV partial:
- per-question SD of the XR2 gain: 0.133;
- between-arm correlation ρ, using a split-half proxy: 0.30 (95% range 0.02–0.51) with the same generator in both
  halves, so it is optimistic for two different arms;
- stage-2 clustering: 72 prompts on 60 pages (worst-case design effect 1.33).

| | ρ = 0 | ρ = 0.30 (plan; DEV proxy) | ρ = 0.5 |
|---|---|---|---|
| Stage 1: P(pass G2) at a true +0.05 | 0.50 | 0.50 | 0.50 |
| Stage 1: true Δ for 80% | +0.063 | +0.061 | +0.059 |
| **Stage 2 (72): power at a true +0.05** | **0.73** | **0.85** | **0.94** |
| Stage 2: same, worst-case clustering | 0.62 | 0.76 | 0.87 |
| Stage 2: true Δ for 80% | +0.055 | +0.046 | +0.039 |
| Both stages at a true +0.05 | 0.37 | 0.43 | 0.47 |
| Both stages: true Δ for 80% | +0.067 | +0.062 | +0.059 |

If the new arms raise the per-question SD by 20% (50%), stage-2 power at +0.05 drops to 0.73 (0.56) at ρ = 0.3.

**Reading:**
1. **Stage 2 is adequate for its job, only just.** At the plan's ρ = 0.3, which the DEV split-half proxy supports,
   72 prompts give 85% power to replicate a true +0.05 at one-sided α 0.05. With no between-arm correlation, worst-case
   clustering or higher variance, it falls to about 0.6–0.75.
2. **The binding constraint is stage 1, by design.** G2 requires the point estimate to be at least +0.05, so an arm
   whose true effect is exactly +0.05 clears it half the time, whatever the sample size. The design as a whole
   reliably (80%) detects true effects of about **+0.06 to +0.07**, and detects a true +0.05 about 40% of the time.
   That follows from using +0.05 as a minimum effect worth acting on. It is kept, as instructed.

**The 72 prompts and the 146 groups measure different things:**
- **146** (RL-P4R8, `power_partial_R1`) is the number of groups needed to detect, with 80% power at two-sided 0.05, an
  R1-minus-R0 difference in within-group **ranking agreement with the panel** as large as the RL-P4R7 confirmation set
  showed (+0.219). It uses the DEV standard error (0.0745 at 160 groups).
  - That estimand compares two rewards on fixed candidates.
  - At the DEV point estimate (+0.044) it would need about 3,600 groups.
- **72** serves a different endpoint: ΔXR2, a difference between generators in held-out selection gain, which is
  bounded and paired by question. Its per-question SD (0.133) is smaller relative to the +0.05 effect of interest.
- So 72 is **not** short of 146. It is sized for ΔXR2.
- In turn, stage 2 **cannot** confirm the R1 ranking effect: power 0.51 for +0.219 and 0.06 for +0.044. R1 capture is
  therefore descriptive in RL-P4R9, never a gate.

**Gate G5's sample is small.**
- With 15–30 random replies per arm and an `incorrect` share of about 0.15, an arm whose true share equals A0's fails
  G5 29–35% of the time. An arm that is 0.10 worse passes equally often.
- About 200 replies per arm would bring both errors to about 8%.
- **Kept as planned** (120 per stage). Changing it needs the author's approval and is raised in the report.

## 10. Deviations from `CONTROLLED_GENERATION_EXPERIMENT_PLAN.md` (decided before any data)

1. **Stage 2 is generated for all four arms in the one GPU launch.** Only A0 and the chosen arm are downloaded,
   scored and read. The others stay sealed in S3. This adds about 1,150 candidates (minutes of GPU time) and is needed
   because the best arm is unknown at launch and only one launch is approved.
2. **Validity, R0 and reads run on the local CPU**, as RL-P4a scoring did, not on the instance. GPU time is
   generation only.
3. **Holm:** the plan's power table used α = 0.0125 (z = 2.498). The gate is Holm over 3 comparisons (first step
   0.05 / 3). Only the power figures change (section 9).
4. **Reader-agreed-pair share:** all questions as the denominator for G4 (section 5), with the RL-P4R8 denominator
   reported as well.
5. **Stage-1 spending stops at $7.20** to keep at least $1.80 for stage 2 within the $9 cap.
6. **G5 uses the random stratum only**, so the enriched rows do not bias it. The random 60 go to A0 and the arms that
   pass G1–G4.
7. **"Does not help"** uses the Bonferroni-level CI, the same multiplicity level as G2.
8. **No Bedrock call before 2026-12-18 00:00 ET.**

## 12. Addendum: execution approval (author, 2026-12-14, before any data)

Nothing in sections 1–11 changes: thresholds, sample sizes and caps stay frozen.

- **G5 sample kept** at 120 replies per stage. The author accepts G5's limited reliability (section 9).
- **G5-only failure:** if an arm passes G1–G4 but no arm passes G5, the run **stops** and the report says whether a
  larger independent annotation study would be justified. It is not expanded automatically; an expansion needs
  separate approval and its own statistically valid protocol (`decide_stage1` → `g5_only_failure`).
- **No unnecessary annotation:** if no arm passes G1–G4, stage 1 has failed without G5, and the human sheet is not
  requested (`stage1` → `human_annotation_needed: false`). It may still be built for the record.
- **Power accepted:** about 0.43 joint probability of passing both stages at a true +0.05; the aim is a strong,
  reproducible effect, not ruling out smaller ones.
- **Execution approved:** one GPU launch (≤ $7), Bedrock ≤ $9, combined ≤ $16, $1.80 stage-2 reservation, shared
  ledger, RL-P4e $18 protected, no local GPU; only after explicit P3.1 confirmation of a window on or after
  2026-12-18 00:00 ET. Stage-2 outputs of all arms stay sealed until the stage-2 arm is frozen.
- **P3.1 window (confirmed 2026-12-14 by the P3.1 session):** stage 1 Bedrock in Fri 2026-12-18 00:00 ET – Sun
  2026-12-20 23:59 ET, token cap 12M (`--token-cap 12000000`), no quiet hours; GPU launch any time on or after
  Dec 18. P3.1 will say by Thu Dec 17 12:00 ET if its campaign slips into Dec 18. Stage 2 needs a new window.
- **A failed result** reports insufficient statistical evidence (inconclusive) separately from evidence of no
  meaningful effect (does not help), as section 6 defines.

## 11. Not done

- No generation, Bedrock call, GPU use or training.
- No matcher or reward change.
- No new confirmation set.
- No push.

## Appendix: run commands (for execution after approval of the window; not run)

The commands below use these placeholders:
- `<b>`: the bucket and prefix from `infra/aws.local.env`;
- `<window>`: `--window-start … --window-end … --deadline … --p31-confirmed`;
- `<T>`: P3.1's confirmed token allowance.

```bash
# S1 (GPU, one launch; dry-run first, then --execute --approved RL-P4R9)
infra/aws/launch.sh --env papers/p3-adaptive-failure-synthesis/infra/aws.rl_p4r9.env \
  --config configs/rl/rl_p4r9_score.yaml --mode setup --max-hours 3.5
#   then, through SSM on the instance: bash scripts/rl_p4r9_stage.sh   (it shuts the instance down when done)
aws s3 cp s3://<b>/runs/rl_p4r9/gen/ data/rl_p4r9/gen/ --recursive        # stage 1 only; gen_sealed/ stays in S3
python scripts/rl_p4r9_run.py verify-gen --stage stage1
# S2-S3 (Bedrock, P3.1 window)
python scripts/rl_p4r9_run.py score --stage stage1 <window>
python scripts/rl_p4r9_run.py items --stage stage1 && python scripts/rl_p4r9_run.py plan --stage stage1
python scripts/rl_p4r9_run.py read  --stage stage1 <window> --token-cap <T>
# S4-S6 (CPU; the human gate in between)
python scripts/rl_p4r9_analysis.py stage1
python scripts/rl_p4r9_blind.py sheet --stage stage1          # -> stop; the author labels without AI assistance
python scripts/rl_p4r9_blind.py score --stage stage1 && python scripts/rl_p4r9_analysis.py decide-stage1
# S7-S8 (only if a stage-2 arm is named): download stage2_A0 + stage2_<arm> + stage2_gen_manifest.json from
# gen_sealed/, then verify-gen / score / items / read --stage stage2, analysis stage2, blind sheet stage2
```
