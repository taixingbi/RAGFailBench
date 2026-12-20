# Paper 3 — Claim-to-evidence matrix

One row per manuscript claim. Updated 2026-12-19 for the approved manuscript plan (D107) and the D108 review.

## D112 corrected matrix (supersedes the rows marked below; D110 rows kept as the baseline record)

Source: [PAPER3_D112_REANALYSIS_REPORT.md](PAPER3_D112_REANALYSIS_REPORT.md) and
[PAPER3_FACTUAL_CORRECTIONS.md](PAPER3_FACTUAL_CORRECTIONS.md); artifact `reports/paper3/reanalysis_d112.json`;
registry IDs `R.*` (269 checks, 0 failed).

**Status codes.** Two codes are new: X, an exploratory finding, and W, wording guidance only.

| Status code | Meaning |
|---|---|
| PR | pre-registered |
| PH | post hoc |
| HO | held-out evaluation data |
| DEV | development data |
| AUTO | automatic labels |
| X | exploratory |
| W | wording guidance only |

**Corrected claims.** The verdict column gives each claim's status after D112.

| Claim (permitted wording) | Evidence (Reg.) | Status | Supersedes | Verdict |
|---|---|---|---|---|
| The registered VE yield rises by +6.8 pp [3.6, 10.0], GRPO@4 vs original@8 | 1.1, 1.1ci | PR HO AUTO | — | unchanged |
| Within operators (equal weights, primary explanatory analysis), most of the registered gain is automated validity: validity part +4.9 pp [2.7, 7.2], effectiveness part +1.8 pp [−0.4, 4.1] (share 0.73 [0.50, 1.01]) | R.1v, R.1vci, R.1e, R.1eci, R.1s | PH HO AUTO | 1.3d, 1.3e, 1.3f (pooled; now secondary) | weakened ("mostly", not "accounted for") |
| At one sample (generator-level), the yield gain is almost entirely automated validity: +10.7 pp of +11.0; effectiveness part +0.3 [−1.0, 1.5] | R.3v, R.3e, R.3eci | PH HO AUTO | — | strengthened (new) |
| The pooled decrease in effectiveness given validity (−1.9 pp) is an operator-composition effect (−4.6 [−6.6, −2.8]); E\|V does not fall within any operator. **No claim that effectiveness decreased** | R.2c, R.2cci, R.2w, R.2pc/pp/ps, R.2pib/pia | PH HO AUTO | 3.1 (pooled ΔE\|V as a direction), 1.3e | withdrawn as a direction |
| No change in effectiveness given validity is detected (neither gain nor loss), under lenient automatic labels | R.1eci, R.3eci, R.4qci, R.4lo | PH HO AUTO | 3.1 | inconclusive (sharpened) |
| Generator-level (N = 1) automated-validity gain = format +8.9 + rules +11.1; held-out judges 0.0 | 1.10a–c, R.5f1/r1/j1 | PH HO AUTO | — | unchanged |
| At the registered contrast the validity gain is mostly format (+11.6 [8.8, 14.5]); rules +2.0 [−1.4, 5.2]; judges −0.5 [−2.0, 0.9]. The split depends on budget and selection; never mix contrasts | R.5f4/r4/j4, R.5b1/b8 | PH HO AUTO | abstract sentence combining 1.1 with 1.10a–c | new (correction) |
| The format gain is largely learned JSON escaping (853 of 953 original format failures are unescaped quotes; 1 is truncation) | R.9q, R.9tr | PH | — | new (W) |
| Under TRL's group normalization, the effect term carries 13–17% of advantage energy (25–37% in all-valid groups); the validity tier 48–61% | R.6e*, R.6t*, R.6av | PH DEV AUTO | 2.1*, 2.2*, 2.3 as a learnability argument | **C6 refuted:** "almost no information" withdrawn |
| Effect signal is sparse for partial evidence (8.8% of groups vary in effect among valid) and competes with judge-confidence variation (type correctness 24% for conflicting) | R.6vp, R.6ty | PH DEV AUTO | 2.1z* (kept) | new (X) |
| Training-proxy effect among training-valid replication candidates rose by +2.9 (conflicting) and +4.7 (partial) pp, intervals including 0 | R.8tc, R.8tp | PH AUTO | — | new (X) |
| The lenient SHN metric is weak: 44–50% of its positives outrank gold in no held-out retriever; strict effective share 25% (original) vs 29–32% (GRPO) | R.7nw, R.7st | PH HO AUTO | — | new (construct validity) |
| Strict SHN gain +5.0 pp at one sample | 3.1ss | PH HO AUTO X | — | unchanged (exploratory) |
| Distinct questions: 195, each nested in one page; question-level intervals now use 195 clusters | R.0q, R.0p, R.4qci | PH | I.2, I.3 (585 prompt clusters) | corrected |
| Checkpoints were selected on development prompts by held-out VE (held-out judges, Evaluator, retrievers); selected-minus-runner-up margins 0.6–1.1 pp | RL-P4 protocol §4.3; RL-P4a report | PR | §4 "Separation" sentence | corrected (W) |
| Figure A3: A0's median target count is 6 (A4: 5) | R.A3, P4R9 keys | PR stage 1 | hard-coded string | verified |
| Appendix G cases: 18 cells, seed 2467373847, one uniform draw per cell, no replacements | R.G; `appendix_g_manifest.json` | approved D112 | — | executed |

