# Paper 3 / RL-P4R4: Candidate Diversity and Effectiveness Learnability (protocol and summary)

**Status (2026-12-08):** the CPU-only investigation is complete, at $0. Stopped for the author's review.
- **Primary focus:** conflict evidence. Partial evidence is a secondary comparison.
- **Closed-book probe:** the revised probe is approved (≤ $1.50) and scheduled for P3.1's release window on
  Wed Dec 9; it has **not run**.
- **Controlled diversity experiment:** planned, **not approved, not run**.

**Primary research question:** can GRPO learn to generate more effective conflicting evidence when meaningful
candidate diversity and reliable behavioural measurements are available?

## 1. Scope and constraints

**Allowed and done:**
- CPU analysis of cached data only: the RL-P4a rollouts and held-out generations, and the RL-P4R / RL-P4R2 reader
  replies.
- Local embeddings (bge-small) forced onto the CPU.

**Not done:**
- No GPU, no GRPO, no new reader models.
- No production reward change, and the revised matcher is not adopted.
- No sealed test sets, and the confirmation set was not read.
- Unchanged: G-P4R-1 stays FAIL, all historical results stand, and RL-P4e's budget is untouched.
- **Evidence standards:**
  - C is primary.
  - V, the replication prompts and the RL-P4a held-out generations were inspected before and are exploratory.
  - Correlations are not read as causes.
  - No novelty is claimed.

**Deliverables:**

| Deliverable | Content |
|---|---|
| this file | previous findings, the four explanations, hypothesis verdicts, recommendations |
| [CANDIDATE_DIVERSITY_ANALYSIS.md](CANDIDATE_DIVERSITY_ANALYSIS.md) | diversity of the 8 candidates; original model vs. seeds; during training |
| [EFFECTIVENESS_LEARNABILITY_REPORT.md](EFFECTIVENESS_LEARNABILITY_REPORT.md) | per-group signal, transferable selection gain, diversity vs. signal, H1–H4 |
| [QUESTION_LEVEL_ANALYSIS.md](QUESTION_LEVEL_ANALYSIS.md) | which questions are susceptible; question vs. candidate predictability |
| [CONTROLLED_DIVERSITY_EXPERIMENT_PLAN.md](CONTROLLED_DIVERSITY_EXPERIMENT_PLAN.md) | 5-arm experiment: protocol, sample size, acceptance criteria, cost |
| [REPRESENTATIVE_CASES_REVIEW.md](REPRESENTATIVE_CASES_REVIEW.md) | the 19 cases prepared for the joint review (no labels); notes sheet `reports/rl_p4r4/case_review.csv` (empty human fields) |
| [CLOSED_BOOK_PLAN.md](CLOSED_BOOK_PLAN.md) + `scripts/rl_p4r4_closed_book.py` | the approved probe and its runner (window-guarded) |

## 2. Previous findings: confirmed vs. hypotheses

### Confirmed (with the data and definitions used)

| Phase | Finding |
|---|---|
| RL-P4a | <ul><li>GRPO raised conflict validity from 44% to 66–72% and VE from 19.7% to 28–31% (G-P4a PASS).</li><li>The held-out reader's effect *given valid* did not change: 44.6% before, 43–44% after.</li><li>The gain came from validity, not from more effective conflicts.</li></ul> |
| RL-P4R | <ul><li>The R0 training reader's conflict effect does not agree with stronger reference readers.</li><li>G-P4R-1 FAIL; the reference label itself was unreliable (κ < 0.40).</li></ul> |
| RL-P4R2 | <ul><li>With a three-reader panel, most conflict "effects" are hedges, position-following or abstention.</li><li>Content-driven misleading in both orders is 1–3%.</li><li>The effect term is ≤ 3% of within-group reward variance.</li></ul> |
| RL-P4R3 | <ul><li>No conflict metric is reliable across readers: Fleiss ≤ 0.24; cross-reader within-group AUC 0.50–0.59.</li><li>Confusion and abstention are reader traits.</li><li>R0's training-reader conflict effect ranks below chance vs. the panel.</li><li>Best-of-8 under any training-reader reward ≤ a random valid pick.</li><li>Reweighting changes the effect's variance share (2% → 12%; separate objectives 34–55%) but not the ranking.</li><li>64–87% of outcome variance is between questions.</li></ul> |
| **RL-P4R4** | <ul><li>**GRPO did not reduce candidate diversity.**</li><li>**Valid candidates differ mainly in the alternate chosen:** about 3 distinct alternates in about 6 valid candidates; 72–87% are minimal swaps.</li><li>**Readers share only 41–45% of the ranking-relevant within-group variance.**</li><li>**A strong reader's choice transfers +2 to +5 pp ("contains") and about 0 to +3 pp (strict) to other readers. R0's reader transfers about 0.**</li><li>**For a fixed reader, question-level susceptibility is stable across generators** (r = 0.94–0.98).</li></ul> |

