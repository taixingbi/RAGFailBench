# Paper 3 — Decision log

Newest last. Each entry gives the decision, who decided, and the reasons or consequences. Reward
weights, model choices and data-split choices are logged here before the runs that use them.

| ID | Date | Decision | By | Rationale / consequences |
|---|---|---|---|---|
| D001 | 2026-12-06 | Paper numbering: Paper 1 = RAGFailBench (was Paper 2.0), Paper 2 = RL for robust RAG answers (was Paper 2.1, paused), Paper 3 = this project, highest priority | author | internal IDs only; phases are per paper and written qualified (`Paper 3 / P0`) |
| D002 | 2026-12-06 | Folder `papers/p3-adaptive-failure-synthesis/`, an independent project with its own phases P0–P5 | author | the folder-naming convention in `papers/README.md` is extended to `p<N>-<short-title>` until a venue is chosen |
| D003 | 2026-12-06 | LLM weights stay frozen; model selection and synthesis policies are optimized with contextual bandits first; GRPO generator training (P5 / B06) only with separate approval | author | |
| D004 | 2026-12-06 | `taixingbi/bedrock-runtime` is the preferred Bedrock invocation layer; avoid duplicating it | author | review in [BEDROCK_RUNTIME_REVIEW.md](BEDROCK_RUNTIME_REVIEW.md); integration option (A / B / C) still to be decided |
| D005 | 2026-12-06 | Paper 1 experiments are not rerun wholesale; a ~50-item stratified regression decides whether targeted reruns are needed; new results are stored only in this folder | author | Paper 1 artifacts are read only; inputs are copied here with a hash manifest |
| D006 | 2026-12-06 | Offline, zero-cost work first; initial paid pilot proposed at ≤ $20; no paid call, AWS resource, training, IAM change, commit or push without approval | author | |
| D007 | 2026-12-06 | Baselines B01–B06 plus a strongest single generator (B01-best) and static routing selected on dev; independent verification, and no reward for invalid or ambiguous samples | author | definitions in RESEARCH_PLAN §5 |
| D008 | 2026-12-06 | Template `configs/base.yaml` and Makefile run targets removed until `Paper 3 / P1` | Claude | the template config points at the paid Paper 1 gateway; nothing in this folder can call a model by accident |
| D009 | 2026-12-06 | Regression compares against the **logged** Paper 1 models, not config fields | Claude | Paper 1 config names `Qwen/Qwen2.5-7B-Instruct` for QA generation, but the raw logs show `qwen3-32b` was called |
| D010 | 2026-12-06 | `Paper 3 / P0` approved and executed: literature review, gap analysis, design; offline only | author | read-only actions only: STS identity check, AWS Price List queries, private repository cloned to a temp folder; no inference calls |
| D011 | 2026-12-06 | `bedrock-runtime` is a **private** repository; the earlier note that its `models.json` was publicly exposed is withdrawn | Claude (correction) | it was accessed with the author's local git credentials; CI would need credentials, so it uses a stub |
| D012 | 2026-12-06 | Paper 1 raw logs are append-only across invocations; cost and token priors use the **last invocation** per file; all-invocation spend reported separately | Claude | 2 generation, 3 validation and 7 evaluation sessions per seed run were found in the logs |
| D013 | 2026-12-06 | Research documents in `docs/` (uppercase, as in Paper 2) instead of the brief's lowercase root files; shared code in `src/ragfailbench/`, outputs in `data/` and `reports/` (ARCHITECTURE §7) | Claude (proposed) | **awaiting author** |
| D014 | 2026-12-06 | Revised working question (cold-start, verified failure cases, matched budget) and new LLM-based failure operators (≥ 2 of: outdated information, partial evidence, LLM-written conflicting passage, multi-hop) | Claude (proposed) | GAP_ANALYSIS §4; **awaiting author (Gate 0)** |
| D015 | 2026-12-06 | Controller reward uses verification and cost only; downstream utility only in confirmatory evaluation on a held-out panel | Claude (proposed) | REWARD_DESIGN §5; **awaiting author** |
| D016 | 2026-12-06 | Smallest effect size of interest: +10% valid samples per dollar | Claude (proposed) | used in H1 and H2 decision rules; **awaiting author** |
| D017 | 2026-12-06 | Blinded human audit: about 60 items per generator in P2 and about 50 per method in P4; two annotators on ≥ 30% overlap | Claude (proposed) | needs the author's annotation time; **awaiting author** |
| D018 | 2026-12-06 | Integration option B: extend `bedrock-runtime` with `converse()`, profile / region, retries, packaging; thin backend in the platform; default backend unchanged | Claude (proposed) | BEDROCK_RUNTIME_REVIEW §5–6; changes another repository; **awaiting author** |
| D019 | 2026-12-06 | Semantic novelty and dedup with a small open embedding model on local CPU (new optional dependency) | Claude (proposed) | the platform's dedup is lexical only; **awaiting author** |
| D020 | 2026-12-06 | Move the bandit agents from Paper 2 into `src/ragfailbench/rl/bandits.py` (torch-free); Paper 2 imports them from there | Claude (proposed) | keeps papers self-contained; touches paused Paper 2 (tests must pass); **awaiting author** |
| D021 | 2026-12-06 | P2 uses a full-feedback screening (every generator on every dev request) | Claude (proposed) | enables H1, the B06 oracle and exact offline bandit replay at ≈ $5 |
| D022 | 2026-12-06 | Budget caps: P1 regression $1, P2 screening $10, cumulative pilot $20; hard budget guard and stop conditions | Claude (proposed) | COST_ESTIMATE §6; estimates $0.15 and $4.78; **awaiting author** |
| D023 | 2026-12-06 | Baselines renumbered per the P0 brief: B00 original pipeline, B01 strongest single, B02 random, B03 static, B04 non-contextual bandit, B05 contextual bandit, B06 offline oracle (diagnostic), B07 GRPO (optional); B03-ETC added as the cold-start static comparator | author (brief) + Claude (B03-ETC) | supersedes the naming in D007 |
| D024 | 2026-12-06 | Cross-domain test corpus (test-x): permissively licensed technical documentation or public reports, or an enterprise corpus from the author | open | needed for H4; **awaiting author** |