**Rows of the D110 matrix below that are superseded:**
- the Decomposition 1 rows (1.3d–f), as headline numbers;
- row 3.1, as a directional statement;
- rows 2.1–2.3, as a learnability argument;
- the question-cluster sensitivity rows (I.2, I.3).

The registry entries stay, because they are correct values of the analyses they describe.

**D110 (first full draft):** the registry gained 39 entries for values the draft cites (per-operator effectiveness
given validity, stage rates, question-cluster sensitivity, annotation precision); it now holds 215 checks, all passing.
The manuscript-level audit, which checks every displayed number against its artifact, is
[PAPER3_MANUSCRIPT_CLAIM_AUDIT.md](PAPER3_MANUSCRIPT_CLAIM_AUDIT.md).

**What changed in D109 (repositioning):**
- The paper is organized around two decompositions and six distinctions (outline). Row numbers and IDs are kept, and
  each row's finding maps onto the new sections: §6 Decomposition 1 (rows 1.1–1.3, 3.1); §7 Decomposition 2 (rows
  1.4, 1.10, 1.11); §8 conditional effectiveness (row 3.1); §9 reward signal (rows 2.*); §10 reproducibility and
  repairs (rows 3.2–3.8, 4.*, 5.*).
- "Validity" in rows 1.x means **automated validity**. No row supports a semantic-validity claim. Row 1.11 is the
  placeholder for the human result.
- New registry IDs 1.10n–s (stages per operator; automated gain among parseable outputs, +10.5 pp). Registry: 176
  checks.
- Novelty wording follows the D109 [PAPER3_NOVELTY_ASSESSMENT.md](PAPER3_NOVELTY_ASSESSMENT.md). The stage pattern is
  implicit in Thorne et al. (2024), so row 1.10 claims only the explicit decomposition.

**What changed in D108:**
- New row 1.10: the held-out validity gain is located in the format and deterministic-rule stages; the held-out
  judges' acceptance of rule-passing outputs is unchanged (Reg. 1.10a–m; `validity_stages` in the decomposition).
- Row 3.1: SHN contrary evidence under the strict metric (Reg. 3.1s–3.1ss4); wording forbids "no effect" and
  "equivalent".
- Novelty wording for every claim follows [PAPER3_NOVELTY_ASSESSMENT.md](PAPER3_NOVELTY_ASSESSMENT.md); the registry
  has 170 checks.

**What changed in D107:**
- The validity / effectiveness decomposition is now a committed artifact, `reports/paper3/decomposition.json`
  (script `scripts/paper3_decomposition.py`). Its rows replace the earlier **NEW** values. CIs are now the
  seed + page hierarchical bootstrap of the primary analysis, not the earlier eval-only interval, so several CIs
  are wider than in the first version of this matrix.
- Every number used by the manuscript plan is registered in `scripts/paper3_claims.py` (139 checks; `python
  scripts/paper3_claims.py`, result in `reports/paper3/claims_check.json`). The **Reg.** column below gives the
  registry ID.
