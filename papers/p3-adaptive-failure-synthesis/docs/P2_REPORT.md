# Paper 3 / P2 — Verifier calibration and multi-model synthesis screening: report

Date: 2026-12-06. Status: **P2 complete. Gate 2 is not met: no practically meaningful
complementarity was found within this design. Verifier reliability is only partly established.**
Per the author's rule (D025, P2 item 10), the contextual bandit is **not** started. Waiting for
the author's decision.

Spend: **$1.35 of the $10 P2 cap**; cumulative Paper 3 **$1.41 of $20**. No GPU work, no AWS
instances, no training, and no Paper 1 rerun.

## 1. Design (as run)

| Part | Choice |
|---|---|
| Generators (frozen) | `qwen3-32b` (Paper 1, B00), `ministral-14b`, `mistral-large-3`, `gemma-3-27b`, `glm-4.7`: 4 families |
| Judges | `deepseek` (V3.2) and `gpt-oss` (120B); families disjoint from all generators (`check_role_separation`) |
| Evaluator (baseline test, QA only) | `nova-lite` (Amazon), correct if EM, F1 ≥ 0.6 or answer variant contained |
| Verification | fail-closed (`validation/multi_judge.py`): deterministic checks first, then **both** judges must return a parseable explicit pass; errors and unparseable verdicts reject |
| Tasks | QA generation (Paper 1 prompt v3); conflict alternate (Paper 1 prompt); **new:** semantic hard negative and partial evidence (`failures/llm_operators.py`, prompt `llm_ops_v1`, answer-absence checks + absence judges) |
| Inputs (dev, Paper 1 corpus, read only, sha256 manifest) | 120 chunks, one per page: 5 categories × 3 difficulty targets × 8, with length tertiles. 60 verified Paper 1 seeds (12 per category, mixed answer types) for the three failure operators |
| Full feedback | every generator on every input: 600 QA + 900 operator units = 1,500 units |
| Settings | max 1,024 output tokens for all generators; QA temperature 0.2 (Paper 1), operators 0.0; judges 0.0, 800 tokens |
| Stability | judge pair re-run 2 more times on a fixed 25% subset (285 units); calibration items judged 3 times |

Not chosen for the first operators (D025 allows ≥ 2):
- **outdated information:** needs time-sensitive facts, which Paper 1's rules mostly filter out;
  checking it needs date reasoning;
- **multi-hop evidence breaks:** need multi-hop questions, which the generator does not produce
  yet.

## 2. Verifier calibration (before screening)

**Data:** human labels from Paper 1's audit (`reviews/audit_v2`, two annotators, read only) and
**negative controls** that are invalid by construction. No new manual annotation was used.
- **Clean QA:** 42 human-valid, 7 human-invalid (1 disputed item excluded); 25 controls with the
  answer swapped for a wrong one; 25 with a mismatched passage.
- **Answer absent:** 18 human-valid missing-evidence / hard-negative contexts; 16 controls (gold
  sentence).
  - Two further controls were excluded **post hoc**, and this is disclosed: their sentence does
    not name the subject ("the town"), so "not answerable from this context alone" was a
    defensible verdict.
  - With them included: precision 0.90, specificity 0.89.

Run `p2_calibration_20261206_173902`: 816 calls, **$0.242**, 0 verifier errors.

| Check | Rule | Precision (95% CI) | Recall | Specificity | κ vs. labels |
|---|---|---|---|---|---|
| Clean QA answerability | both judges, majority of 3 runs | **0.894 (0.774–0.954)** | 1.00 | 0.91 | 0.90 |
| … human-labelled items only (no controls) | same | 0.894 (42 / 47) | 1.00 | **0.29 (2 / 7)** | — |
| Answer absent | both judges | **1.00 (0.824–1.0)** | 1.00 | 1.00 (16 / 16) | 1.00 |

**Agreement and stability:**
- Judge–judge κ: 0.96 (clean QA), 0.94 (answer absent).
- Items whose verdict changed across the 3 runs: 2% for deepseek, 4% for gpt-oss, 5% for the
  pair (clean QA); 0% for answer absent.

