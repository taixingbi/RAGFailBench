# Paper 3 — Simulated peer review of the D110 manuscript (D111)

## Read this first: what this review is and is not

- These are **simulated** reviews. Four separate AI agents each read the D110 manuscript cold, with read-only access
  to the repository. Each had a narrow brief: (A) novelty and significance; (B) methodology and statistics; (C) RAG
  and RL; (D) presentation and reproducibility. None saw the others' reports or this author's own assessment.
- They are **not independent peer review.** The agents share a model family with the author of the draft. Their
  blind spots are correlated, and agreement among them is not independent confirmation. Where they agree, read it
  as "several readings found the same thing", not as validation.
- Every factual claim a reviewer made about the manuscript, code or artifacts that is used in the consolidated
  objections was **re-checked directly** (column "Verified"). Claims that were not re-checked are marked
  "not verified" and are not used as established.
- Recommendations as given:

  | Reviewer | Recommendation | Confidence |
  |---|---|---|
  | A | weak reject at a main venue; weak accept at a Findings track or workshop | 4/5 |
  | B | major revision | high |
  | C | major revision | moderate–high |
  | D | major revision | moderate–high |

The consolidated, de-duplicated issue list is [PAPER3_REVIEWER_OBJECTIONS.md](PAPER3_REVIEWER_OBJECTIONS.md). The
claim-by-claim analysis is [PAPER3_CLAIM_STRESS_TEST.md](PAPER3_CLAIM_STRESS_TEST.md), and the proposed response is
[PAPER3_REVISION_PLAN.md](PAPER3_REVISION_PLAN.md).

---

## Reviewer A — Novelty and significance

**Summary.** The reporting is careful and honest, but the originality is narrow. Decomposition 1 is a standard
two-factor rate decomposition. Thorne et al. (2024) already report the validity rate next to accuracy on valid items,
and their small human evaluation (n = 50) found unchanged answerability, which the paper omits. The learnability
analysis applies existing diagnostics (CONCUR, DARA, MO-GRPO), and its outcome is largely fixed by the reward
constants. The conflicting-evidence null is hard to read, because the held-out label is barely related to the
training label. The actionable guidance is generic.

**Strengths:**
- the training/held-out separation of judges, Evaluator and retrievers;
- the best-of-N baseline;
- the seed and page bootstrap;
- a gate ledger that keeps the failed gates;
- disciplined wording;
- SHN contrary evidence reported.

**Main issues:**

| # | Severity | Issue | Verified |
|---|---|---|---|
| A1 | Major | E\|V part confounded by selection into validity; asks for a paired (both-valid) analysis or trimming bounds | design point (correct) |
| A2 | Major | Decomposition 1 is an accounting identity (Kitagawa / Das Gupta); C1 scoped to avoid Thorne et al. | reasoning; Thorne's side-by-side reporting confirmed in the notes |
| A3 | Major | Thorne et al.'s human evaluation (Full answerability 0.52 vs 0.52, n = 50) omitted; "sits in their rule-based critics" is too strong (pie-chart reading) | **yes**: `PAPER3_LITERATURE_FULLTEXT_D109.md` (Thorne section) |
| A4 | Major | Learnability share is anticipated by prior analyses and largely set by the reward constants; Yin 2026 gating law uncited | reward constants yes; Yin 2026 is in the pool (`yin2026decoupling`, abstract-level only) |
| A5 | Major | SHN has the smallest effect share but the only detected effect gain, which contradicts the learnability explanation | **yes** (0.26%; +5.0 strict) |
| A6 | Major | Conflicting-evidence null barely informative (training vs held-out κ ≈ 0; AUC 0.42) | **yes** (registry 3.2a, 3.7) |
| A7 | Major | Missing prior work flagged in the authors' own notes: AdvGRPO, Yin 2026, MONOLOGUE, "Better Policies, Worse Verifier Audits", PAPO; TAG critique unread | partly: AdvGRPO (`bullwinkel2026learning`) and "Better Policies…" (`cieslak2026better`) are in the pool; the others not checked |
| A8 | Major | Decomposition 2 ordering: the rule stage may absorb judge-detectable failures; the judge stage is near ceiling | design point (correct; judges never see rule-rejected outputs) |
| A9 | Major | No trivial baseline (JSON-constrained decoding plus rule-aware rejection sampling) to price "RL buys compliance" | reasoning |
| A10 | Minor | The two decompositions use different contrasts (best-of-4 vs best-of-8, and one sample) yet are chained in the abstract | **yes** |
| A11 | Minor | Related-work mismatches: ReGENT is a per-instance search, not an amortized generator; the "first four" sentence implies Confundo reports CIs; the SAW description; Rainbow's overfitting comes from an ablation | partly (notes support ReGENT and Confundo) |
| A12 | Minor | Overly broad wording: title; "repairs did not succeed"; ethics "weak at changing an Evaluator's answer" unsupported in the main text | **yes** |
| A13 | Optional | Actionability: either demonstrate one practice or frame §10 as reporting recommendations | — |