- Matcher "accuracy" is now written as agreement with AI-assisted reference labels everywhere.
- The claims map onto the four approved findings: Claim 1 → F1; Claim 2 → F2; Claim 3 → F3; Claims 4 and 5 → F4.

**Paths:** relative to `papers/p3-adaptive-failure-synthesis/`.

**CIs:** 95% page-cluster bootstrap unless noted. "hier." means seed + page hierarchical.

**Status codes:**

| Code | Meaning |
|---|---|
| **PR** | pre-registered (protocol committed before the data were read) |
| **PH** | post hoc |
| **C** | confirmatory |
| **X** | exploratory |
| **DEV** | development data (questions or groups inspected before) |
| **HO** | held-out evaluation data (never used for training or selection; not the sealed test) |
| **AUTO** | automatic labels (LLM judges / evaluators / matchers) |
| **AI** | AI-assisted labels, author-accepted |
| **HUM** | independent human labels. **No row has HUM: none exist** |

**Verification tags:**

| Tag | Meaning |
|---|---|
| **V-JSON** | value in the named JSON key |
| **V-RECOMP** | recomputed from raw JSONL |
| **V-DEC** | committed decomposition artifact `reports/paper3/decomposition.json` (D107), post hoc |
| **DOC** | markdown only |

---

## Claim 1 — RL improves the validity of generated RAG failure evidence