**Findings:**
1. The two judges catch **all gross errors**: 50 / 50 swapped-answer or mismatched-passage
   controls and 16 / 16 gold-passage controls.
2. They miss **5 of the 7 subtle problems** human annotators found in clean QA:
   - present-tense facts that will go stale (2);
   - a question that needs the episode title (1);
   - an unsupported premise (1);
   - an ungrammatical question (1).

   Paper 1's answerability prompt does not ask about these. Precision 0.894 is just under the
   0.9 target, and its interval is wide (n = 47).
3. The two judges are highly correlated (κ 0.96), so the second judge adds little independent
   error detection on clean QA.
4. The prompt was **not** tuned on these 7 items, because the same items would then serve as
   its test.

## 3. Screening results

Run `p2_screen_20261206_174341`: 1,500 units, 5,422 calls, **$1.072**, 0 failed calls, 0
throttling. A smoke run on 40 units first cost $0.028.

### 3.1 Yield and cost, per task (all generators)

| Task | Units | Valid | Generation $ | Verification $ | $ per valid (gen + verif.) |
|---|---|---|---|---|---|
| QA generation | 600 | 380 (63%) | 0.187 | 0.379 | 0.00149 |
| Conflict alternate | 300 | 250 (83%) | 0.046 | 0.064 | 0.00044 |
| Semantic hard negative | 300 | 190 (63%) | 0.078 | 0.094 | 0.00091 |
| Partial evidence | 300 | 225 (75%) | 0.095 | 0.132 | 0.00100 |
| **All** | 1,500 | **1,045 (70%)** | **0.405** | **0.668** | **0.00103** |

**Verification costs 1.6× generation.**

### 3.2 Valid rate (and total $ per valid sample) per generator

Strict parsing, as run:

| Generator | QA generation | Conflict alternate | Semantic hard negative | Partial evidence |
|---|---|---|---|---|
| qwen3-32b (B00) | 0.51 ($0.00144) | 0.75 ($0.00038) | **0.73 ($0.00057)** | 0.73 ($0.00087) |
| ministral-14b | 0.60 ($0.00113) | 0.90 ($0.00036) | 0.67 ($0.00072) | 0.75 ($0.00080) |
| mistral-large-3 | 0.58 ($0.00186) | 0.70 ($0.00061) | 0.62 ($0.00112) | 0.73 ($0.00115) |
| gemma-3-27b | **0.75** ($0.00132) | 0.90 (**$0.00035**) | 0.57 ($0.00087) | 0.73 (**$0.00073**) |
| glm-4.7 | 0.73 ($0.00169) | **0.92** ($0.00052) | 0.58 ($0.00133) | **0.80** ($0.00145) |

Per-unit and per-call detail is in `reports/p2/yield_cost_by_generator_task.csv`, including:
- generation and verification cost separately;
- deterministic rejection reasons;
- mean output tokens;
- latency p50.

### 3.3 Output-format sensitivity (negative finding about strict parsing)

23 units failed **only on output format**:
- `mistral-large-3` returned `{"alternative": …}` instead of `{"alternate": …}` 15 times;
- `ministral-14b` put raw line breaks inside JSON strings 8 times.

13 further `mistral-large-3` outputs used Python triple quotes, which is invalid JSON; they were
**not** rescued.

Re-scoring the 23 with the same checks and judges (run `p2_rescue_*`, **$0.004**):
- **21 are valid**;
- `mistral-large-3` conflict validity rises from 0.70 to **0.95**;
- `ministral-14b` partial evidence from 0.75 to 0.85.

Generator rankings therefore depend on format strictness. All conclusions below were checked
under both rules (`lenient_parsing_sensitivity` in `reports/p2/p2_summary.json`).

### 3.4 Complementarity (H1, Gate 2)

**Pre-registered criterion:** a generator × stratum interaction with p < 0.05, **and** a
cross-fitted static-routing gain of ≥ +10% valid samples per $ whose CI excludes 0.

