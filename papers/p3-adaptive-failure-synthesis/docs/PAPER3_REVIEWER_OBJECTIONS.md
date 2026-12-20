# Paper 3 — Consolidated reviewer objections (D111)

Source: the four simulated reviews in [PAPER3_SIMULATED_PEER_REVIEW.md](PAPER3_SIMULATED_PEER_REVIEW.md), merged
and de-duplicated. These are simulated, correlated reviews, not independent peer review.

**Severity:**
- **Critical:** threatens a scientific conclusion as currently stated.
- **Major:** requires substantive revision.
- **Minor:** clarity or presentation.
- **Optional:** venue-dependent.

**Resolution route:**
- **W:** writing.
- **A:** analysis of existing committed artifacts (CPU, $0).
- **H:** independent human annotation.
- **E:** additional experiments (GPU, paid inference or training; not approved).

**Verified:** checked directly against the manuscript, code or artifacts (yes / partly / no).

No objection changes a pre-registered outcome. All of them concern the post hoc interpretation, the text, or the
missing evidence.

## Critical

| ID | Objection | Raised by | Verified | Route | Proposed resolution |
|---|---|---|---|---|---|
| **O1** | **Decomposition 1 depends on pooling across operators.** ΔE\|V is positive in every operator at best-of-4 vs best-of-8 (+4.17, +0.64, +2.86), yet the pooled ΔE\|V is −1.89, because GRPO's validity gain shifts the valid set toward the low-E\|V operators. An operator-stratified (equal-weight) Shapley split gives validity +4.94 and effectiveness +1.84 (pooled: +8.08 and −1.30). At one sample it gives +10.75 and +0.25. The headline "−1.3 pp effectiveness part" and the "validity share 1.19" are composition artifacts | B (A, C related) | point estimates **yes**; CIs from the reviewer only | A + W | Add the stratified split to `paper3_decomposition.py` and the registry, with bootstrap CIs on the registered draws. Report both estimands, explaining that the pooled one describes the benchmark mix. Make the stratified split primary for the "what grows" question. Drop the "share > 1" framing. Expected wording: "most of the gain (about three quarters) is attributable to automated validity within operators; the effectiveness-given-validity part is inconclusive" |
| **O2** | **The reward-signal share does not measure what GRPO learns from.** Training uses `scale_rewards: group`, so each group's advantages are standardized. Pooled raw sums of squares weight groups by raw variance and are dominated by the tier gaps (−1, −0.5, ≥ −0.1). In all-valid groups (26.5 / 17.6 / 11.0% of groups), advantages come only from within-valid variation, where the effect term is a large part (conflict: about 1.81 / 3.07 of the pooled within-valid share). The sentence "group-relative advantages carry almost no information about behavioral effect" is not established | B, C (A related) | **yes** (config, `decomposition.json`) | A + W | Recompute on normalized advantages: mean of per-group effect shares over groups with nonzero variance, split into all-valid and mixed groups, by training step if the rollouts allow. Add a null baseline implied by the reward constants and tier frequencies. Rename RQ4 to "effect-signal share". Withdraw the "almost no information" sentence until the re-analysis is done |

## Major

