# Paper 3 — Limitations and negative findings

**D110:** the draft's Limitations, Threats to Validity and Ethical Considerations sections are in `paper/sections/`;
the consolidated list of remaining limitations is in
[PAPER3_SUBMISSION_READINESS.md](PAPER3_SUBMISSION_READINESS.md) §3.

The basis for the manuscript's limitations section (short form) and its appendix (full form). Evidence references:
[PAPER3_CLAIM_EVIDENCE_MATRIX.md](PAPER3_CLAIM_EVIDENCE_MATRIX.md).

## 1. Scope and external validity

- **One generator:** Qwen2.5-7B-Instruct with LoRA. No result is claimed for other model sizes or families.
- **One corpus and domain:** English Wikipedia pages from Paper 1.
  - The replication set covers only three page categories: person, historical event, location.
  - The cross-domain set (`test_x`) was never built.
- **Three operators:** conflicting evidence, partial evidence, semantic hard negatives. Other failure types
  (outdated information, multi-hop breaks) were not studied.
- **No sealed test.** The sealed test sets (`test_in`, `test_x`; RL-P4e, with $18 protected) were never built or
  run. Every result is from development data or a reused held-out replication set.
- **Evaluators:**
  - Effectiveness is measured with specific LLM evaluators: training gemma-3-4b; held-out Llama 3.3 70B; panel Kimi
    K2.5, MiniMax M2.5, Mistral Large 3.
  - Mistral Large 3 was also a held-out validity judge, so the panel is not fully family-independent.
  - Results may not hold for other evaluators or for RAG systems with retrieval in the loop.

## 2. Labels and measurement

- **No independent human annotation exists in Paper 3.**
  - Validity comes from LLM judges plus deterministic checks.
  - Effectiveness comes from LLM evaluators plus string-based answer matchers.
  - The matcher "validation" labels (RL-P4R6: 80; RL-P4R7: 154) were AI-drafted and author-accepted.
  - The planned independent human gates (P2 audit, RL-P4R2 / R3 sheets, RL-P4R9 G5) were never filled or never
    reached.
- **Judge reliability is limited.** In P2 calibration against Paper 1's human labels, the two judges passed 5 of 7
  human-flagged subtle problems, even though they agreed with each other at κ 0.96.
- **Unvalidated matchers.**
  - v2 was developed on the replies it scores.
  - v3 and v4 were developed on the 19 author case notes and the RL-P4R6 rows.
  - v4 was not validated (partial agreement 0.817 with AI-assisted labels).
  - Partial effect estimates differ between matchers (κ v2|v4 0.74).
- **Order and position effects.** Conflict reads flip with passage order in about 39% of cases. The preferred
  position differs between evaluators.
- **Nondeterminism.** Bedrock outputs are not deterministic at temperature 0. RL-P3b's held-out cache had 32
  conflicting keys, which the RL-P4a re-analysis corrected (D073).
- **Lenient SHN metric.** The primary SHN effect is passed by 95–99% of valid outputs, so SHN VE ≈ SHN validity. Use
  the strict secondary metric for SHN effectiveness.
- **Measurement bias from automatic evaluation (manuscript wording, D107):**
  - **Reference labels.** Matcher figures are *agreement with AI-assisted reference labels*, never "accuracy".
    Those labels were drafted by an LLM and accepted by the author, so they can share the matcher's or the
    evaluators' blind spots.
  - **Deterministic vs semantic checks.** Deterministic checks (format, answer-string presence, edit budget) are
    exact but shallow. Semantic validity (does a passage really assert a wrong alternate, or really remove
    support) rests on LLM judges.
  - **Possible direction of the bias:**
    - GRPO was rewarded by two LLM judges and evaluated by two others. A gain in judge-assessed validity may
      partly be a gain in what LLM judges accept.
    - Effectiveness estimates for partial evidence move with the matcher's definition of "under-specified".
    - **D108:** the validity gain sits in the format and deterministic-rule stages (+8.9 and +11.1 of +19.9 pp);
      the held-out judges' acceptance of rule-passing outputs did not change. The rules (length ranges, lexical
      topic overlap, kept-text ratio) are heuristic proxies. If they reject outputs humans would accept, part of the
      validity gain is a gain in satisfying heuristics.
  - **Proposed check (design approved for preparation, D108; execution not approved):** an independent human
    annotation study with pre-registered acceptance criteria, sampling every automatic validity stratum,
    [PAPER3_HUMAN_ANNOTATION_PROPOSAL.md](PAPER3_HUMAN_ANNOTATION_PROPOSAL.md).