**Methods:**
- **Interaction:** ridge logistic-regression likelihood-ratio test, with a parametric-bootstrap
  p-value (B = 200).
- **Routing gain:** the best generator per stratum and the best single generator are both
  chosen on half of the pages and scored on the other half; 200 random splits.

| Scope (stratum) | Interaction p | Routing gain, valid / $ (2.5–97.5%) | Routing gain, valid rate | Per-request oracle (B06, diagnostic) |
|---|---|---|---|---|
| QA × category / difficulty / length | 0.78 / 0.50 / 0.56 | −11% / −8% / −6% (all CIs include 0) | −0.5% / −3% / +1% | +44% |
| Conflict alternate × category / answer type | 0.16 / 0.28 | −1% / +1% | +3% / 0% | +42% |
| Semantic hard negative × category / answer type | 0.49 / 0.97 | −2% / −5% | 0% / −1% | +19% |
| Partial evidence × category / answer type | 0.995 / 0.50 | −7% / −2% | −3% / +1% | +40% |
| **All tasks × task (failure type)** | **0.015** (lenient: 0.005) | **+5.1% (−12.9% to +12.9%)** (lenient: +2.6%) | +2.8% (lenient: +5.7%, CI −0.9% to +13.3%) | +35% |
| All tasks × (task × category) | — | −4.5% (−15.7% to +8.6%) | +2.9% | +35% |

**Result: Gate 2 is not met.**
- Within a task, no document characteristic (category, difficulty, length, answer type) changes
  which generator is best by more than noise.
- **Across failure types the best generator does differ** (significant interaction), but routing
  by task gains only +3% to +6%, below the +10% threshold, with intervals that include 0.
- The per-request oracle's +19% to +44% is not predictable from the available features. It
  reflects per-item variation, including generation nondeterminism. It is therefore not evidence
  that a contextual policy could capture it.

### 3.5 Positive finding: the Paper 1 generator is not the best single choice

The best single generator, chosen on held-out halves, compared with `qwen3-32b` (B00):

| Task | Valid rate gain (95% interval) | Valid / $ gain | Usually selected |
|---|---|---|---|
| QA generation | **+44% (+20% to +67%)** | +25% (−6% to +49%) | gemma-3-27b, glm-4.7 (rate); ministral-14b (per $) |
| Conflict alternate | **+18% (+4% to +33%)** (lenient: +21%) | +3% | glm-4.7, gemma-3-27b (lenient: mistral-large-3) |
| Partial evidence | +4% (−17% to +20%) (lenient: +15%) | +15% (−10% to +38%) | glm-4.7 / ministral-14b |
| Semantic hard negative | qwen3-32b is itself best (−5%) | −1% | qwen3-32b |

Choosing the **right single generator per task** (a static, task-level choice) matters more than
adaptive routing within a task.

## 4. Nondeterminism, verification stability and reward variance

**Judge replicates** on the 25% subset (3 runs each):

| Task | Units | Gate changed across runs | Mean var(G) | Per-judge flip rate (deepseek / gpt-oss) |
|---|---|---|---|---|
| QA generation | 105 | 1.0% | 0.0032 | 1.0% / 1.9% |
| Conflict alternate | 75 | 0% | 0 | 0% / 0% |
| Semantic hard negative | 50 | 2.0% | 0.0067 | 0% / 2.0% |
| Partial evidence | 55 | 1.8% | 0.0061 | 0% / 1.8% |

**Reward variance:** with R1 = G − λ·C (λ = 0.1 per $0.001), var(R1) ≈ var(G), because the cost
of verification differs little between replicates.

**Limitation:** generation-side nondeterminism was **not** replicated (one generation per unit;
P1 showed it is substantial for `qwen3-32b` even at T = 0). The reward variance a bandit would
see is therefore **larger** than measured here. Verification-only variance is small.

## 5. Human audit (prepared, not labelled)

**Files:**
- `data/p2/audit/p2_audit_sheet_BLIND.csv`: 54 items, 3 per generator × task from the units
  that passed the deterministic checks (40 accepted, 14 rejected by the judges). Order is
  randomised; generator and automatic verdict are hidden.
