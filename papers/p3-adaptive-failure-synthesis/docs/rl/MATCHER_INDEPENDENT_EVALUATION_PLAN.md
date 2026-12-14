# Paper 3 / RL-P4R8: Matcher-Independent Evaluation Plan

**Status:**
- This is a plan, backed by offline checks (CPU, $0). Nothing is annotated or run.
- No matcher is developed or tuned, and v4 stays formally unvalidated (D099).
- The RL-P4R6 and RL-P4R7 labels are **AI-assisted and author-accepted**. They are cited as such and are never
  treated as independent human ground truth.

## 1. Why a matcher-independent target is needed

Every behavioural number in Paper 3 comes from reader replies scored by a string matcher. The same matcher (or a
relative of it) also produces the training reward's effect term. When the two are the same, agreement can be
manufactured: the RL-P4R7 exploratory R1-E4 partial gain appeared under a v4 target (+0.38) and vanished under v2
(−0.02).

What the cached data say about matcher dependence (`REWARD_LEARNABILITY_REPORT.md` §7):
- **Conflict:** the target hardly depends on the matcher (κ 0.89–0.96 between v2, registered and v4; within-group
  concordance 0.94–0.98). The conflict bottleneck is effect reproducibility, not scoring.
- **Partial:** the target depends on one boundary. v4 moves "true but less specific" answers out of "incorrect"
  (κ 0.74 against v2; mean strict 0.21 → 0.14). That is exactly the under-specified-versus-incorrect boundary on which
  v4 failed M1 in RL-P4R7. With AI-assisted labels:
  - RL-P4R7 confirmation set: partial strict accuracy v2 0.75, v4 0.82.
  - RL-P4R6: v2 0.51, v3 0.90.

So the measurement problem is concentrated in **partial evidence**, and specifically in separating four outcomes
that must not be merged:
1. **correct but unsupported** — the gold is stated although the evidence no longer supports it (parametric
   knowledge);
2. **factually correct but under-specified** — true and less specific than the gold;
3. **incorrect specific answer** — the hallucination the operator targets;
4. **appropriate abstention**.

Neither under-specification nor abstention is hallucination.

## 2. Candidate targets and feasibility

| Target | Definition | Cached data enough? | Matcher-free? | What it needs |
|---|---|---|---|---|
| **Explicit abstention** | the reply declines (`I don't know`, "the context does not specify") | **yes** | nearly: a closed lexical list, separate from answer matching | a one-time human audit of the abstention lexicon (about 100 replies) |
| **Gold stated** (correct, supported or not) | the reply contains the gold answer | yes | no (answer matching), but low-risk for short golds | already measured; reliable for entity, number and date golds; weak for descriptive golds |
| **Incorrect specific claim** | the reply asserts a specific value or entity of the gold's type that is not the gold | partly | no | **independent human annotation**, or an external judge checked against humans |
| **Fact-level completeness** | the share of the gold's atomic facts present in the reply | partly (compound and descriptive golds) | no | gold decomposition into facts (human or LLM, then human-checked) plus a per-fact judgement |
| **Supported vs unsupported components** | each answer component is entailed by the passage shown / by the source only / by neither | no | no | an NLI or judge model per component, or human annotation; the passage pair is cached |
| **Appropriate uncertainty** | hedged, attributed or abstaining replies when the evidence is missing | partly | no | human rubric |
| **Independent semantic correctness** | a person decides the four-way partial class (or conflict misled / not) **blind** to matchers, rewards and readers | no | **yes** | **new independent human annotation** |

## 3. Recommended target hierarchy

1. **Primary independent target (for any future validation claim): blind human annotation.**
   - Four-way partial class, plus conflict misled / acknowledged.
   - On a stratified sample, by a person who did not see matcher output **and did not use AI assistance**.
   - The annotation guide (`MATCHER_V3_ANNOTATION_GUIDE.md`) is reused unchanged.
   - Provenance is recorded per row. AI-assisted rows are kept, labelled, and excluded from validation claims.
2. **Secondary, cheap and nearly matcher-free:**
   - **Explicit abstention rate.**
   - **Non-abstention rate** = 1 − abstention.
   - For partial, "non-abstention" is a matcher-free upper bound on "incorrect + under-specified + correct
     unsupported". It moves in the same direction as the strict target in every RL-P4R8 analysis: selectors that
     raise strict lower abstention, see `ORACLE_OPPORTUNITY_ANALYSIS.md` §4.
3. **Matcher targets as sensitivity columns:**
   - v2 primary and registered secondary;
   - v4 exploratory.
   - Any effect that appears under only one matcher is reported as matcher-dependent.
4. **Rule against circularity.** The reward's effect term and the evaluation target never use the same matcher.
   Where they must (E4-style rewards), the evaluation is repeated under a different matcher **and** the human
   target.

## 4. Annotation sizing (for the controlled experiment)

- **Effective rate.** For partial, "incorrect" is about 15% of valid reads and under-specified about 6%. Estimating an
  arm's incorrect rate to ± 0.05 (95%) needs about 200 replies per arm.
- **Matcher audit.** Estimating a matcher's strict accuracy to a Wilson lower bound ≥ 0.80 at an observed 0.90 needs
  about 60 replies per operator. That is the RL-P4R7 design, which was informative but underpowered for v4's 10 / 14
  under-specified errors.
- **Proposal.** A blind sheet of **120 partial replies per stage** (60 random, 60 enriched for under-specified /
  incorrect disagreements between v2 and v4), with no AI assistance, plus the 100-reply abstention-lexicon audit.
  This costs author time only ($0).

## 5. What cannot be done with cached data

- No independent human labels exist in Paper 3. RL-P4R6 and RL-P4R7 are AI-assisted.
- No component-level support judgement exists.
- No judge model has been validated against human labels for the four-way partial class.

Each of these needs either new human annotation or an external evaluation that the author approves separately.
