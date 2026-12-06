# Paper 2 (formerly Paper 2.1) — Decision log

Newest last. Each entry: decision, who decided, why, consequences. Reward weights, model choices
and data-split choices are logged here before the runs that use them.

| ID | Date | Decision | By | Rationale / consequences |
|---|---|---|---|---|
| D001 | 2026-12-06 | Use the existing RAGFailBench repository; Paper 2.1 lives in `papers/p21-rl-robust-rag/` | author | reuse ingest, QA generation, validation, operators, evaluation, gate; folder renamed when a venue is chosen |
| D002 | 2026-12-06 | Platform code for RL goes into a torch-free `src/ragfailbench/rl/` (records, rewards, splits); training code stays in the paper folder | author | CI stays CPU-only; promote training code only if another paper needs it |
| D003 | 2026-12-06 | Paper 2.0 artifacts and all three seeded runs are preserved; used as a frozen final benchmark via a hashed copy | author | `evaluate` writes into run folders (H4), so it is never run on Paper 2.0 paths |
| D004 | 2026-12-06 | Training / dev / test data come from a new corpus with no pages in common with Paper 2.0, split by page before QA generation | author | avoids passage-level leakage through padding and distractors (H5) |
| D005 | 2026-12-06 | An independent dev set is used for screening, model selection and reward tuning; the frozen benchmark is not used for any of these | author | supersedes the P0 proposal to screen the untrained model on the frozen benchmark before P2: capability screening moves to P3, once the dev split exists |
| D006 | 2026-12-06 | Backward-compatible platform changes approved for later phases: separate judge endpoint, page exclusion for ingest | author | each must leave the Paper 2.0 table rebuild byte-identical |
| D007 | 2026-12-06 | **All GPU work runs on AWS EC2**; the local RTX 3090 machines are not used, accessed or modified | author | the 3090s are busy with other research; P2 and P3 GPU work moves to AWS, cost estimate revised (AWS_INFRASTRUCTURE §5) |
| D008 | 2026-12-06 | AWS: us-east-1, g6e.xlarge (fallback g6e.2xlarge), 150 GB gp3, DLAMI, S3, SSM, CloudWatch + TensorBoard; AWS CLI + shell only | author | nothing launched or requested until approved |
| D009 | 2026-12-06 | P1 split into P1-A (bandits), P1-B (MDP, Q-learning), P1-C (policy gradients, GAE), P1-D (PPO, GRPO, toy RAG reward hacking); stop for approval after P1-B | author | |
| D010 | 2026-12-06 | CPU tests of the paper folder run in CI (`rl-basics` extra: numpy, matplotlib); `pytest` collects `papers/p21-rl-robust-rag/tests` | author | |
| D011 | 2026-12-06 | Commit locally, do not push | author | |
| D012 | 2026-12-06 | P1 implementation choices: explicit loops over vectorisation; sample-average bandit estimates; constant α = 0.1 for Q-learning; Russell & Norvig 3×4 grid (step −0.04, γ = 0.95); seeds 2026 for experiments | Claude | readability first; constant α chosen to show fluctuation around Q* (noted as a limitation) |
| D013 | 2026-12-06 | Learning-curve figures: fixed categorical colour order (validated for colour-vision deficiency), direct labels, CSV of every plotted series | Claude | three palette colours are below 3:1 contrast on white, so values are always available as labels / CSV |
| D014 | 2026-12-06 | P1-A and P1-B approved; P1-C approved, reusing the bandit and gridworld environments and validating against exact solutions | author | |
| D015 | 2026-12-06 | Read-only `make preflight` approved; reuse the existing `ResearchAdmin` role through the `research-admin` CLI profile; no new roles, keys or IAM changes | author | profile / region configurable in `infra/aws.env` |
| D016 | 2026-12-06 | Paper 2.0 reproducibility checks run only in a temporary copy (`make check-paper`) | author | after the P1-A/B incident where an in-place check regenerated a PDF timestamp (restored before commit) |
| D017 | 2026-12-06 | Spot instances not assumed in plans or cost estimates; recommend raising only the on-demand G/VT quota to 8 vCPU, and only if the g6e.2xlarge fallback is wanted | Claude (proposal) | preflight: spot only 4–8% cheaper today, spot quota 0; awaiting author's decision on the quota request |
| D018 | 2026-12-06 | P1-C design: tabular softmax policy; estimators weighted by γ^t so they match the discounted objective exactly; step sizes chosen by AUC on seeds 0–19 and reported on fresh seeds 100–119; PG scored by its stochastic policy, Q-learning by its greedy policy | Claude | mirrors the dev / final split; scoring difference stated in every figure |
| D019 | 2026-12-06 | Paper numbering: the BigData 2026 paper is **Paper 1** (was Paper 2.0); this project is **Paper 2** (was Paper 2.1); new **Paper 3** = adaptive failure data synthesis | author | paper numbers are internal IDs; entries above keep the old names; folder `p21-rl-robust-rag` is not renamed (referenced by `pyproject.toml`, CI and docs) |
| D020 | 2026-12-06 | **Paper 2 paused after P1-C.** P1-D had not been authorized, so nothing was left to finish; do not proceed to P2 | author | plan, phase numbers, code, figures and tests preserved; resume steps in RESEARCH_PLAN §9 |
| D021 | 2026-12-06 | Pending Paper 2 decisions (P1-D approval, on-demand quota request D017, account pinning, MFA) deferred until Paper 2 resumes | Claude (proposal) | the 4 vCPU on-demand quota already fits g6e.xlarge; no AWS action needed while paused |
