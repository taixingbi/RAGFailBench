# Paper 3 — Stress test of the central claims (D111)

**Method.**
- One section per major claim in the D110 manuscript.
- Each section lists the supporting evidence, contradictory evidence, alternative explanations, statistical
  limitations, likely objections, recommended wording, and whether independent human validation is needed.
- Numbers come from the claim registry or the committed artifacts. "New" marks numbers checked in D111 that are
  not yet in the registry; they must be added before they appear in the manuscript.
- No pre-registered outcome is reinterpreted.

| # | Claim (short) | Verdict after stress test |
|---|---|---|
| S1 | The registered yield gain (+6.8 pp, G-P4a) | **holds** as registered |
| S2 | The yield gain is an automated-validity gain (Decomposition 1) | **holds qualitatively; the headline numbers must change** (O1) |
| S3 | The automated-validity gain is format and rule compliance (Decomposition 2) | **holds at one sample; at the registered contrast it is mostly format** (O5) |
| S4 | Held-out judge acceptance of rule-passing outputs is unchanged | **holds as stated; cannot be read as "no semantic gain"** |
| S5 | Automated validity ≠ semantic validity; semantic gain untested | **holds**; human annotation needed |
| S6 | No reproducible E\|V improvement for the two Evaluator-based operators | **holds as a non-detection, and is weaker than written** (O3, O6, O7) |
| S7 | SHN contrary evidence (strict +5.0 at one sample) | **needs qualification** (O8, O9) |
| S8 | Under R0, advantages carry almost no effect information (RQ4) | **not established as written** (O2); reword pending re-analysis |
| S9 | Evaluator-based effectiveness labels are weakly reproducible | **holds** (automatic labels) |
| S10 | Selection gains largely fail to transfer | **holds** (development data, in-sample oracle) |
| S11 | RL-P4R7: no meaningful improvement (conflict), inconclusive (partial) | **holds**; wording of "no meaningful" to be tightened |
| S12 | RL-P4R9: inconclusive | **holds**; frozen outcome unchanged |

---

## S1. The registered yield gain

- **Support:**
  - +6.78 pp [3.61, 9.95] (registry 1.1), with every seed passing on its own (1.1c–e);
  - strict secondary +7.35 [4.18, 10.42] (1.6);
  - prompt-cluster sensitivity [3.99, 9.66] (I.1).
- **Contradictory evidence:** none against the registered quantity. The relative-gain interval lower bound is 8.9%
  (1.1h).
- **Alternative explanations:**
  - checkpoint selection used held-out VE on dev (O4), so there is small optimism;
  - equal N is not equal cost (M9).
- **Statistical limits:**
  - three seeds;
  - the replication set was reused from RL-P3b, so the two are not independent (M7).
- **Likely objections:**
  - "Where are the held-out models used?" (O4);
  - "The original model's best-of-8 is a strong baseline, yet GRPO@1 is below it" (−4.71; 1.7).
- **Recommended wording:** unchanged, plus a sentence on checkpoint selection.
- **Human validation needed?** No for the registered automated endpoint. Yes for any reading of it as "better
  failure evidence".

## S2. Decomposition 1: the yield gain is an automated-validity gain

- **Support:**
  - pooled split: validity part +8.08 [5.33, 10.87], effectiveness part −1.30 [−3.94, 1.37] (1.3d, 1.3e);
  - validity rises +13.1 at the registered contrast (1.3b).
- **Contradictory evidence:**
  - **O1:** ΔE\|V is positive within every operator (+4.17, +0.64, +2.86; new).
  - The operator-stratified split gives validity +4.94 and effectiveness +1.84 (new; reviewer B's CIs:
    [2.65, 7.22] and [−0.43, 4.08], to be re-run).
  - The pooled negative effectiveness part is a composition effect.
- **Alternative explanations:** E\|V conditions on a post-treatment variable (who is valid); GRPO's marginal valid
  outputs may differ in effectiveness (O10).
- **Statistical limits:**
  - post hoc;
  - the stratified CI for the effectiveness part comes close to excluding zero (reviewer: P(≤ 0) = 0.056), so
    "inconclusive", not "absent".
- **Likely objections:**
  - "Simpson's paradox";
  - "accounting identity" (O12);
  - "Thorne already reports both factors".
- **Recommended wording:** "Within operators, most of the registered gain (about +4.9 of +6.8 pp) is attributable to
  automated validity; the effectiveness-given-validity part is +1.8 pp, and its interval includes zero (to be
  confirmed on the registered bootstrap). Pooled across operators, the split is +8.1 and −1.3 pp, because GRPO
  shifts the valid set toward operators with lower effectiveness."
- **Human validation needed?** Only to say whether the validity part is semantic (S5).

