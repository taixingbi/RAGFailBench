# Paper 3 — Figure review package (D108; revised D109)

For author review before drafting. Each figure has a draft caption, the claim it is meant to carry, the evidence
status of that claim, an overstatement check, and a recommended placement. Numbers carry their registry IDs from
`scripts/paper3_claims.py` (170 claims, all verified against the artifacts).

- Source data: each figure has a CSV next to it in `reports/paper3/figures/`.
- Rebuild: `python scripts/paper3_figures.py` (byte-stable; colour check in `palette_check.json`).
- Status tags: **PR** = pre-registered, **PH** = post hoc, **HO** = held-out models, **AUTO** = automatic labels only.

## Summary (D109 manuscript numbering)

D109 changes:
- Both decompositions are central: manuscript Figures 2 and 3.
- "Validity" is relabelled "automated validity" in every figure.
- New Figure 3, the stages per operator.
- Budget curves move to the appendix.

| Manuscript # | File | Carries | Placement | Changed in D109 |
|---|---|---|---|---|
| 1 | `fig1_architecture` | setup | main | — |
| **2** | `fig3_decomposition_summary` | **Decomposition 1 (a) and Decomposition 2 (b)** | **main, first results figure** | labels: "automated validity"; footnote: not human-validated |
| **3** | `fig3c_validity_stages_by_operator` | **Decomposition 2 per operator** | **main** | **new** |
| 4 | `fig3_validity_vs_effect` | effectiveness given validity per operator; SHN contrary evidence | main (appendix if space runs out, with the SHN text kept in §8) | label: "Δ autom. validity" |
| 5 | `fig5_evaluator_agreement` | cross-Evaluator reproducibility | main | — |
| 6 | `fig6_selection_transfer` | selection transfer | main | — |
| A1 | `fig2_budget_curves` | registered endpoint by budget | appendix | moved from main |
| A2 | `fig4_reward_signal` | reward-signal learnability (Table 4 in main) | appendix | — |
| A3 | `fig7_rl_p4r9_controlled_generation` | RL-P4R9 (Table 6 in main) | appendix | — |

The sections below keep their D108 file-based headings. The captions are updated to D109 wording where marked.
The bandit study stays in the appendix, without a figure.

---

## Figure 1 — Study design

![Figure 1](../reports/paper3/figures/fig1_architecture.png)

**Draft caption.** Training and evaluation pipeline. A Qwen2.5-7B-Instruct generator with a LoRA policy writes eight
candidate passages per prompt for one of three failure operators. Each candidate passes a validity gate
(deterministic checks, then two training judges) and receives a behavioural-effect score from a training Evaluator
(gemma-3-4b) and answer matcher, or from two retrievers for semantic hard negatives. The reward R0 combines the two,
and group-relative advantages update the policy (GRPO). Evaluation uses only models not used in training: held-out
judges, a held-out Evaluator, three held-out retrievers and, in later analyses, a three-model Evaluator panel.

**Claim carried.** None (setup). It makes visible that validity and effectiveness are measured by different
components, and that held-out evaluation shares no model with training.

**Overstatement check.** Passed. The Validity box in the held-out row lists the deterministic checks, so readers
can connect it to Figure 3a(b). "Evaluator panel (RL-P4R to R9)" makes clear that the panel analyses are later
phases, not part of the RL-P4a replication.

**Placement.** Main, §3.

---

## Figure 2 → manuscript Figure A1 (appendix, D109) — Valid-and-effective yield by sampling budget

![Figure 2](../reports/paper3/figures/fig2_budget_curves.png)

**Draft caption.** (a) Valid-and-effective (VE) rate as a function of the number of candidates sampled per prompt,
for the original model and three GRPO seeds (RL-P4a replication set: 585 prompts, 115 pages; shaded band: 95%
interval of the original model). (b) GRPO minus original, at the same N (squares) and against original best-of-8
(diamonds), with 95% intervals from a seed + page bootstrap. The pre-registered endpoint is GRPO best-of-4 vs
original best-of-8: +6.78 pp [3.61, 9.95] (1.1). Other contrasts are post hoc.

**Claim carried.** F1: GRPO reaches a given VE yield with fewer candidates. Best-of-4 exceeds original best-of-8.