| ID | Objection | Raised by | Verified | Route | Proposed resolution |
|---|---|---|---|---|---|
| O3 | **Effect labels misdescribed.** For the main results, partial-evidence "effective" means the reply does not contain "I don't know" (closed-book correct answers and paraphrased abstentions count as effective). Conflict "effective" means the reply contains the alternate, even together with gold. §4 wrongly describes an exact-match / F1 matcher | C | **yes** (`reward_bridge.py`) | W (+ A where replies exist) | Describe the R0 rule exactly; rename the partial effect "non-abstention"; state that RL-P4a held-out replies were stored only as scores, so they cannot be re-labelled |
| O4 | **Factual error on checkpoint selection.** The registered rule used held-out VE on dev (held-out judges and held-out Evaluator); the manuscript says no evaluation model was used in checkpoint selection | B | **yes** | W (+ A optional) | Correct §4 and §5; add to Internal validity (5 checkpoints per seed; the selected checkpoint beat the runner-up on dev VE by 0.6–1.1 pp per the RL-P4a report [D112 correction: D111 wrote 0.6–1.7 pp], so the optimism is probably small). Optional sensitivity check if replication outputs exist for non-selected checkpoints (to be checked) |
| O5 | **Format and rule stages are training instruments, and the stage split differs by contrast.** At the registered contrast, Decomposition 2 is format +11.55 [8.78, 14.47], rules +1.99 [−1.39, 5.17], judges −0.49 [−1.96, 0.93]; the one-sample split (+8.9 / +11.1 / 0.0) is what the abstract chains with Decomposition 1 | B, A | **yes** | A (already computed) + W | Report Decomposition 2 at both contrasts; state that F and D are shared with the reward and are not held-out measures; say "at one sample" wherever the rule share is quoted |
| O6 | **Proxy-transfer alternative explanation omitted.** The training Evaluator's effect given validity rose (conflict 36.6% → 39–40%; partial 47.1% → 49–55%) while the held-out one stayed flat; RL-P4a's own report calls this an Evaluator-strength mismatch | C | **yes** (report table; no CIs) | A + W | Add a training-Evaluator column with bootstrap CIs (from the scored files); list proxy mismatch next to signal share and label noise in §10 |
| O7 | **The conflicting-evidence null is not diagnostic.** Training vs held-out Evaluator κ ≈ 0; same-Evaluator order concordance 0.49–0.59; R0 AUC 0.42; no minimum detectable effect is reported | A, B, C | **yes** | A + W | Report the minimum detectable effect per operator; state that for conflicting evidence RQ3 cannot separate "not learned" from "not measurable" |
| O8 | **The SHN contrary result may be a composition or rule side effect.** The strict E\|V gain (+4.97 [0.96, 9.19], p_boot 0.008) appears where validity rose +16.9 pp via the topic-overlap rule; at best-of-4 vs best-of-8 (SHN validity flat) it is +4.78 [−2.01, 11.30]; SPLADE is lexical and part of the strict metric; "effectiveness" means displacing gold in a pool of 51 | A, B, C | **yes** (numbers, definition) | A + W | Re-analyses: the strict metric without SPLADE; E\|V within topic-overlap bins; the effect rate among all rule-passing outputs. Rename it "retrieval displacement of the gold passage"; label it exploratory; qualify or remove it from the abstract |
| O9 | **Multiplicity in the E\|V family** (at least 8 post hoc tests; neither SHN result survives Bonferroni) | B | **yes** | W (+ A) | Label the E\|V family exploratory; report Holm-adjusted results |
| O10 | **Post-treatment selection in E\|V** generally (who is in the valid set) | A, B | design point | A + W | Paired analysis on prompts where both models produce a valid output (at one sample, per candidate index or per prompt); principal-stratification or trimming bounds |
| O11 | **Thorne et al. positioning.** Their human evaluation (Full answerability 0.52 vs 0.52, n = 50) is omitted. The rule-critic attribution rests on an approximate reading of their figures. Their validity judges are outside the reward, so held-out validity judging has precedent outside RAG | A | **yes** | W | Cite the human result as the only prior human evidence on the question; soften to "appears to"; narrow the held-out-judge statement to RAG |
| O12 | **Decomposition 1 is a standard rate decomposition**, and C1 is phrased to exclude Thorne et al. | A | partly | W | Cite the classical rate-decomposition literature (Kitagawa 1955; Das Gupta; to be verified before citing); present the split as a reporting convention applied to RL generators; acknowledge that Thorne et al. report both factors side by side |
| O13 | **The learnability outcome is largely fixed by design** (the tier gaps versus a maximum effect swing of 0.8 × 0.35 = 0.28) | A | **yes** (constants) | A + W | Covered by O2's null baseline; frame C3 as a measured consequence of the reward design |
| O14 | **Missing related work**: AdvGRPO (`bullwinkel2026learning`, in the pool), "Better Policies, Worse Verifier Audits" (`cieslak2026better`, in the pool), Yin 2026 gating (`yin2026decoupling`, in the pool, abstract-level), MONOLOGUE and PAPO (not in the pool; to verify), and the TAG critique (unread) | A | partly | W | Add the verified ones; verify the rest during the pre-submission forward search |
| O15 | **Training exposure.** 200 steps × 4 prompts = 800 of 1,647 prompts (< 1 epoch); the LoRA norm plateaued; RL-P4b (step scaling) was not run | C | **yes** | W (E later) | State the exposure in §5 and in the scope sentence. Longer training is an experiment and is not approved |
| O16 | **The format gain may partly reflect a strict parser** (a whole-string JSON object only; truncation at 384 tokens) | C, A | **yes** (parser) | A + W (E optional) | Re-parse stored completions with a lenient extractor, if the raw text is stored; count truncations. A constrained-decoding baseline would be an experiment (not approved) |
| O17 | **External reproducibility**: prompts, decoding (evaluation temperature 0.7, top-p 0.95 vs training 1.0), hosted-model versions and dates, reward-term definitions (type = minimum judge confidence; diversity includes an archive; penalty effectively ≤ 0.1), matchers, data source, retriever checkpoints, the seven Evaluators, availability statement | D, C | **yes** (partly checked in code) | W | Add an appendix of prompts and settings, a model-version table, a data and code availability statement and a release list |
| O18 | **The pre-registration is not externally verifiable** | D | **yes** | W + packaging | Publish hashed protocols with commit timestamps (OSF or Zenodo snapshot, or a signed tag) in the anonymized supplement; list the protocol hash per gate in Table 6 |
| O19 | **Anonymization leaks** (Paper 1 adopted as "our", "the author", repository paths, draft banner) | D | **yes** | W | Third-person citation; "the authors"; move the paths to the supplement |
| O20 | **Internal jargon** (phase IDs, G-gates, XR2, A0 / A2, "registered matcher") | D | **yes** | W | Name the studies by purpose; one mapping table in Appendix A; define XR2 and G1–G4; explain the dropped A2 |
| O21 | **Figure legibility** (about 5–6 pt ticks, about 4 pt footers at print size) | D | reviewer render | W (figure script) | Regenerate the figures at final width with ≥ 7 pt text; drop the in-figure footers |
| O22 | **Decision rules D1 and D2 overlap** in Appendix J | D | **yes** | W | Copy the protocol's precedence rule into the manuscript, or add a fourth outcome ("a semantic gain smaller than half the automated gain"); fix before any label exists |
| O23 | **The "question-level" sensitivity actually clusters prompts** (585 clusters; 195 questions × 3 operators) | B | **yes** | A + W | Re-run with 195 question clusters; until then rename it "prompt-level". The main page-level intervals already nest questions |
| O24 | **Separation is model-level only** (shared Evaluator system prompt, matcher rule, hash-fixed conflict order, judge prompts; Mistral Large 3 used in two roles) | C | partly | W | "No evaluation *model* is used in training"; list the shared instrument components |
| O25 | **Ethics statement** omits the SHN retrieval-rank gain (the capability relevant to corpus poisoning), a release plan, and an IRB determination for the annotation study | D, A | **yes** | W | Rewrite the paragraph; add the release policy and the IRB step |