- `data/p2/audit/p2_audit_key_DO_NOT_OPEN_BEFORE_LABELLING.json`: the key.
- `docs/AUDIT_GUIDELINES.md`: the guidelines.

No labels were filled in.

The audit is needed to measure:
- verifier precision on the **new operators**, which have no human labels yet;
- whether the deterministic topicality check is too strict. It is the main reason for rejecting
  semantic hard negatives: 16–26 per generator.

## 6. Paper 1: no rerun; limits of the historical-output regression comparison

No Paper 1 experiment was rerun, and Paper 1 files were only read; manifests record their
sha256. P1's regression check compared Bedrock Runtime with **logged** Paper 1 outputs, because
the old gateway returned 403. Its limits:
1. Model drift since October and invocation-path effects cannot be separated.
2. Only one historical output exists per item, so Paper 1's own run-to-run variation is unknown.
3. Item-level prompt-token parity could be checked only for QA generation.
4. 50 items detect only gross differences.
5. Paper 1 raw logs are append-only across invocations and contain no request text.

## 7. Limitations of P2

- **Scale:** 120 chunks and 60 seeds per task (dev only). Intervals are wide, and effects below
  about 15% are hard to detect. A null result on within-task complementarity is "no evidence
  of", not "evidence of absence".
- **Corpus:** a single corpus (Wikipedia, 5 categories). The document characteristics are coarse
  (category, difficulty target, length tertile, answer type).
- **Action space:** model choice only, one prompt per task; prompt templates were not varied.
- **Verifier:** validity is defined by our verifier. Its blind spots (subtle QA problems) apply
  to all generators. Per-generator judge bias (e.g. preference for certain styles) was not
  measured, and needs the human audit.
- **Topicality check:** the semantic-hard-negative topicality check is a heuristic and has not
  been calibrated.
- **Realism:** not measured automatically in P2 (the audit sheet asks for it).
- **Evaluator baseline:** `nova-lite` with lexical scoring only (no judge), so it may reject some
  correct paraphrases.
- **Comparability with Paper 1:** `max_tokens` was raised to 1,024 for all generators, so
  B00-in-P2 is not identical to Paper 1's B00 (512 tokens).

## 8. Costs (ledger `data/cost_ledger.jsonl`)

| Run | Calls | USD |
|---|---|---|
| P2 calibration | 816 | 0.2419 |
| P2 screen smoke (40 units) | — | 0.0277 |
| P2 screen (1,500 units) | 5,422 | 1.0723 |
| P2 rescue (format sensitivity) | 42 | 0.0044 |
| **P2 total** | | **1.3463** (cap 10.00) |
| P1 (earlier) | 262 | 0.0666 |
| **Cumulative** | | **1.4129** (cap 20.00) |

Worst-case reservations (screen $6.19) were never exceeded. Dry runs predicted about $2.7;
actual cost was about half, because many units stopped at the deterministic checks.

## 9. Recommendation

Following the gate rule, **do not implement the contextual bandit.** Options for the author:

1. **Accept the Gate-2 result and revise the paper (recommended).** The paper becomes a
   validity- and cost-oriented study of frozen generators for RAG failure-data synthesis, with
   these findings:
   - generator choice per failure type matters (+18% to +44% over Paper 1's generator);
   - within-type routing does not pay at this scale;
   - verification costs more than generation;
   - strict output formats change rankings;
   - two correlated judges catch gross but not subtle errors.

   Adaptive allocation would be reconsidered only in a non-stationary or cold-start setting
   (new corpus, new models).
2. **Expand the action space before deciding (one more small P2 round, about $1–2).** Add 2–3
   prompt templates per task and richer document features, and replicate generation 2× to
   measure generation-side variance. Complementarity may lie in prompts rather than models.
3. **Improve verification first** (independent of 1 and 2):
   - author labels the 54-item audit;
   - judge prompt v2 covering temporal staleness, premise and grammar, validated on the audit
     rather than on the items it was designed from;
   - consider a third judge from another family, since the current two agree at κ 0.96.