| # | Proposed manuscript claim | Experiment / artifact | Data, n | Metric, effect | CI | Status | Limitations | Recommended wording |
|---|---|---|---|---|---|---|---|---|
| 1.1 | GRPO improves valid-and-effective (VE) output reproducibly across seeds | RL-P4a; `reports/rl_p4a/results.json` → `multi_seed.primary_hierarchical`, `gate` (V-JSON) | replication set: 585 prompts, 115 pages, 3 seeds, 8 candidates per prompt | VE GRPO@4 − original@8 = **+6.78 pp** (45.41% vs 38.63%); seeds +7.78 / +6.32 / +6.24; seed SD 0.86 | hier. **[3.61, 9.95]** | PR, C, HO, AUTO; gate G-P4a PASS (A1–A6) | one generator, one corpus (Wikipedia, 3 page categories); replication set reused from RL-P3b, not the sealed test; 3 seeds | "Across three independent seeds, GRPO best-of-4 exceeded original best-of-8 by 6.8 pp VE (95% CI 3.6–10.0)." |
| 1.2 | The gain replicates on fresh pages from a single run | RL-P3b; `reports/rl_p3b/results.json` → `primary` (V-JSON, V-RECOMP) | 585 prompts, 115 never-used pages, 1 adapter | +5.90 pp | [2.58, 9.15] | PR, C (single test), HO, AUTO | the adapter came from RL-P3a, whose gate was NO-GO; the single-cache re-analysis gives +6.41 [3.00, 9.78] (D073) | report the registered number; footnote the re-analysis |
| 1.3 | Most of the VE gain is validity | V-DEC → `validity_effectiveness.rl_p4a.grpo1_vs_base1.hierarchical`, `.grpo4_vs_base8.hierarchical`, `.rl_p3b.B04_minus_B00` (Reg. 1.3–1.3f) | as 1.1 / 1.2 | held-out validity @1: **+19.9 pp** (seed mean); RL-P3b +22.5; @4 vs @8 +13.1. Shapley split of the primary ΔVE (+6.78): validity part **+8.1**, effect-given-valid part −1.3; validity share 1.19 | hier. **[16.1, 23.7]**; [19.4, 25.7] (page); hier. [8.6, 17.4]; share [0.83, 1.91] | **PH**, X, HO, AUTO, V-DEC | the pre-registered endpoint was VE; E\|V is conditional on validity; question-level cluster bootstrap gives similar CIs (sensitivity row in the artifact) | "A post-hoc decomposition attributes the VE gain to automated validity (+19.9 pp at one sample, 95% CI 16.1–23.7); no improvement in effectiveness given validity was detected." Never "semantic validity" or "no change" |
| 1.4 | Format errors drop sharply | V-DEC (Reg. 1.4) | as 1.3 | format-invalid −15.9 pp (@1); conflict −30.9, partial −16.6, SHN −0.4 | hier. [−19.9, −12.2] | PH, X, V-DEC | format is a large part of validity; "validity" ≠ semantic correctness only | state both format and semantic validity |
| 1.10 | The automated-validity gain is a gain in format and rule compliance (Decomposition 2) | V-DEC → `validity_effectiveness.rl_p4a.validity_stages` (Reg. 1.10a–r) | as 1.3 | exact 3-factor Shapley split of +19.9 pp @1: format +8.9, deterministic rules +11.1, held-out judges 0.0; judge pass rate given the rules 0.920 for both models; rules that move: SHN topic overlap and length, partial length ratio and kept text; answer leakage unchanged. Per operator: conflict format +22.6 of +23.9; partial format +7.7, rules +11.7; SHN rules +16.8; judge part within ±1 pp | format [6.8, 11.0]; rules [8.3, 13.7]; judges [−1.0, +1.0]; judge-rate Δ [−1.9, +1.9] | **PH**, X, HO, AUTO, V-DEC (D108) | the rules are heuristic proxies, not semantic validation; whether rule-rejected outputs are truly invalid is untested (human study, stratum DR) | "GRPO mainly learned to satisfy the format and rule-based validity constraints; among outputs that satisfy them, the held-out judges' acceptance did not change." Not: "the validity gain is spurious" |
| 1.11 | Semantic validity (human) | **no evidence yet**: protocol `PAPER3_HUMAN_ANNOTATION_PROPOSAL.md` (D109) | — | automated counterpart among parseable outputs +10.5 pp (Reg. 1.10s) | — | **pending**; pre-registered decision rules D0–D3 | until labels exist, no semantic-validity claim of any kind | "Whether the automated validity gain reflects semantic validity remains untested" (or interpretation I / II / III after the study) |
| 1.5 | Per operator | RL-P4a `multi_seed.per_operator` (V-JSON) | 195 prompts per operator | VE Δ: conflict **+12.48**, partial **+5.64**, SHN +2.22 | [7.91, 17.28]; [1.28, 10.25]; [−3.39, 7.94] | PR (reported), C for the pooled gate only; per-operator values are secondary | SHN lenient metric: 95–99% of valid SHN pass | report per-operator values as secondary |
| 1.6 | The SHN gain appears on the strict metric | RL-P4a `multi_seed.primary_strict_hierarchical` | as 1.1 | strict VE +7.35 pp | hier. [4.18, 10.42] | PR secondary, HO, AUTO | strict definition = 2 of 3 held-out retrievers; RL-P3b used a different (1 of 2) definition | do not combine with RL-P3b's strict values |
| 1.7 | GRPO does not replace best-of-N | RL-P4a `by_N_vs_base_8.1` | as 1.1 | GRPO@1 − original@8 = −4.71 pp | [−7.80, −1.68] | PR (reported), HO | — | "a single GRPO sample remains below best-of-8 filtering" |
| 1.8 | The first GRPO gate failed | RL-P3a; `reports/rl_p3a/final.json` → `gate` (V-JSON, V-RECOMP) | dev_eval 264 prompts, 88 pages, 1 seed | GRPO − best-of-8 = −3.6 pp (gate 2 fail); vs optimised prompt +12.1 | [−8.1, +0.8]; [+7.9, +16.5] | PR, X by its own protocol (one seed, DEV) | SHN effect scored with training retrievers; held-out evaluator not cached (±1 pp) | report as the motivating NO-GO |
| 1.9 | Overfitting checks | RL-P4a `gate.A5_tolerances`, `log_history.json` | as 1.1 | leakage s33 +4.62 pp (limit +5); max KL 0.436 (limit 0.5) | — | PR tolerances | near-threshold values | report as near-threshold |

## Claim 2 — Validity dominates the within-group reward signal under the current reward