**Overstatement check.**
- Equal N is not equal cost. GRPO candidates are 5–14% longer, and more of them reach the judges; the RL-P4a report
  gives best-of-4 as 19–26% cheaper per output than original best-of-8. The caption must not say "at equal cost".
- The same-N gains in (b) are post hoc and must be labelled so; only the diamond at N = 4 is registered.
- VE here mixes validity and effectiveness. Figure 3a shows that the gain is a validity gain, so Figure 2 should
  never be described as "more effective failures".

**Placement.** Main, §5.1. If space runs out, move it to the appendix: Figure 3a(a) contains the registered contrast.

---

## Figure 3a → manuscript Figure 2 — The two decompositions (headline)

![Figure 3a](../reports/paper3/figures/fig3_decomposition_summary.png)

**Draft caption (D109).** What GRPO improves.
- (a) Decomposition 1. The registered gain in valid-and-effective yield of GRPO best-of-4 over original best-of-8,
  +6.8 pp [3.6, 10.0] (1.1), splits exactly into an automated-validity part, +8.1 pp [5.3, 10.9] (1.3d), and an
  effectiveness-given-validity part, −1.3 pp [−3.9, +1.4] (1.3e).
- (b) Decomposition 2. The single-sample automated-validity gain, +19.9 pp [16.1, 23.7] (1.3), splits exactly into
  format compliance, +8.9 pp (1.10a), deterministic-rule compliance, +11.1 pp (1.10b), and held-out LLM-judge
  acceptance, 0.0 pp [−1.0, +1.0] (1.10c). The judges accept 92.0% of rule-passing outputs for both models (1.10d,
  1.10e).

Automated validity is not human-validated semantic validity. Additive Shapley splits, post hoc; seed + page
bootstrap; RL-P4a, 3 seeds.

**Claim carried.**
- F1: the improvement is in validity, not in effectiveness given validity.
- New in D108: the validity improvement is in passing the format and deterministic checks. The judge stage does
  not change.

**Evidence status.**
- (a): the total is **PR HO AUTO**; the split is **PH**.
- (b): **PH**. It reuses the registered estimator and bootstrap draws, and every number reproduces under Python 3.11
  and 3.12.

**Overstatement check.**
- The effectiveness part has a CI that includes 0. Do **not** write "no effect", "equivalent" or "RL does not
  improve effectiveness". Write: "the data show no improvement in effectiveness given validity; the interval
  [−3.9, +1.4] includes both small losses and small gains". The paper registered no equivalence margin, so it cannot
  claim equivalence.
- E|V is conditional on a post-treatment variable (validity): the set of valid outputs differs between models. The
  split is descriptive, not causal. This must be stated in the caption or the text next to it.
- Panel (b) does **not** show that the validity gain is spurious. It shows where the gain is measured. Whether
  rule-rejected outputs are truly invalid is the open question that the proposed human study (stratum DR) answers.
- The judge part being 0.0 is not "the judges are unaffected by GRPO". The judge pass rate given the checks is equal
  for both models, [−1.9, +1.9] pp (1.10fci).

**Placement.** Main, first results figure (§5.1).

---

## Figure 3c → manuscript Figure 3 — Automated-validity stages per operator (new, D109)

![Figure 3c](../reports/paper3/figures/fig3c_validity_stages_by_operator.png)

**Draft caption.** Decomposition 2 by failure operator (GRPO vs original, one sample per prompt, 195 prompts per
operator, 3 seeds). The automated-validity gain is format compliance for conflicting evidence (+22.6 of +23.9 pp;
1.10n), format and rule compliance for partial evidence (+7.7 and +11.7 pp; 1.10p, 1.10o), and rule compliance for
semantic hard negatives (+16.8 pp; 1.10q). The held-out-judge part lies within ±1 pp for every operator (1.10r).
Exact Shapley splits, post hoc; 95% seed + page bootstrap intervals.

**Claim carried.** What GRPO learned differs by operator, but in every operator it is a checkable constraint
(format or rules), not a change in judge acceptance.

**Overstatement check.**
- "Rules" are heuristics (length ranges, lexical topic overlap, kept-text ratio). A rules gain is not a semantic
  gain until humans say so; the caption states "compliance".