## S3. Decomposition 2: the automated-validity gain is format and rule compliance

- **Support:** at one sample, format +8.86 [6.79, 11.03], rules +11.07 [8.33, 13.68], judges 0.00
  [−1.03, 1.02] (1.10a–c). Per operator: conflict mostly format; partial format and rules; SHN rules (1.10n–q).
- **Contradictory or qualifying evidence:**
  - At the registered contrast the split is format +11.55 [8.78, 14.47], rules +1.99 [−1.39, 5.17], judges −0.49
    [−1.96, 0.93] (new; O5). Best-of-N already filters rule failures through training-side selection.
  - Partial answer leakage did not fall (1.10l–m).
- **Alternative explanations:**
  - the parser is strict, so part of the format gain may be learning the output convention (O16);
  - the rule stage may absorb failures the judges would also catch (A8);
  - the rules are heuristics with unknown error rates.
- **Statistical limits:** post hoc; Shapley splits are order-invariant across factors but not across alternative
  pipeline factorizations.
- **Likely objections:** "F and D are in the reward, so this is the policy optimizing its own instrument" (O5); "a
  JSON-constrained decoder would give the format part for free" (P2).
- **Recommended wording:** "At one sample, the automated-validity gain decomposes into format (+8.9 pp) and
  deterministic-rule compliance (+11.1 pp), both instruments that are also part of the training reward; at the
  registered best-of-4 versus best-of-8 contrast, where selection already filters rule failures, it is mostly
  format (+11.6 pp)."
- **Human validation needed?** Yes, to tell whether rule-rejected outputs are truly invalid (rule false negatives)
  and whether rule passes are truly valid.

## S4. Judge acceptance of rule-passing outputs is unchanged

- **Support:** 0.9203 for both models (1.10d, 1.10e); difference [−1.92, 1.94] (1.10f).
- **Contradictory evidence:** none.
- **Alternative explanations:**
  - a judge ceiling: judges may accept almost everything that passes the rules, so they cannot register semantic
    change (B11, A8);
  - Thorne et al.'s human evaluation also found unchanged answerability (0.52 vs 0.52, n = 50), which is consistent
    but not decisive.
- **Likely objection:** "0.0 pp from judges is read as 'no semantic gain'".
- **Recommended wording:** "Held-out judges accepted 92.0% of rule-passing outputs from both models"; never "judges
  show no semantic improvement".
- **Human validation needed?** Yes: judge false-positive rates (D4 of the protocol).

## S5. Automated validity is not semantic validity

- **Support:** the definitions, and no human labels exist.
- **Contradictory evidence:** none; this is a statement of missing evidence.
- **Recommended wording:** unchanged ("untested").
- **Human validation needed?** **Yes. This is the purpose of the 606-item study.** The primary estimand Δ_F
  already weights operators equally, which matches the stratified view in S2.

## S6. No reproducible E\|V improvement for the Evaluator-based operators

- **Support:** at one sample, conflict −1.46 [−6.32, 3.57], partial +2.20 [−4.94, 9.61] (3.1pc, 3.1pp). The
  intervals include zero in both contrasts (Table 8).
- **Contradictory or qualifying evidence:**
  - At best-of-4 vs best-of-8, the per-operator point estimates are positive (conflict +4.2, partial +0.6; Table 8).
  - The training Evaluator's effect rose (conflict 36.6 → 39–40%, partial 47.1 → 49–55%; RL-P4a report; O6).
- **Alternative explanations:**
  - the labels are crude (partial effect = non-abstention; O3);
  - the held-out conflict label is unrelated to the training label (κ ≈ 0; O7);
  - an Evaluator-strength proxy mismatch (O6);
  - less than one epoch of training (O15).
- **Statistical limits:** no minimum detectable effect is reported; the partial interval is about ±7 pp; label noise
  attenuates any effect; there is multiplicity.
- **Likely objections:**
  - "the null could not have come out otherwise for conflict";
  - "your partial label counts correct closed-book answers as effective".
- **Recommended wording:** "No improvement in effectiveness given validity was detected for the two Evaluator-based
  operators; for conflicting evidence the held-out label is nearly unrelated to the training label, so this result
  cannot separate 'not learned' from 'not measurable'."
- **Human validation needed?** Not for the non-detection itself. Human labeling of Evaluator replies (the deferred
  Task E) would be needed to validate the labels.

## S7. SHN contrary evidence

- **Support:**
  - strict E\|V +4.97 [0.96, 9.19] at one sample (3.1ss);
  - lenient +1.44 [0.26, 2.73] near ceiling (3.1s, 3.1sb);
  - registered strict VE +7.35 (1.6).