| # | Proposed claim | Experiment / artifact | Data, n | Metric, effect | CI | Status | Limitations | Recommended wording |
|---|---|---|---|---|---|---|---|---|
| 2.1 | Validity tier explains almost all within-group reward variance in training | RL-P4R Phase 1; `reports/rl_p4r/phase1_audit.json` → `B_training_groups` (V-JSON); recomputed with CIs in V-DEC → `reward_signal` (Reg. 2.1–2.1z) | RL-P4a training groups: conflict 788, partial 797, SHN 815 (3 seeds × 800 prompts × 8 completions) | validity share **0.969 / 0.985 / 0.990**; effect share 0.0181 / 0.0083 / 0.0026; per seed 0.968–0.970 (conflict) | prompt-cluster bootstrap: conflict [0.964, 0.974], effect [0.015, 0.022] | PH audit, X, DEV (training rollouts), AUTO | descriptive; R0 only | "Under R0, the valid/invalid split accounted for 97–99% of within-group reward variance and the effect term for at most 1.8%." |
| 2.2 | The same holds on DEV groups for R0 and R1 | RL-P4R8; `reports/rl_p4r8/analysis.json` → `DEV.<op>.learnability.validity_vs_effectiveness` (Reg. 2.2*) | 101 conflict / 99 partial **mixed** groups (valid and invalid both present) | R0 0.966 / 0.973; R1 0.979 / 0.981 (**mean of per-group shares**; pooled: R0 0.968 / 0.972) | none | PR protocol (descriptive part), X, DEV | different inclusion rule (mixed groups only) and aggregation (mean of ratios) from 2.1; do not pool the two | as 2.1, stating the inclusion rule |
| 2.3 | The effect term stays small under alternative effect measures | RL-P4R2; `reports/rl_p4r2/panel_calib.json` → `learning_signal` | calibration set, 80 groups per operator | effect share 1.4–2.8% (panel-majority and logged); **single-evaluator MiniMax up to 3.98%** | none | X, DEV, AUTO | the report's "≤ 2.8% for every measure" is wrong (MiniMax) | "≤ 2.8% for panel-majority measures; up to 4% for one evaluator" |
| 2.4 | Dominance is a design property | RL-P4R3; `reports/rl_p4r3/rewards_calib.json` | calibration set | separate objectives: effect share 33.7–55.5% (conflict), 21.8–30.1% (partial); re-weighting leaves rankings unchanged | none | X, DEV, offline | not trained; offline re-scoring only | "dominance is a property of the tiered reward, not of the task" |
| 2.5 | Structural reason | `docs/rl/REWARD_DESIGN.md`, `src/ragfailbench/rl/rewards.py` | — | valid–invalid gap ≥ 0.6–0.7; effect contribution ≤ 0.28 | — | design fact | — | state in the method section |
| 2.6 | Reward noise from the judge exceeds noise from the effect | RL-P4R4 audits; `reports/rl_p4r4/audits.json` → `A2` | training rollouts | identical completions with different `type_correctness`: 40.0% of conflict pairs (11.7% partial); equalising changes the best candidate in 33.5% of conflict groups | none | X, DEV; rules committed with the results (not verifiable as pre-registered) | — | appendix (reward audits) |

## Claim 3 — Behavioural effectiveness is substantially harder to optimise reproducibly than validity