- Per-operator intervals are not corrected for multiplicity.
- The judge bar for conflict (+0.5) is drawn in the lightest shade and is hard to see. Its value is printed, which
  is intended.

**Placement.** Main, §7, directly after Figure 2.

---

## Figure 3b → manuscript Figure 4 — Per-operator differences

![Figure 3b](../reports/paper3/figures/fig3_validity_vs_effect.png)

**Draft caption.** Differences between GRPO and the original model in held-out validity (filled circles),
effectiveness given validity (open squares) and VE (triangles), overall and per operator, with 95% seed + page
bootstrap intervals. (a) one sample per prompt; (b) GRPO best-of-4 vs original best-of-8. For conflicting and
partial evidence, effectiveness given validity is measured by the held-out Evaluator; its interval includes 0 in
every operator and contrast. For semantic hard negatives (SHN), the effect is retrieval-based and measured with a
lenient metric that 95% of valid original outputs already pass (3.1sb). Under it, GRPO's effect given validity is
+1.4 pp [0.3, 2.7] (3.1s). Under the strict metric (at least two of three held-out retrievers rank the passage
above the gold passage; original rate 0.25), it is +5.0 pp [1.0, 9.2] (3.1ss); at best-of-4 vs best-of-8 it is
+4.8 [−2.0, +11.3] (3.1ss4).

**Claim carried.**
- F1 per operator.
- The **contrary evidence** for SHN: a small effectiveness-given-validity gain at N = 1 that does not depend on the
  lenient metric.

**Overstatement check.**
- The figure plots only the lenient SHN metric. The caption must give the strict result, so that the contrary
  evidence is not understated by the ceiling.
- The SHN gain is a retrieval effect (ranking against the gold passage), not an Evaluator behaviour change, so it
  does not contradict F3, which is about Evaluator-based effects. The text must say "for the two Evaluator-based
  operators" wherever it says that effectiveness given validity did not improve.
- Mechanism not tested: GRPO learned to satisfy the lexical topic-overlap rule (D108). That may itself raise
  lexical retrieval rank, which would make part of the SHN gain a side effect of that rule. Present this as a
  hypothesis only.
- Per-operator intervals were not corrected for multiplicity. Say so.

**Placement.** Main, §5.1, next to or directly after Figure 3a. If space is short, (b) alone can stay and (a) can
move to the appendix.

---

## Figure 4 → manuscript Figure A2 — Reward-signal imbalance

![Figure 4](../reports/paper3/figures/fig4_reward_signal.png)

**Draft caption.** Share of within-group reward variance attributable to (a) the validity tier (valid / invalid /
format-invalid) and (b) the behavioural-effect term, in the actual GRPO training groups (RL-P4a, 3 seeds, groups
of 8). Within-group sums of squares pooled over groups; 95% prompt-cluster bootstrap intervals. Validity tier:
conflict 0.969 [0.964, 0.974] (2.1r), partial 0.985, SHN 0.990. Effect term: 0.018, 0.008, 0.003 (2.1ce–se).
Short vertical marks show the RL-P4R8 estimates, which use a different definition: the mean of per-group shares
over mixed groups only (2.2c–p1).

**Claim carried.** F2: under R0, group-relative advantages carry almost no information about behavioural effect.

**Overstatement check.**
- The x-axis in (a) starts at 96%. The values are printed on the plot, and the caption must state the truncation.
- The percentages hold only for R0 and these groups, operators and Evaluators. Do not generalise them to "RL
  rewards" or to other reward designs.
- The RL-P4R8 marks use another aggregation. The figure keeps them visually distinct (ticks, not dots), and the text
  must not average or compare the two sets as if they measured the same thing.
- F2 explains why effectiveness was hard to learn under R0. It does not show that a rebalanced reward would succeed:
  RL-P4R7 / RL-P4R8 tested R1 without a training run.

**Placement.** Appendix. Table 4 in the main paper carries the numbers.

---

## Figure 5 — Evaluator agreement and reproducibility

![Figure 5](../reports/paper3/figures/fig5_evaluator_agreement.png)

