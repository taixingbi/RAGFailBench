# Paper 3 / P0 — Literature review

> **Superseded for the manuscript (D108, 2026-12-19)** by [PAPER3_LITERATURE_REVIEW.md](PAPER3_LITERATURE_REVIEW.md), which re-verifies
> every cited work against its original source. Kept unchanged below as the historical record.


Scope: synthetic data generation for RAG evaluation, RAG robustness and failure benchmarks,
adaptive benchmark construction, adversarial and red-team data generation with RL, multi-model
synthetic data, LLM routing with bandits, contextual bandits and offline evaluation, and LLM-judge
reliability. The gap and novelty analysis is in [GAP_ANALYSIS.md](GAP_ANALYSIS.md).

**How sources were checked (2026-12-06).**
- **[V]** I located the work in a web search this session and read its abstract or summary there.
  Venue and claims are as reported by that source.
- **[M]** Cited from memory; not re-checked this session. Each must be verified before it is cited
  in a paper.
- **[S]** Known only from secondary descriptions; the original was not retrieved.

The search was broad but not exhaustive (about 16 queries). It reached the arXiv, ACL Anthology,
ICLR and AAAI listings, but not Google Scholar citation graphs or every 2026 workshop. "Not found"
below means not found in these searches, not "does not exist".

## 1. Synthetic data generation for RAG evaluation

| Work | What it does | Relation to Paper 3 |
|---|---|---|
| **DataMorgana** (2025; arXiv 2501.12789; ACL 2025 Industry) [V] | Configurable generator of diverse Q&A benchmarks for RAG; the user specifies question and user categories and their distribution; used in a 2025 RAG challenge | diversity by **configuration**, single generator; no adaptive policy, no failure injection |
| **RAGEval** (2024; arXiv 2408.01262) [V] | Scenario-specific dataset generation: derives a schema from seed documents, generates documents, then QA and references; keypoint metrics | domain adaptation through document generation, not multi-model selection |
| **Know Your RAG** (Teixeira de Lima et al., COLING 2025 Industry; arXiv 2411.19710) [V] | Taxonomy of question–context types; statement-extraction generation; fine-tuned small LLM as a cheap generator; notes generators produce **unbalanced** data | balance and cost of generation; a **trained cheap generator** is a relevant comparison for Paper 3 / P5 |
| **UAEval4RAG / unanswerability** (arXiv 2412.12300) [V] | Generates unanswerable requests in six categories with a separate verification step | the closest **failure-type** synthesis (missing evidence, false premise) with verification; fixed pipeline |
| **ARES** (Saad-Falcon et al., NAACL 2024; arXiv 2311.09476) [V] | Synthetic data trains lightweight RAG judges; prediction-powered inference (PPI) with a small human set gives confidence intervals | PPI is a candidate method to **correct automatic verification with a human audit** |
| **RAGAS** test-set generation (Es et al., 2023/24) [M] | Evolution-based synthetic question generation from documents | common single-generator baseline in industry |
| **RAG-TESTER** (arXiv 2608.00054) [V, abstract only] | End-to-end automated test framework: generates test files and input / expected-output pairs per document | testing framing; adaptivity not established from the abstract |
| **Chunk coverage** testing of RAG (arXiv 2607.18155) [V, title / abstract] | Structural adequacy criterion for testing the retrieval component | a coverage notion to consider for "coverage" metrics |
| **RAGalyst** (arXiv 2511.04502) [V, title] | Agentic, human-aligned evaluation for domain-specific RAG | domain-specific evaluation; method not read |

## 2. RAG robustness and failure benchmarks