---

## Reviewer B — Methodology and statistics

**Summary.** The registered endpoint reproduces and is reported exactly. The post hoc interpretive layer, on which C1
rests, is weaker:
1. Decomposition 1 depends on pooling across operators (a Simpson's-type composition effect).
2. The format and rule stages are the training reward's own instruments.
3. The text wrongly says held-out models were not used in checkpoint selection.
4. The "question-level" sensitivity resamples prompts.
5. The learnability metric does not match GRPO's normalized advantages.

None of this changes the registered outcome.

**Main issues:**

| # | Severity | Issue | Verified |
|---|---|---|---|
| B1 | **Critical** | Pooled ΔE\|V is −1.89 while ΔE\|V is positive in every operator (+4.17 / +0.64 / +2.86). An operator-stratified Shapley split gives validity +4.94 and effectiveness +1.84 at best-of-4 vs best-of-8 (+10.75 / +0.25 at one sample). Reviewer's CIs: +4.94 [2.65, 7.22], +1.84 [−0.43, 4.08] | **point estimates yes**, recomputed from `decomposition.json` per-operator parts (equal weights, 195 prompts each); **CIs not yet re-run** in the registered pipeline |
| B2 | Major | F and D are shared with the reward, so not held out. At the registered contrast the stage split is format +11.55 [8.78, 14.47], rules +1.99 [−1.39, 5.17], judges −0.49 [−1.96, 0.93] | **yes** (`validity_stages.grpo4_vs_base8`) |
| B3 | Major | Factual error: checkpoint selection used held-out VE on dev (held-out judges and held-out Evaluator) | **yes**: `docs/rl/RL_P4_PROTOCOL.md` §4.3; the manuscript (§4 "Separation", §5) says otherwise |
| B4 | Major | The "question-level" sensitivity uses 585 prompt clusters; there are 195 questions, each under 3 operators | **yes** (`questions = {k: k}`; 195 distinct questions) |
| B5 | Major | Reward-variance share ignores per-group normalization; all-valid groups (26.5 / 17.6 / 11.0%) learn only from within-valid variation, where the effect term is about 59% of conflict within-valid variance (1.81 / 3.07) | **yes** for the shares; the 59% is the reviewer's arithmetic on reported values (consistent) |
| B6 | Major | SHN E\|V gain coincides with the +16.9 pp validity gain via the topic-overlap rule (composition); at best-of-4 vs best-of-8, where SHN validity is flat, it is inconclusive | **yes** (numbers) |
| B7 | Major | Multiplicity: at least 8 post hoc E\|V tests; the two significant SHN ones have p_boot ≈ 0.008 one-sided, which does not survive Bonferroni | **yes** (p_boot_le0 0.0083, 0.0081) |
| B8 | Major | No minimum detectable effect; label noise attenuates E\|V differences | reasoning |
| B9 | Minor | Three seeds: the bootstrap has only 10 seed multisets; add a t-based random-effects interval | reasoning |
| B10 | Minor | RL-P3b shares the baseline arm and replication set with RL-P4a, so it is not independent corroboration | **yes** (paired design) |
| B11 | Minor | Judge-stage ceiling; name the property each judge checks | — |
| B12 | Minor | Repairs wording ("did not succeed"; "no meaningful improvement" implies a margin) | **yes** |
| B13 | Minor | Report yield per dollar and per judge call | — |
| B14 | Minor | Annotation power: design effect assumed, not estimated; the sampled GRPO seed(s) should be stated | partly (the protocol pools seeds) |

---

## Reviewer C — RAG and reinforcement learning

**Summary.** The endpoint and decompositions are well executed. The RL-specific conclusions (RQ3–RQ5) are weaker than
written:
- the effect labels are cruder than described, and the text does not match the code;
- the learnability analysis uses raw rather than group-normalized rewards;
- the training Evaluator's effect rose, which suggests a proxy-transfer problem;
- training covered at most one epoch.

**Main issues:**

| # | Severity | Issue | Verified |
|---|---|---|---|
| C1 | Major | The manuscript says a matcher (exact match, token F1, variant) labels replies. For the main results, partial evidence is "effective" unless the reply contains "i don't know" / "i do not know"; conflicting evidence is effective if the reply contains the alternate, even alongside gold | **yes**: `training/reward_bridge.py` `effect()`; the manuscript §4 is wrong for RL-P4a |
| C2 | Major | Reward-signal share ignores `scale_rewards: group` | **yes** (config; same as B5) |
| C3 | Major | The training-Evaluator effect rose (conflicting 36.6 → 39–40%; partial 47.1 → 49–55%) while the held-out one stayed flat. This is an Evaluator-strength proxy mismatch, already documented in the RL-P4a report | **yes**: `RL_P4A_REPORT.md` operator table (no CIs there) |
| C4 | Major | Training exposure: 200 steps × 4 prompts = 800 of 1,647 training prompts (< 1 epoch); RL-P4b (step scaling) not run | **yes** (1,647 lines) |
| C5 | Major | Separation is model-level, not instrument-level: the same Evaluator system prompt, matcher rule and hash-fixed conflict order, and the same judge prompts; Mistral Large 3 is both a held-out judge and a panel Evaluator | partly: hash-fixed order **yes** (`reward_bridge.py`); judge prompts not re-checked |
| C6 | Major | Strict parser (a whole-string JSON object only); the format gain may partly be learning the parser's convention; asks for a lenient re-parse and a count of truncations | **yes**: `rewards.parse_completion` |
| C7 | Major | SHN "effectiveness" is retrieval displacement of gold in a pool of 51; the topic-overlap rule mechanically helps lexical and SPLADE scores; asks for the strict metric without SPLADE | partly (definition yes) |
| C8 | Minor | "Reverse of GDPO": for SHN, validity is the harder objective; quote GDPO verbatim | reasoning (SHN lenient E\|V 95.5% vs validity 42%: correct) |
| C9 | Minor | Missing GRPO details: loss_type dapo, ε 0.2, group scaling, truncation masking, LoRA dropout, reward masking on service failure; evaluation decoding temperature 0.7 / top-p 0.95 vs training 1.0; type term = minimum judge confidence; diversity includes an archive; penalty effectively ≤ 0.1 | partly: config and `generate_eval.py` decoding **yes** |
| C10 | Minor | κ ≈ 0 makes the held-out conflict result non-diagnostic of learnability | **yes** |
| C11 | Minor | Put the generalization scope ("one 7B policy, ≤ 1 epoch, one reward") in the abstract | — |
| C12 | Optional | Multiplicity for per-operator shares | — |

---

## Reviewer D — Presentation and reproducibility

**Summary.** Claim-level provenance is strong. The weak points are communication and external reproducibility:
- a dense abstract;
- internal phase and gate jargon;
- small figure text;
- no prompts, model versions, decoding settings or data source in the paper;
- no externally verifiable pre-registration;
- one inaccurate citation;
- anonymization leaks;
- an overlap between the D1 and D2 decision rules in Appendix J.

**Main issues:**

| # | Severity | Issue | Verified |
|---|---|---|---|
| D1 | Major | Appendix J: D1 and D2 can both hold (for example, CI [1.0, 5.0]); the prepared sentences then contradict | **yes** for the manuscript; the protocol §7 already gives a precedence rule that the manuscript omits |
| D2 | Major | Not reproducible from the paper: prompts, decoding, model versions and dates, reward-term definitions, matchers, data source, retriever checkpoints, the seven Evaluators, availability statement | **yes** |
| D3 | Major | Pre-registration not externally verifiable (repository commits only) | **yes** |
| D4 | Major | Abstract "repairs did not succeed"; the ethics statement omits that the one gain found is retrieval rank (the capability relevant to poisoning), has no release plan, and does not mention an IRB determination | **yes** |
| D5 | Major | Anonymization: the single-author Paper 1 is adopted as "our"; "the author" (singular); repository paths; "Draft for author review" | **yes** |
| D6 | Major | Internal jargon (38 RL-P* occurrences; XR2, G1–G4, A0, A2 missing, "registered matcher") | **yes** |
| D7 | Major | Figures: tick labels about 5–6 pt and footers about 4 pt at print size | reviewer's render (not re-measured) |
| D8 | Minor | Figure-specific: Figure 6(b) mixes quantities; "rank variance shared" undefined in the text; the RL-P4R9 figure is never referenced; A0's median of 6 not in the text | partly: the unreferenced figure **yes** |
| D9 | Minor | Tables: column meaning, mixed units, Table 4 shares do not sum to 1 (remainder unexplained) | — |
| D10 | Minor | Terminology drift (evaluator / Evaluator, post-hoc / post hoc, three names for E\|V); "learnability" overclaims | — |
| D11 | Minor | Longpre et al. 2021 cited among LM-generated benchmarks; it is rule-based substitution | **yes** (matrix row) |
| D12 | Minor | Abstract: seven intervals, no base rates, the 4-vs-8 contrast unexplained | — |
| D13 | Minor | Scope statement repeated six times; no RQ → answer table | — |
| D14 | Minor | The audit does not cover numbers drawn inside figures or the hand-set Table 5 strings | partly (Table 5 numbers are macro-audited; figure-internal text is not) |
| D15 | Optional | Venue-dependent restructuring; Appendix G is empty | — |