| # | Proposed claim | Experiment / artifact | Data, n | Metric, effect | CI | Status | Limitations | Recommended wording |
|---|---|---|---|---|---|---|---|---|
| 3.1 | RL does not raise the effect per valid output | V-DEC (Reg. 3.1–3.1c) | as 1.1 / 1.2 | effect given valid: RL-P4a −1.9 pp (@4 vs @8), −1.0 (@1); RL-P3b @4 vs @8 −4.5. Per operator @1: conflict −1.5 [−6.3, +3.6], partial +2.2 [−4.9, +9.6], **SHN +1.4 [+0.3, +2.7]** (lenient metric); **SHN strict +5.0 [+1.0, +9.2]** @1, +4.8 [−2.0, +11.3] @4 vs @8 (D108; Reg. 3.1s–3.1ss4) | hier. **[−5.9, +2.0]**; hier. [−4.2, +2.2]; page [−8.3, −0.7] | **PH**, X, HO, AUTO, V-DEC | not pre-registered; conditional on validity (composition of the valid set changes); the SHN rise is on a metric that 95–99% of valid outputs pass | "for the two Evaluator-based operators, no improvement in effectiveness given validity was detected (−1.9 pp, 95% CI −5.9 to +2.0; the interval includes small gains and losses)"; never "no effect" or "equivalent"; report the SHN contrary evidence |
| 3.2 | The training evaluator disagrees with the held-out evaluator | RL-P4a `operator_diagnostics.json` (V-JSON) | all candidates | partial: training evaluator effect 47–55% vs held-out 25–30%, κ 0.46–0.50; conflict κ −0.04 to +0.02 | none | report-only (not PR), X, HO | two evaluators only | "for conflict evidence the training evaluator's effect was unrelated to the held-out evaluator's (κ ≈ 0)" |
| 3.3 | Reference evaluators fail a pre-registered reliability bar | RL-P4R; `reports/rl_p4r/diagnostics.json`, `selection.json` | calibration: conflict 507 items / 75 pages, partial 461 / 75 | κ(Kimi, MiniMax): conflict **0.272**, partial 0.3995 (gate ≥ 0.40) | [0.141, 0.398]; [0.219, 0.587] | **PR, C → G-P4R-1 FAIL**, DEV (training rollouts), AUTO | the reference panel shares a family with a held-out judge (Mistral) | "a pre-registered reliability gate failed" |
| 3.4 | Three-evaluator agreement is low for conflict, moderate for partial | RL-P4R2 `panel_calib.json` → `fleiss_binary` | calibration set | conflict Fleiss κ 0.124 (C1) – 0.222 (C5); partial 0.483 | [0.019, 0.220]; [0.098, 0.338]; [0.315, 0.632] | X, DEV, AUTO | matcher v2 developed on the same replies | — |
| 3.5 | Passage order, not content, drives many conflict reads | RL-P4R4 `learnability_calib.json` | calibration set | 38.5% of reads flip with order; only 0.63% of disagreements are content splits (RL-P4R2) | none | X, DEV | — | "order sensitivity" |
| 3.6 | Effect rankings transfer poorly across evaluators | RL-P4R4 `learnability_*.json` → variance decomposition, `leave_one_reader_out_selection` | calibration / validation | rank-relevant shared share 0.448 / 0.408; training evaluator transferable selection gain +1.1 [−0.6, 2.8] (contains), +0.01 [−1.1, 0.95] (misled) | as shown | X, DEV | — | — |
| 3.7 | Training-reward selection for conflict is no better than chance | RL-P4R / RL-P4R3 | calibration / validation | R0 best-of-group effect 0.55 vs random 0.604 (calibration); AUC vs panel 0.42 [0.25, 0.60] (calibration), 0.58 [0.42, 0.71] (validation) | as shown | PR (RL-P4R), X (RL-P4R3), DEV | **not** below chance: the CI includes 0.5 and validation points the other way | "no better than chance" |
| 3.8 | Contrary: partial and SHN effects do improve somewhat | 1.5, 1.6; RL-P4R4 partial transferable gain (calibration +1.9 to +3.8) | — | partial VE +5.6; SHN strict +7.35 | as in 1.5 / 1.6 | PR secondary | — | state as a qualification of the claim |

## Claim 4 — Improving automatic answer matching alone does not resolve effectiveness reward learnability