### Hypotheses (not established)

- **Prior knowledge explains part of the resistance to conflicting evidence.** The available proxy is confounded;
  the probe is scheduled.
- **Deliberately diversified generation would yield a more transferable signal.** Only correlational evidence
  exists, and it is mixed; this is the controlled experiment.
- **A multi-reader, order-averaged effect would be a learnable GRPO target.** It is untested; it needs the
  confirmation set.

## 3. Why the four RL-P4R3 observations occur

**1. Why cross-reader agreement remains low for conflict evidence.**
- **Each reader responds to conflicting passages with its own policy:**
  - Kimi lists both answers in 37% of reads;
  - Mistral abstains in 21%;
  - every reader partly follows passage position (38–40% of reads flip with order).
- **Within a group, readers' overall rates differ (about 55% of the variance).** That part is harmless for ranking.
- **More importantly, the item × reader interaction is 55–59% of the ranking-relevant variance.** Readers react to
  different candidates.
- **This is not mainly about which fact is proposed.** Two candidates with the *same* alternate are read differently
  21% of the time, against 27% for different alternates.
- **Even question-level susceptibility is reader-specific:** cross-reader ρ is 0.00–0.49.
- **The conflict outcome is a joint property of the passage, the reader and the order.** It is not a property of the
  passage alone.

**2. Why reweighting raises the effect's contribution without improving selection.**
- **Reweighting cannot reorder valid candidates.** Among them, R0 already ranks by the binary training-reader effect
  whenever it differs; the other components mostly break ties. A larger effect weight only rescales the variance
  share.
- **There is little transferable information to amplify.** The training reader's effect carries no gain to the panel
  (TSG ≈ 0; AUC 0.42 in RL-P4R3).

**3. Why 64–87% of outcome variation is between questions.**
- **Candidates for one question are near copies.** They are minimal swaps of the same sentence, and about 45% of
  valid pairs share the alternate.
- **What varies across questions matters much more.** Answer type alone moves strict conflict misleading by a factor
  of about 4: numeric and date 0.22–0.26, location 0.06.
- **For a fixed reader, a question's susceptibility hardly depends on who generated the evidence.**

**4. Why training-reader rewards do not beat random valid selection.**
- **The training reader's effect is unrelated to stronger readers' behaviour** on conflict evidence: below-chance AUC,
  TSG ≈ 0.
- **The panel-based headroom is small anyway** (+11 to +17 pp at the oracle).
- **The R0-best candidate is frequently one the panel does not confirm** (49% in RL-P4R3).
- **Partial evidence differs:** there the training reader's choice *does* transfer (+3.4 pp in C).

**Do not conclude that conflict evidence is unsuitable for GRPO.**
- The signal exists: oracle headroom is +11 to +17 pp, and "contains" TSG is > 0 for strong selectors in C.
- What fails is a *single-reader* measurement of it.

## 4. Hypothesis verdicts

Details and the evidence for and against each are in EFFECTIVENESS_LEARNABILITY_REPORT.md §5.

