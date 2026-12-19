# Paper 3 / P0 — Reward design (starting hypothesis, not final)

The controller learns only from **verification feedback and cost**, which are available
immediately after each request. Downstream utility on evaluated models is never part of the
controller reward (see §5).

## 1. Structure

```
r = G · ( w_q·Q + w_n·N + w_d·D + w_r·R ) − λ · C
```

**G — validity gate ∈ {0, 1}.** G = 1 only if every check in the verification layer
([ARCHITECTURE.md](ARCHITECTURE.md) §4) returns an explicit pass:
- schema;
- deterministic grounding;
- operator correctness;
- both judges;
- baseline answer;
- not a duplicate.

Missing, malformed, timed-out or conflicting verdicts give G = 0 (fail-closed). G multiplies the
whole quality term, so an invalid or ambiguous sample earns **at most −λ·C**, never a positive
reward, however much it makes evaluated models fail.

**The quality components, each normalised to [0, 1] on dev:**

| Symbol | Component | Measured by | Normalisation |
|---|---|---|---|
| Q | evidence and answer quality | judge confidences (answer supported, unique, clear), baseline F1 | mean of judge scores, clipped |
| N | novelty | 1 − max cosine similarity to accepted samples in the same coverage cell (embedding), and lexical n-gram novelty | rank-normalised within the run |
| D | difficulty proxy | failure of a **fixed cheap probe evaluator** (not an evaluated or held-out model) on the mutated context, adjusted for its clean-context success | binary or graded; **capped** so D can never exceed the weight of Q |
| R | realism | judge realism score (1–5, rescaled), audited by humans | linear rescale |
| C | cost | USD of generation + verification (+ retries and rejected attempts) | divided by the dev median cost per request |

The weights w and λ are fixed on dev before any comparative run and logged in DECISION_LOG.
**Default:** w_q = 0.4, w_n = 0.2, w_d = 0.2, w_r = 0.2, and λ chosen so that the median-cost arm
pays about 0.1. These are placeholders for the sensitivity analysis, not choices.

## 2. Variants to compare (Paper 3 / P3)

| ID | Reward | Purpose |
|---|---|---|
| R0 | G (validity only) | yield of valid samples; simplest; Bernoulli bandits apply |
| R1 | G − λC | cost per valid sample (a primary metric) |
| R2 | G · (w_q·Q + w_n·N) − λC | adds quality and novelty |
| R3 | G · (w_q·Q + w_n·N + w_d·D + w_r·R) − λC | full hypothesis |
| R4 | R3 without the gate (soft validity, as a weighted term) | ablation: shows what the gate prevents |

R4 is run in offline simulation and at small scale only, as a reward-hacking probe.

## 3. Reward-hacking threats and controls

| Threat | Control |
|---|---|
| Unanswerable or ambiguous questions that make models fail | hard gate; uniqueness and clarity judges; human audit of the **top-reward decile** per arm |
| Misleading gold answers | deterministic substring and grounding checks; baseline evaluator must answer correctly on the clean context |
| Exploiting one judge's blind spots | two judges from different families, both must pass; judge disagreement rate tracked per arm; one held-out judge used only in the audit |
| Always generating the easiest failure type | operator and severity are set by the scheduler, never by the controller; quotas per cell |
| Unrealistic or needlessly adversarial samples | realism score + human realism audit; D capped; no reward from evaluated-model failure |
| Optimising evaluated-model failure alone | the evaluated and held-out panels never enter the reward; the D probe evaluator is a separate fixed model |
| Length / verbosity bias of judges | judge score regressed on length per arm in P2; report if significant |
| Novelty gamed by off-topic text | novelty counts only when G = 1 and within the same coverage cell |

## 4. Normalisation and sensitivity

- Components are normalised on the **dev** run of the uniform-random policy (B02), and the
  normalisers are frozen for later runs.
- Sensitivity analysis: one-at-a-time weight perturbation (±50%), plus a Dirichlet sample of 50
  weight vectors.
  - Report how the ranking of arms per stratum and the final policy change.
  - Conclusions that flip within this range are reported as **not robust**.
- Non-stationarity: N depends on what has been accepted. The bandit therefore sees a drifting
  reward. Options are a sliding window, or computing N against a fixed dev reference set; the
  latter is preferred for stability. Decision in P3.

## 5. Why downstream utility is not in the controller reward

- Including evaluated-model failure in the reward turns synthesis into attack generation. The
  red-teaming literature shows that this collapses diversity and validity.
- It would also leak the confirmatory panel into training.
- Utility is measured only in confirmatory evaluation (EXPERIMENT_PROTOCOL §6) on held-out models
  and RAG systems.
- The difficulty proxy D uses a fixed probe evaluator that never appears in evaluation.