- **Contradictory or qualifying evidence:** at best-of-4 vs best-of-8, where SHN validity does not change, the
  strict gain is +4.78 [−2.01, 11.30] (3.1ss4).
- **Alternative explanations:**
  - composition of the valid set through the topic-overlap rule (validity +16.9 pp at one sample);
  - lexical overlap mechanically helps BM25-like and SPLADE scoring (O8).
- **Statistical limits:** p_boot ≈ 0.008 one-sided; not significant after Bonferroni over the E\|V family (O9);
  post hoc.
- **Likely objection:** "this is rule compliance appearing as effectiveness".
- **Recommended wording:** "For semantic hard negatives, displacement of the gold passage in retrieval rose at one
  sample under the strict metric (+5.0 pp [1.0, 9.2], exploratory, not multiplicity-adjusted); it coincides with
  higher lexical topic overlap and was not detected at the registered contrast."
- **Analyses before the wording is final:** the strict metric without SPLADE; E\|V within topic-overlap bins.
- **Human validation needed?** No for retrieval rank. Topical relevance is covered by the validity annotation (V2
  for SHN).

## S8. Reward-signal learnability

- **Support:** pooled validity-tier shares 0.969 / 0.985 / 0.990, effect shares 1.81 / 0.83 / 0.26% (2.1*).
- **Contradictory evidence:**
  - GRPO standardizes advantages per group (O2). In all-valid groups (26.5 / 17.6 / 11.0%), the effect term is a
    large part of the within-valid variation.
  - SHN has the smallest effect share but the only detected effect gain (A5).
- **Alternative explanations:**
  - the share is largely fixed by the reward constants (O13);
  - proxy mismatch (O6).
- **Likely objection:** "you measured raw variance; the optimizer sees normalized advantages".
- **Recommended wording until re-analysis:** "Pooled over groups, the validity tier accounts for 97–99% of raw
  within-group reward variance, which partly reflects the reward's tier spacing; we did not measure the effect
  term's share of the normalized advantages." Drop "advantages carry almost no information".
- **Human validation needed?** No.

## S9. Evaluator-based effect labels are weakly reproducible

- **Support:**
  - reference κ 0.272 (conflict, gate failed) and 0.3995 (partial) (3.3c, 3.3p);
  - order flips 38.5% (3.5);
  - concordance 0.49–0.59 (3.5lo/hi).
- **Qualifying evidence:** partial-evidence agreement is moderate (Fleiss 0.483; training vs held-out 0.48).
- **Alternative explanation:** the matcher, not the Evaluator, could drive part of the disagreement (matcher
  dependence; 4.1*).
- **Recommended wording:** keep "weakly reproducible" for conflict and "moderately" for partial; automatic labels.
- **Human validation needed?** Task E (deferred) would separate Evaluator disagreement from matcher artifacts.

## S10. Selection transfer

- **Support:** oracle +0.117 vs held-out +0.021 (conflict); +0.078 vs +0.039 (partial) (5.1*).
- **Qualifying evidence:** for partial evidence, achievable selectors beat random.
- **Recommended wording:** unchanged; say "development data" and "in-sample upper bound".

## S11. RL-P4R7 (matcher and reward refinement)

- **Support:** conflict −0.001 [−0.074, 0.071]; partial +0.219 [−0.022, 0.437] (4.3c, 4.3p).
- **Objection:** "no meaningful improvement" implies a margin that was never registered (M1).
- **Recommended wording:** "No improvement was detected for conflicting evidence (the interval excludes changes
  larger than ±0.074); the partial-evidence result is inconclusive." R1 was not trained.

## S12. RL-P4R9 (controlled generation)

- **Support:** frozen outcome inconclusive (5.6o); A4 failed G1 (median 5 of 8; 5.6m); stage 2 sealed.
- **Qualifying evidence:**
  - G1 failed on its absolute threshold (median 5 of 8 targeted strategies, rule ≥ 6).
  - The registered difference with A0 passed (+0.39 [0.11, 0.66], `docs/rl/RL_P4R9_RESULTS.md`).
  - Figure A3 says "A0 itself had 6". That string is hard-coded in `scripts/paper3_figures.py` and is **not backed
    by an artifact key**; it must be verified, or removed (M16). [D112: verified. It equals the median of A0's per-question target counts in the committed `reports/rl_p4r9/stage1_per_question.json` (6.0); the figure script now reads it from artifacts, registry R.A3.]
- **Recommended wording:** unchanged ("inconclusive; not evidence that controlled generation cannot help"). Add the
  G1 detail (absolute threshold failed, difference passed). Never cite the A4 ΔXR2 as a gain.
- **Human validation needed?** The RL-P4R9 human gate was never reached and stays closed.