## Minor

| ID | Objection | Raised by | Route | Resolution |
|---|---|---|---|---|
| M1 | "Two pre-registered repairs did not succeed"; "no meaningful improvement" implies an unregistered margin | A, B, D | W | "Neither repair test produced a confirmed improvement"; "no improvement detected; the interval excludes changes larger than ±0.074" |
| M2 | The two decompositions use different contrasts but are chained in the abstract | A | W | covered by O5 |
| M3 | Related-work accuracy: ReGENT (per-instance search), the "first four" sentence (Confundo), SAW (batch CV weights), Rainbow (ablation), Longpre (rule-based) | A, D | W | Correct each sentence against the full-text notes |
| M4 | GDPO "reverse" claim assumes validity is the easy objective; for SHN it is the hard one | C | W | "The reward gates the effect term on validity, whereas GDPO conditions the easier reward on the harder one"; quote GDPO |
| M5 | Incomplete GRPO description (loss type, ε, group scaling, masking, dropout, service-failure masking) | C | W | Add to §5 |
| M6 | Three-seed bootstrap; add a t-based random-effects interval (df = 2) | B | A | Add as a sensitivity row |
| M7 | RL-P3b is not independent of RL-P4a (shared baseline arm and set) | B | W | Say so; do not call it corroboration |
| M8 | Judge-stage ceiling; name what each judge checks | B, A | W | Add the judge prompts' target properties |
| M9 | Equal N is not equal cost | B | A | Yield per dollar and per judge call from the ledgers |
| M10 | Annotation design effect assumed (1.25), not estimated; seed pooling | B | A | Estimate the design effect from the replication data; state the GRPO seed pooling |
| M11 | Figure-specific clarity (Figure 6(b) mixed quantities; undefined "rank variance shared"; unreferenced RL-P4R9 figure; A0's median of 6 not in the text: that figure string is hard-coded and not backed by an artifact key, so verify or remove it; D112: verified, value 6.0 from the committed stage-1 per-question file, now read from artifacts) | D | W + A | Fix each |
| M12 | Table units and columns (Table 3 column meaning; Table 4 proportion vs %; shares not summing to 1) | D | W | Fix each |
| M13 | Terminology drift; "learnability" overclaims | D | W | One naming table; rename RQ4 |
| M14 | Abstract: density, no base rates, the 4-vs-8 contrast unexplained | D | W | See [PAPER3_ABSTRACT_VARIANTS.md](PAPER3_ABSTRACT_VARIANTS.md) |
| M15 | Scope statement repeated six times; no RQ → answer table | D | W | Keep it in three places; add a findings table |
| M16 | The audit does not check text drawn inside figures | D | A | Cross-check figure annotation strings against the figure CSVs |
| M17 | Ethics: "weak at changing an Evaluator's answer" has no absolute rates in the main text | A | W | Give the rates, or drop the clause |
| M18 | The title is broader than one generator, one reward and one corpus | A | W | Author's choice; possible subtitle "…: A Validity/Effectiveness Decomposition of a GRPO-Trained RAG Failure Generator" |

## Optional (venue-dependent)

| ID | Item | Route |
|---|---|---|
| P1 | Demonstrate one actionable practice (for example, offline reranking with the decomposition) or frame §10 as reporting recommendations | W (A) |
| P2 | Constrained-decoding plus rule-aware rejection-sampling baseline to price "RL buys compliance" | E (not approved) |
| P3 | Venue template and length; move the bandit study and the RL-P4R chronology further out | W |
| P4 | Holm correction for the per-operator reward shares | W |
| P5 | Longer GRPO training (RL-P4b) and alternative reward normalizations (GDPO, batch) | E (not approved) |
