# Paper 2 (formerly Paper 2.1) — Experiment protocol

Applies from P2 on; the P1 fundamentals follow the same seed and reporting rules in miniature.

## 1. Data sets and their roles

| Set | Source | Use | Never used for |
|---|---|---|---|
| **train** | new corpus (pages disjoint from Paper 2.0) | SFT / GRPO updates | evaluation |
| **dev** | new corpus, separate pages | capability screening, model selection, reward tuning, early stopping, reward–judge agreement | final claims |
| **test-ID** | new corpus, separate pages | in-distribution final evaluation (P5) | any decision |
| **frozen benchmark** | Paper 2.0 runs `pilot_stability_s{42,123,2026}`, copied read-only | final evaluation only (P5), comparison with Paper 2.0 models | screening, selection, tuning |
| **P2 toy set** | 100 synthetic or public examples unrelated to RAGFailBench | pipeline mechanics only | any RAG conclusion |

The frozen benchmark is copied into `data/frozen/` with a SHA-256 manifest of every file and the
source commit. Evaluation runs write only under `papers/p21-rl-robust-rag/`; Paper 2.0 files are
never written. A check before every P5 evaluation re-hashes the frozen copy.

## 2. Splitting and leakage control

1. Fetch the new corpus with the Paper 2.0 page IDs excluded (platform change, P3).
2. **Split by page** into train / dev / test-ID **before** QA generation (fixed seed, stratified
   by category).
3. Generate QA, validate, select seeds and inject failures **within each split**; every failure
   variant inherits its parent's split; padding, distractor and hard-negative passages are drawn
   only from the same split's pages.
4. Cross-split checks, all hard failures:
   - page ID or chunk ID shared between any two splits, or with the frozen benchmark;
   - identical normalised question; near-duplicate question (platform `dedup.py`, threshold 0.85);
   - identical (gold answer, page title) pair;
   - any passage text shared between a training context and a dev / test / frozen context.
5. Recorded per data set: corpus snapshot date and revision IDs, config hash, file hashes, seeds,
   git commit, counts per split, operator and severity.

## 3. Rewards versus evaluation

- Training rewards are deterministic Python functions (no LLM calls in the training loop).
- Final evaluation uses the unchanged Paper 2.0 scoring (EM / F1 ≥ 0.6 / LLM judge; conflict
  outcomes; abstention markers) plus the reported strict variants.
- Agreement between each reward and the evaluation verdict is measured on dev before training
  and reported.
- Reward weights are experimental variables, chosen on dev only, logged in DECISION_LOG before the
  run that uses them.
- Conflict outcomes are never collapsed into a single number without also reporting the
  breakdown (gold / alternate / both / acknowledged / unsupported).

## 4. Reward-hacking checks (before and after every training run)

- Score fixed strategies against the reward on dev: always abstain, always flag a conflict,
  flag + abstain, always answer with both values, always answer the first passage's entity,
  empty / very short output. None may reach the reward of the untrained model on clean items.
- During training, track per-condition rates (clean accuracy, false abstention, correct
  abstention, conflict outcome distribution), response length, and the share of responses
  matching abstention / conflict regexes, not only mean reward.
- After training, compare the training reward trend with dev evaluation; a rising reward with flat
  or falling dev behaviour is reported as a finding.

## 5. Baselines and controls (P5)

B01 untrained · B02 prompt engineering · B03 SFT · B04 GRPO correctness reward · B05 GRPO
failure-aware reward. Same base model and LoRA configuration; same training prompts; SFT and GRPO
matched on prompts seen and, where practical, on GPU-hours (the matching rule is fixed in
DECISION_LOG before P5). Prompt template identical in training and evaluation.

## 6. Seeds, uncertainty and reporting

- Substantive comparisons: **3 training seeds** per arm minimum; report mean and 95% CI
  (bootstrap over items, and across seeds).
- Paired comparisons on the same items (McNemar / paired bootstrap), as in Paper 2.0.
- Report for every model: clean accuracy, correct abstention, false abstention, conflict handled,
  gold-only accuracy, per-operator and per-severity results, FRS, prior-knowledge split
  (closed-book), training reward, held-out operators, GPU-hours and cost.
- Every run logs: git commit, config, data hashes, library versions, instance type, AMI ID,
  wall time, GPU-hours, peak memory.

## 7. Stage-gate evidence

| Gate | Evidence required |
|---|---|
| P1 | unit tests pass in CI; learning curves and worked examples committed; findings written |
| P2 | rollout samples, rewards, group advantages (zero-mean), loss, gradient norms, non-zero LoRA deltas with frozen base, reload equality, memory and throughput logged |
| P3 | leakage report with zero violations; verification pass rates; screening results on dev |
| P4 | fixed-strategy table; reward–judge agreement; behavioural tests per reward |
| P5 | all baselines × seeds evaluated on dev, test-ID and frozen benchmark; costs reported |

A failed gate is documented in RESEARCH_FINDINGS and the next phase does not start.