**Draft caption.** (a) Agreement between Evaluators on which candidates are effective (Cohen's κ for pairs, Fleiss'
κ for three Evaluators; 95% intervals where available). Conflict: reference pair κ = 0.27 [0.14, 0.40] (3.3c);
three Evaluators κ = 0.12 (3.4c). Partial: 0.3995 (3.3p; below the bar) and 0.48 (3.4p). The dashed line is the pre-registered bar
of 0.40. (b) For conflicting evidence: share of reads that change when the two passages are swapped (38.5%, 3.5),
share of rank variance that is reproducible across orders (44.8%, 3.6), and same-Evaluator pair concordance across
orders for seven Evaluators (49–59%, chance 50%). All labels are automatic (LLM Evaluators and answer matcher).
Calibration and validation sets are development data from the RL-P4a training rollouts.

**Claim carried.** F3: behavioural effectiveness, as measured, is Evaluator-specific and order-sensitive,
especially for conflicting evidence.

**Overstatement check.**
- The partial reference-pair κ is 0.3995, which **fails** the 0.40 bar. In the figure its point sits on the dashed
  line, so the caption and Table 5 give the value to four decimals and say it fails. Never round it to "0.40".
- "Automatic labels only" is printed under the figure. Until humans label replies (proposal, Q5), the figure cannot
  separate Evaluator disagreement from matcher artifacts.
- The 49–59% concordance range is across seven Evaluators. It is not a CI.
- D108 change: the legend was moved off the data, and the 0.40 line no longer crosses it.

**Placement.** Main, §5.3.

---

## Figure 6 — Selection transfer

![Figure 6](../reports/paper3/figures/fig6_selection_transfer.png)

**Draft caption.** Gain in strict effectiveness over a random valid pick when one of eight candidates is selected
by different signals (RL-P4R8 development groups, 160 per operator, matcher v2). Circles: selectors available at
generation time (R0, R1, training Evaluator). Diamonds: selection by held-out Evaluators, scored on different
Evaluators or passage orders (post hoc). Open circle, shaded: the same-panel oracle, an in-sample upper bound that
selects and scores with the same panel. Conflict: oracle +11.7 pp (5.1c), held-out selection +2.1 pp (5.1cx).
Partial: oracle +7.8 pp (5.1p).

**Claim carried.**
- F3 / F4: a large in-sample headroom mostly disappears when selection and scoring use different Evaluators.
- For conflict, the achievable selectors are not better than random.

**Overstatement check.**
- The oracle is shaded and labelled as an in-sample upper bound. Never call it achievable.
- "Panel, order split" has no partial-evidence entry because partial items were read in one order only; the caption
  must say this so the empty row is not read as a missing result.
- For partial evidence the achievable selectors do beat random (intervals above 0). The text must not say "no
  selector helps" for partial.
- Development data: these are selection diagnostics, not a test-set result.

**Placement.** Main, §5.3 or §5.4.

---

## Figure 7 → manuscript Figure A3 — RL-P4R9 controlled generation

![Figure 7](../reports/paper3/figures/fig7_rl_p4r9_controlled_generation.png)

**Draft caption.** RL-P4R9, stage 1: prompting the base generator with explicit target strategies for partial
evidence (no RL). (a) Difference in held-out selection gain (XR2) between each arm and the control A0, under the
primary matcher (v2), the registered matcher and the exploratory v4. Thick bars: 95% intervals; thin bars:
Bonferroni-adjusted. (b) Pre-registered gates. No arm passed all of G1–G4; A4, the only arm to pass G2 (+0.059,
5.6), failed the manipulation check G1 (median 5 of 8 target strategies against a rule of at least 6; 5.6m). The
frozen outcome is **inconclusive** (5.6o), and stage 2 remains sealed and unopened.

**Claim carried.** F4: this attempt to steer generation toward effective partial evidence did not meet its
pre-registered criteria. Because the manipulation did not take effect, the test is uninformative about whether
controlled generation can help.

**Overstatement check.**
- The figure states "Not evidence that targeted generation cannot help." Keep this sentence in the manuscript text.
- The A4 gain depends on the matcher. Under v4 it is +0.017 with a CI including 0 (5.6v4). Report this next to the
  v2 result.
- The pass/fail labels are text, not colour alone (checked for colour-vision deficiency).

**Placement.** Appendix, with Table 6 (main) carrying the formal outcome. RL-P4R9 is a prompting study, so it is
supporting evidence for F4, not a main result.