| Work | Failure types | Relation |
|---|---|---|
| **RGB** (Chen et al.; arXiv 2309.01431; venue AAAI 2024 [M]) [V] | noise robustness, negative rejection, information integration, counterfactual robustness | static benchmark; RAGFailBench (Paper 1) already compares |
| **RARE** (arXiv 2506.00789) [V] | query and document perturbations on time-sensitive corpora; document robustness is the weakest point | supports including **outdated / time-sensitive** failures |
| **Magic Mushroom** (arXiv 2506.03901) [V] | relevant-looking misleading noise across 0–100% noise ratios | noise / counterfactual operators |
| **Pandora's Box or Aladdin's Lamp** (arXiv 2408.13533) [V] | taxonomy of RAG noise, counterfactual options | operator taxonomy |
| **The Power of Noise** (Cuconasu et al., SIGIR 2024) [M]; **ClashEval** (Wu et al., 2024) [M] | random-document effects; model vs. context conflict | conflict and noise operators |
| **DEJA soft-failure attacks** (arXiv 2604.18663) [V] | evolutionary black-box generation of adversarial documents inducing fluent but uninformative answers; per-query strategy adaptation | **adaptive** failure generation, but adversarial attack framing (no validity gate for evaluation data) |
| Surveys (arXiv 2502.06872, 2603.21654) [V] | trustworthy / secure RAG | note there is no widely used RAG robustness benchmark |
| **RAGFailBench** (Paper 1, IEEE BigData 2026) | six operators × three severities, verification, regression gate | the platform this work builds on |

## 3. Adaptive benchmark construction and adversarial data generation

| Work | Mechanism | Relation |
|---|---|---|
| **AutoBencher** (Li et al., ICLR 2025; arXiv 2407.08351) [V] | declarative benchmark construction: an LLM proposes and refines dataset descriptions; optimises difficulty and novelty under a salience constraint; 22% more model errors than existing benchmarks | **closest conceptual competitor**: adaptive, difficulty-seeking dataset construction. It differs in optimising topics with one LLM (GPT-4), not routing among generators, has no failure-injection validity gate, and no cost-per-valid-sample objective |
| **Red teaming LMs with LMs** (Perez et al., 2022) [M] | an LM generates test cases; RL to find failures | the original "generator rewarded by target failure" setup and its diversity collapse |
| **Curiosity-driven red teaming** (Hong et al., ICLR 2024; arXiv 2402.19464) [V] | RL with novelty bonus increases test coverage | novelty reward against collapse; relevant to reward design and to P5 |
| **DiveR-CT** (arXiv 2405.19026) [V] | maximising the unsafe reward alone compromises diversity and quality; the novelty signal fades | warns against "failure rate as reward", one of Paper 3's explicit hazards |
| **Rainbow Teaming** (2024) [S] | quality-diversity (MAP-Elites) archive over category × style, LLM mutation | **coverage via an archive / quota grid** instead of a learned policy; a natural non-RL alternative to compare with |
| **Dynabench** (Kiela et al., NAACL 2021) [M] | human-and-model-in-the-loop adversarial data collection | adversarial data that is still valid; human verification |
| **SAGA** (NeurIPS 2025, code test generation) [V] | targeted failure-triggering tests | adaptive test generation outside RAG |

## 4. Multi-model synthetic data and generator choice

| Work | Finding | Relation |
|---|---|---|
| Survey of quality, diversity and complexity in synthetic data (arXiv 2412.02980) [V] | sampling from multiple models gives more diverse data than one model | supports **H1 plausibility** (diversity), not validity or cost |
| **CrowdSelect** (arXiv 2503.01836) [V] | uses responses from many LLMs per instruction; selects data with multi-LLM signals and clustering | multi-model data **selection**, not generation routing |
| **Polyglot Teachers** (arXiv 2604.11290, 2026 preprint) [V] | across 10 teacher models, scale does not predict teacher effectiveness; prompt diversity, length and fluency explain most quality variance | supports choosing generators **empirically on dev** rather than by size; provisional |
| **Under the Surface** (arXiv 2401.14698) [V] | synthetic data mirrors the style of its parent LLM | motivates mixing generators; also a realism risk |
| **Montessori-Instruct** (Li, Yu, Xiong, ICLR 2025; arXiv 2410.14208) [V] | teacher trained with DPO on student-influence preferences; beats a stronger untrained teacher | **trained generator**, relevant to P5 (B07); shows data-utility signals can train a generator |
| **MAB for training on synthetic data** (arXiv 2412.05466) [V] | UCB selects which synthetic (image) data to train on | bandit over **data**, not over generators |
| **Less is More: adaptive coverage for synthetic training data** (arXiv 2504.14508) [V, title] | coverage-based selection | coverage objective |

## 5. LLM routing and bandits for model selection