| | Verdict |
|---|---|
| **H1** Candidate generation lacks meaningful diversity | **Partly supported, unresolved.** <ul><li>Construction and fact diversity are low, and low-diversity groups have little headroom.</li><li>But more diverse groups do not give a more *transferable* signal, and GRPO did not cause the low diversity.</li><li>A causal test needs the controlled experiment.</li></ul> |
| **H2** Question characteristics dominate effectiveness | **Supported for a fixed reader.** <ul><li>Between-question share 63–90%.</li><li>Stable across generators.</li><li>Answer type is the strongest observed factor.</li><li>Not reader-independent for conflict evidence.</li></ul> |
| **H3** The effectiveness metric is unreliable across readers | **Supported for conflict evidence,** weaker for partial evidence (concordance 0.96–1.00, item share 0.51–0.58). |
| **H4** The reward structure suppresses otherwise useful signal | **Secondary.** <ul><li>The validity tier dominates within-group reward variance (61–87%), so the effect signal is compressed.</li><li>But there is little transferable effect signal to suppress.</li><li>Fixing the reward first would not create one.</li></ul> |

## 5. Answer to the primary research question (current state)

**It cannot be answered yet, because neither precondition currently holds for conflict evidence:**
- **Diversity:** variation among valid candidates is essentially the choice of alternate.
- **Reliable measurement:** the ranking signal transfers between strong readers at only +2 to +5 pp ("contains") and
  about 0 to +3 pp (strict).

**Partial evidence is closer on measurement** (high concordance; the training reader's choice transfers) but has
little contrast.

**The evidence so far points to the measurement as the binding constraint, ahead of diversity.**

## 6. Recommendations and further experiments

**1. Joint review first.**
- Review the 19 cases (REPRESENTATIVE_CASES_REVIEW.md) and fix the effectiveness definition E\*.
- **Proposal for discussion:**
  - separate misled / confusion / abstention outcomes;
  - order-averaged;
  - over a reader panel;
  - with hedges not counted as success.
- E\* must be fixed before any new data are generated.

**2. Closed-book probe (approved): Wed Dec 9.**
- **When:** after P3.1's "day 2 finished" message, with the last call by 20:00 ET.
- **Limits:** cap $1.50, 1.5M tokens.
- **Tests:** whether resistance goes with prior knowledge (descriptive only), and gives the clean-context baseline.

**3. Controlled diversity experiment (needs approval).**
- 5 arms, ≈ $10.6–13.4 expected, caps $12 Bedrock + $6 GPU.
- It is the only direct test of H1. If diversity is delivered but TSG does not rise, H1 is rejected as the main
  cause.

**4. Measurement before reward.**
- If E\* stays reader-specific, a GRPO reward built on one reader will optimise that reader.
- **A candidate direction (hypothesis):** an agreement-based effect, e.g. an effect counts only when ≥ 2 panel
  readers show it in both orders, or effects are weighted by cross-reader agreement. Its cost is about 4 reader calls
  per candidate per step.
- It would be evaluated offline on the **fresh confirmation set** before any training.

**5. Benchmarking implication (hypothesis).**
- A single-reader effectiveness score for conflict evidence ranks *(question, reader)* pairs, not evidence.
- Benchmarks should report effects per reader and per answer type, with order control, rather than a single
  effectiveness number.
- A literature review is needed before claiming this is new.

## 7. Reproduction ($0)

```bash
cd papers/p3-adaptive-failure-synthesis
python scripts/rl_p4r4_diversity.py extract          # candidates + edit profiles (data/rl_p4r4/, regenerable, not committed)
HF_HUB_OFFLINE=1 CUDA_VISIBLE_DEVICES= <venv with sentence-transformers>/bin/python scripts/rl_p4r4_embed.py
python scripts/rl_p4r4_diversity.py analyse
python scripts/rl_p4r4_learnability.py groups --set calib    # and --set valid
python scripts/rl_p4r4_learnability.py questions
python scripts/rl_p4r4_cases.py
python scripts/rl_p4r4_experiment_plan.py
python scripts/rl_p4r4_closed_book.py plan | analyse          # run: only in the P3.1 window, see the script header
```

`data/rl_p4r4/semantic.jsonl` (the embedding output) is committed. `candidates.jsonl` and `embed_groups.jsonl` take
about 4 s to rebuild and are ignored.