| # | Proposed claim | Experiment / artifact | Data, n | Metric, effect | CI | Status | Limitations | Recommended wording |
|---|---|---|---|---|---|---|---|---|
| 4.1 | The conflict target hardly depends on the matcher | RL-P4R8 `analysis.json` → `DEV.<op>.matcher_dependence` | DEV 160 groups per operator | conflict κ(effective) v2\|registered 0.892, v2\|v4 0.965; **partial v2\|v4 0.741** (mean target 0.212 → 0.143) | none | X, DEV, AUTO | — | "matcher choice barely affects the conflict target but moves the partial one" |
| 4.2 | Matcher revisions change reads, not agreement | RL-P4R2 `matcher_audit_summary.json`; RL-P4R5 `ablation.json` | calibration / validation | v2 changes 7.8% of conflict reads, partial κ 0.483 → 0.483; v3 effect arm +0.086 [0.029, 0.150] on calibration (v3 target), +0.006 (registered), +0.003 on validation | as shown | X, DEV; v3 in-sample; the RL-P4R5 protocol was committed 6 min before its results | in-sample development | "did not replicate" |
| 4.3 | A pre-registered confirmation of reward R1 (v2 target) | RL-P4R7; `reports/rl_p4r7/validation.json` → `reward.<op>.arms.R1-E0` | confirmation set: **106 conflict groups / 94 pages; 44 partial / 42 pages** | Δconcordance conflict **−0.001**; partial **+0.219**; best-of-N +0.003 / +0.023 | [−0.074, +0.071]; [−0.022, +0.437]; [−0.017, +0.024] / [−0.019, +0.071] | **PR, C**, HO (fresh pages), AUTO targets | the partial n is small; the confirmation set is now consumed | conflict: "no ranking or selection gain; CI excludes gains above 0.07". Partial: "inconclusive" |
| 4.4 | Matcher v4 was not validated | RL-P4R7 `validation.json` → `matcher` (Reg. 4.4) | 154 replies, 60 random per operator | v4 **agreement with AI-assisted reference labels**: partial 0.817 [0.701, 0.894], conflict 1.000 [0.940, 1] | Wilson | PR, but labels **AI** → criteria not met by rule | no independent human labels; deterministic string checks are not semantic validation | "agreement with AI-assisted, author-accepted reference labels was 0.82 for partial evidence"; never "accuracy" |
| 4.5 | Effect estimates for partial evidence depend on the matcher | RL-P4R8 `best_of_n.v4.8` vs `v2.8`; RL-P4R9 v4 target | DEV; stage 1 | R1 partial gain +0.035 (v2) vs +0.013 (v4); A4 ΔXR2 +0.059 (v2) vs +0.017 (v4) | [+0.014, +0.058] vs [−0.009, +0.033]; [Bonf 0.020, 0.103] vs [−0.008, +0.042] | X / PR (RL-P4R9 v4 is exploratory) | neither target is human-validated | "partial effect estimates are sensitive to the unvalidated under-specified boundary" |

## Claim 5 — Candidate diversity and behavioural reproducibility constrain the effectiveness-learning opportunity