| Work | Setting | Relation |
|---|---|---|
| **FrugalGPT** (Chen, Zaharia, Zou, 2023) [M]; **RouteLLM** (Ong et al., 2024) [M] | cascades and learned routers trading quality for cost | the cost–quality routing framing Paper 3 borrows |
| **MixLLM** (Wang et al., NAACL 2025; arXiv 2502.18482) [V] | routing as a contextual bandit; tag-enhanced query embeddings; latency penalty; continual learning with models added or removed; 97.25% of GPT-4 quality at 24.18% of the cost | **contextual-bandit routing with cost penalty is established**; Paper 3 cannot claim it |
| **LLM Bandit** (arXiv 2502.02743) [V] | preference-conditioned dynamic routing as a bandit | same |
| **BaRP** (arXiv 2510.07429) [V] | routing from bandit feedback, multi-objective preference vector | learning from **partial (bandit) feedback** as Paper 3 must |
| **Online multi-LLM selection** (AAAI 2026; arXiv 2506.17670) [V] | contextual bandit, LinUCB-based, budget-aware variants, multi-step | same |
| **ParetoBandit** (arXiv 2604.00136, 2026) [V] | cost-aware contextual bandit router; dollar budgets; non-stationary quality and prices | budget-paced routing; relevant to budget stop rules |
| **PILOT** (budget-aware router) [S] | finite-horizon budget-aware routing | same |
| **Survey: bandits meet LLMs** (arXiv 2505.13355) [V] | bandits for prompt selection, routing and more | background |
| **OPTS** (Ashizawa et al., 2025) [S] | Thompson sampling over prompt-design strategies | bandit over **prompt templates**: the second action dimension Paper 3 may add |

## 6. Contextual bandits and offline evaluation

| Work | Relation |
|---|---|
| **LinUCB** (Li, Chu, Langford, Schapire, WWW 2010) [M] | the default linear contextual bandit |
| **Thompson sampling** (Chapelle & Li, NeurIPS 2011; Agrawal & Goyal, 2012–13) [M] | Bayesian alternative; gives action probabilities by sampling |
| **Replay offline evaluation** (Li, Chu, Langford, Wang, WSDM 2011; arXiv 1003.5956) [V] | unbiased offline evaluation **only for data logged under uniformly random actions** |
| **Doubly robust policy evaluation** (Dudík, Langford, Li, ICML 2011; arXiv 1103.4601) [V] | off-policy evaluation that needs logged propensities; accurate if either the reward model or the propensity model is good |

Consequence: Paper 1's logs (one generator, no randomisation) **cannot** be used for off-policy
evaluation of routing policies. A uniformly random routing run (B02) with logged propensities can.

## 7. LLM-as-judge reliability

| Work | Relation |
|---|---|
| Self-preference bias (Panickssery et al., 2024 [S]; Wataoka et al., arXiv 2410.21819 [V]) | judges favour text familiar to them (low perplexity); so **a generator must not verify itself**, and a judge should not share a family with a generator arm |
| "Are LLM evaluators really narcissists?" (arXiv 2601.22548) [V] | much of the measured self-preference is a measurement artifact, but not all | still separate families; measure judge bias per generator in P2 |
| Judging LLM-as-a-judge (Zheng et al., 2023) [M] | position, verbosity and self-enhancement biases | verbosity bias matters when generators differ in length |
| Paper 1 judge audit | correctness judge vs. human: agreement 0.91, κ 0.72 overall; low κ on some operators | the verifier's per-operator reliability must be measured, not assumed |

## 8. Takeaways for the design

1. Contextual-bandit **routing with cost penalties is well established** for answering queries
   (MixLLM, BaRP, LLM Bandit, ParetoBandit). The method is not a contribution by itself.
2. **Synthetic RAG evaluation data generators exist** (DataMorgana, RAGEval, Know Your RAG,
   UAEval4RAG, RAGAS), but those found are single-generator pipelines that get diversity from
   configuration. Adaptive multi-generator selection for validated **RAG failure data** was not
   found.
3. **Adaptive benchmark construction exists** (AutoBencher). Paper 3 must position against it:
   AutoBencher adapts what to ask about, while Paper 3 adapts which generator and strategy
   produce a validated failure case, at what cost.
4. **Rewarding target-model failure collapses diversity and invites invalid data** (red-teaming
   literature). This supports a hard validity gate plus explicit coverage constraints.
5. **Judge self-preference** requires generator–verifier family separation and per-generator
   judge-bias checks.
6. **Off-policy evaluation needs logged propensities.** Paper 1 logs do not provide them.