## 3. Statistical limitations

- **Seeds and adapters.** Three seeds (RL-P4a) give a crude seed-variance estimate. RL-P3b used one adapter, whose
  RL-P3a gate failed.
- **Relative gain.** The "≥ 10% relative" improvement is a point estimate only; the CI lower bound is 8.9%.
- **Post-hoc decompositions.**
  - The validity and effect-given-valid splits are post hoc and conditional on validity: the valid set changes
    composition when validity rises.
  - Since D107 they are committed (`reports/paper3/decomposition.json`) with the hierarchical CIs of the primary
    analysis.
- **Development data and post-hoc baselines.**
  - Many learnability analyses use DEV, i.e. the calibration and validation sets, both inspected repeatedly.
  - Several baselines and selectors are post hoc: the random-valid baseline, XR2, the order splits.
- **Pre-registration timing.**
  - RL-P4R5's protocol was committed 6 minutes before its results.
  - RL-P4R4's audit rules were committed together with the results.
  - Neither can be shown from git to be pre-registered.
- **Underpowered tests.**
  - RL-P4R7 partial (44 groups; about 146 would be needed for the observed effect).
  - RL-P4R9: joint power about 0.43 at a true +0.05. The realised paired SD was 0.19–0.22, against about 0.16
    implied.
  - P2 within-task complementarity (wide CIs).
- **Near-threshold safety values.** RL-P4a had a maximum 10-step KL of 0.436 (limit 0.5) and s33 leakage +4.6 pp
  (limit +5).
- **Interpreter dependence.**
  - Python 3.12 changed builtin float `sum()` to compensated summation. Some committed analyses are therefore
    byte-reproducible only under the Python version that produced them:
    - RL-P4R4 / RL-P4R5 / RL-P4R8 reports: Python 3.11;
    - RL-P4R9 per-question file: Python 3.12.
  - Rounded values are unaffected.
  - The D107 manuscript scripts (`paper3_*.py`) use `math.fsum` and numpy, and rebuild byte-identically under both
    3.11 and 3.12 (numpy 2.4.6).

## 4. Negative and inconclusive findings (to be reported, not hidden)

| Finding | Phase | Type |
|---|---|---|
| Bandit routing over frozen generators not justified (Gate 2: +5.1% valid / $ [−12.9, +12.9] < +10%) | P2 | PR negative / inconclusive |
| 30-step GRPO pilot: held-out validity +3.3 pp [−1.25, +7.92], reward flat | RL-P2 | X, inconclusive |
| GRPO vs best-of-8: −3.6 pp [−8.1, +0.8] → **NO-GO** | RL-P3a | PR negative |
| Prompt optimisation (GEPA-style) did not transfer: −2.0 pp [−5.6, +1.6] | RL-P3a | PR secondary |
| A single GRPO sample is below the original best-of-8 (−4.7 pp) | RL-P3b, RL-P4a | PR secondary |
| Effect per valid output not improved (−1.9 pp [−5.5, +1.6]) | RL-P4a | PH |
| Reference evaluators failed the reliability gate (conflict κ 0.27) → **G-P4R-1 FAIL** | RL-P4R | PR negative |
| A stronger evaluator's partial selection gain on calibration (+7.5 pp) did not replicate on validation (−1.3 pp) | RL-P4R | PR / X |
| Matcher v3 effect gain did not replicate | RL-P4R5 | X negative |
| Reward R1: no conflict ranking or selection gain (evidence of no meaningful improvement); partial inconclusive; matcher v4 not validated | RL-P4R7 | PR |
| No frozen decision row applied; the candidate-generation recommendation was a post-hoc reading | RL-P4R8 | PR / PH |
| Controlled generation, stage 1: no arm passed G1–G4 → **inconclusive**; A4 failed the manipulation check; stage 2 sealed | RL-P4R9 | PR inconclusive |

## 5. Threats to validity specific to RL-P4R9

- **Prompting, not RL.** The arms use the base generator with prompting, so the experiment tests candidate generation,
  not GRPO.
- **Development questions.** Stage 1 used development questions (new candidates). Stage 2, the only held-out
  confirmation, is sealed and was not evaluated.
- **G1 calibration weakness.** A0's median target-strategy count (6 of 8) already met A4's absolute threshold.
  - Recorded, not corrected after the fact.
  - The strategy labels are heuristic, and `distractor_retained` fires broadly.