| # | Proposed claim | Experiment / artifact | Data, n | Metric, effect | CI | Status | Limitations | Recommended wording |
|---|---|---|---|---|---|---|---|---|
| 5.1 | In-sample oracle headroom mostly does not transfer | RL-P4R8 `DEV.<op>.best_of_n.v2.8.<selector>.strict_rate_vs_random_vb(_ci)` | DEV 160 + 160 groups, N = 8 | conflict PO oracle **+0.117** vs held-out XR2 **+0.021**; partial +0.078 vs +0.039 | [0.098, 0.136] vs [0.003, 0.042]; [0.054, 0.103] vs [0.019, 0.061] | **PH** baseline (random valid pick) and PH held-out selectors; X, DEV | the oracle is an upper bound by construction (same panel defines and scores it) | "of the same-panel headroom, roughly 80–85% (conflict) did not survive held-out selection" |
| 5.2 | Partial candidates are near-copies | RL-P4R8 `strategy.diversity_per_group` | DEV | distinct valid passages per 8: conflict 4.49, **partial 2.44**; strategy effective number 1.16 / 1.48 | none | PR descriptive, X, DEV | heuristic strategy labels | — |
| 5.3 | Partial strategy associates with evaluator behaviour; conflict strategy does not | RL-P4R8 `strategy.eta2_*` | DEV | partial η² 0.490 vs null 0.177; conflict 0.024 vs 0.030 | [0.333, 0.637]; [0.011, 0.041] | PH null, X, DEV | association, not causation; labels heuristic | "associated with", not "causes" |
| 5.4 | Effect variance is mostly between questions | RL-P4R3 `rewards_*.json` | calibration / validation | between-question share: conflict 78% / 64%, partial 87% / 87% | none | X, DEV | — | — |
| 5.5 | GRPO did not reduce diversity on one measure but increased similarity on another | RL-P4R4 `diversity.json`; RL-P3b / RL-P4a `diversity_candidates` | replication set | identical-pair share no change; char-5 Jaccard +0.05 to +0.07 | — | X | the two measures conflict | report both |
| 5.6 | A controlled diversity intervention was inconclusive | RL-P4R9; `reports/rl_p4r9/stage1_analysis.json` (V-JSON; means recomputed) | stage 1: 160 DEV partial questions / 149 pages, 8 candidates per arm; stage 2 (72 prompts / 60 pages) **sealed, not evaluated** | ΔXR2 v2: A1 +0.029, A3 +0.035, **A4 +0.059**; A4 v4 +0.017; A4 uniform +0.098 | A4 Bonferroni **[0.020, 0.103]**; A4 v4 [−0.008, +0.042] | **PR, C design, stage 1 failed G1–G4 → inconclusive**; DEV questions; base generator (no RL); AUTO | A4 failed the manipulation check (median 5 of 8 vs A0's 6); paired SD 0.19–0.22 vs ≈ 0.16 assumed; no human gate reached | see the wording box below |

**Required wording for 5.6 (RL-P4R9):**
- "Stage 1 did not pass the pre-registered combined gates; under the frozen rules the outcome is inconclusive."
- "Arm A4 showed a held-out selection gain of +0.059 (Bonferroni-adjusted 95% CI 0.020 to 0.103) but failed the
  pre-registered strategy-manipulation check; the gain therefore cannot be attributed to the designed strategy."
- "Under the exploratory v4 answer-matching target the gain was +0.017."
- "Observed variance exceeded the power assumptions; stage 2 remains sealed, and no human annotation or GRPO pilot was
  performed."
- "This is not evidence that targeted generation cannot help."

---

## Required distinctions

### Pre-registered vs post hoc

| Pre-registered (protocol before data) | Post hoc |
|---|---|
| P2 Gate 2 (bandit), RL-P3a gate, RL-P3b H2, RL-P4a G-P4a, RL-P4R G-P4R-1, RL-P4R7 matcher and reward criteria, RL-P4R8 H1–H4 and the decision table, RL-P4R9 G1–G5 and the interpretation rule | validity / effect decompositions (Claims 1.3, 3.1), RL-P3a best-of-N exploration (later confirmed in RL-P3b), RL-P4R8 random-valid baseline, XR2 and order-split selectors, η² null, RL-P4R diagnostics, RL-P4R4 audit rules (committed with the results), RL-P4R5 (protocol 6 min before the results), RL-P4R7 exploratory v4 targets |

### Development vs held-out evaluation

- **Held-out:**
  - RL-P3b / RL-P4a replication set (115 fresh pages; never trained on or used for selection);
  - RL-P4R7 confirmation set (now consumed);
  - RL-P4R9 stage 2 (sealed).
- **Development:**
  - RL-P3a dev_eval;
  - RL-P4R calibration and validation sets (both from RL-P4a training rollouts);
  - DEV = calibration ∪ validation;
  - RL-P4R9 stage 1 questions.
- The sealed test sets (`test_in`, `test_x`; RL-P4e) were never built, so **no result is a final test-set
  result**.

### AI-assisted vs independent human annotation

- **There are no independent human labels anywhere in Paper 3.**
  - RL-P4R6 (80 rows) and RL-P4R7 (154 rows) are AI-drafted and author-accepted.
  - The 19 RL-P4R4 case notes are author-written, non-blind and qualitative.
  - The prepared sheets of P2, RL-P4R2 and RL-P4R3 were never filled.
- Every "accuracy" of a matcher means agreement with AI-assisted labels.

### Same-panel oracle vs held-out selection

- **Panel oracle (PO / SR):**
  - picks and scores with the same evaluators;
  - an upper bound with in-sample noise;
  - never report it as an achievable gain.
- **Held-out selection (XR, XR2, order splits):** picks with some evaluators or orders and scores with the
  disjoint rest.
- **Achievable selection:** R0, R1 and the training evaluator.

### Statistical inconclusiveness vs evidence of no meaningful improvement

| Result | Classification |
|---|---|
| RL-P4R7 conflict R1 (Δconcordance −0.001, CI ±0.07; best-of-N CI ±0.02) | **evidence of no meaningful improvement**, at the width of that CI |
| RL-P3a gate 2 (−3.6 [−8.1, +0.8]) | no evidence of a gain; CI too wide to rule out +0.8 |
| RL-P4R7 partial R1 (+0.219 [−0.022, +0.437]) | **inconclusive** (underpowered; about 146 groups needed) |
| RL-P4R9 | **inconclusive** (the manipulation failed; stage 2 sealed) |
| P2 within-task complementarity | **inconclusive** (wide CIs) |