- **Matcher-dependent primary.** The primary target is matcher v2. Under v4, A4's gain drops to +0.017. Neither
  matcher is human-validated.
- **Execution deviations:**
  - one generation restart, with no data from the killed start;
  - a separate CPU scoring environment with pinned libraries;
  - the token cap counted the whole phase;
  - read-cache reuse for duplicate candidates.

  None changed the data or the analysis.

## 6. Reproducibility and record-keeping issues found during consolidation

Documents and artifacts disagree in these places; the manuscript must use the artifact values.

**Status (D107):**
- The factual disagreements are corrected in place, with visible notes:
  [PAPER3_DOC_CORRECTIONS.md](PAPER3_DOC_CORRECTIONS.md).
- The definitional items (hacking proxy, strict SHN metric, diversity measures, RL-P3b vs RL-P4a numbers) are
  manuscript wording rules.
- The doc-only items (RL-P3a gate 5, RL-P2 VE) stay out of the manuscript.

| Statement | Correct value |
|---|---|
| RL-P4R2 "effect ≤ 2.8% for every measure" | MiniMax alone reaches 3.98% |
| `matcher_audit.csv` described as 137 reads | the file has 110 rows |
| "Separate objectives 34–55%" | conflict only; partial 19–30% |
| "Best-of-8 ≤ random" | conflict only |
| "R0 below chance" | no better than chance |
| RL-P4R4 "prior knowledge does not explain resistance" | calibration only; validation contradicts it |
| RL-P1 "cascade saves 0–4%" | up to 7.7% |
| RL-P3a gate 5 | doc-only |
| RL-P2 VE change | no CI |
| RL-P3b vs RL-P4a "original" numbers | differ (D073) |
| Hacking proxy | two definitions |
| Strict SHN metric | two definitions |
| Diversity | measures conflict |
| Candidate-diversity partial base strategy number | 1.05 in the doc vs 1.026 in the JSON |
| Evaluator-panel module docstring | says "Claude Sonnet 5.5"; the panel used Mistral Large 3 |

## 7. Remaining limitations and unresolved evidence gaps (after D107; updated D108, D109)

| Gap | Effect on the claims | What would close it | Status |
|---|---|---|---|
| No independent human labels | the automated-validity gain cannot be called a semantic-validity gain; F3 effectiveness is matcher- and Evaluator-defined | validity-first human study (D109; recommended option: validity-only, 606 items, ≈ 38 person-hours) | protocol ready; execution needs approval |
| Validity gain located in heuristic rule stages (D108) | the human-meaningful size of the validity gain is unknown | human study, stratum DR (rule-rejected outputs) | in the study design |
| Held-out Evaluator (Llama 3.3 70B) replies stored only as scores | humans cannot check the RL-P4a held-out effectiveness labels directly; the matcher check uses panel replies | a paid re-read (not proposed) | stated |
| No sealed test set (`test_in`, `test_x` never built) | every result is development or reused held-out data | RL-P4e ($18 protected) | not planned; closed with effectiveness RL |
| One generator, one corpus, three operators | no generalization claim | other generators or domains | out of scope |
| Partial-evidence effectiveness is matcher-dependent and underpowered | F4 partial is inconclusive, not negative | a human-validated partial matcher and ≈ 146 confirmation groups | not planned |
| RL-P4R9 manipulation failed; stage 2 sealed | the causal question about controlled generation stays open | a design whose manipulation passes, then stage 2 | closed (D104); stage 2 stays sealed |
| Decompositions are post hoc and conditional on validity | F1 attribution and F3 "flat effectiveness" are descriptive | a pre-registered decomposition in a new study | stated as post hoc |
| Reward-signal shares are specific to R0 (and R1 on DEV) | F2 must not be generalized | — | scoped in the text |
| Literature coverage (156 verified works; 17 read in full; one-hop citation graph from six seeds) | novelty limited to "to our knowledge" for N1–N3; the stage pattern (N2) is implicit in Thorne et al. | re-run forward searches before submission; read the excluded Zenodo item | full text and citation graph done (D109) |
| Evaluator panel shares a family with a held-out judge (Mistral) | the panel is not fully independent of validity judging | — | stated |
| Byte-reproducibility of older reports depends on the Python version | numbers unaffected; byte checks need the recorded interpreter | — | recorded (§3) |
