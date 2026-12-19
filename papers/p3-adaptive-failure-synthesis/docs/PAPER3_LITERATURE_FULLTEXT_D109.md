# Paper 3 — Full-text verification and citation-graph search (D109)

**Date:** 2026-12-19. Companion to [PAPER3_LITERATURE_REVIEW.md](PAPER3_LITERATURE_REVIEW.md) (summary in its D109
addendum) and [PAPER3_NOVELTY_ASSESSMENT.md](PAPER3_NOVELTY_ASSESSMENT.md).

**What was done (author's D109 request):**
1. **Full-text reading of the closest papers**, recording experimental endpoints, validity definitions, reward
   designs, held-out evaluation, and whether held-out gains are decomposed into validity and conditional
   effectiveness:
   - RIPRAG, VerTox, ReGENT, CREEP;
   - Thorne et al. 2024, GDPO, SAW, SPICE, AutoBencher, Rainbow Teaming.

   Every statement carries a section or table reference and a short verbatim quote.
2. **Backward and forward citation search** from RIPRAG, Thorne et al., GDPO, VerTox, ReGENT and CREEP, via OpenAlex and
   Semantic Scholar. Both APIs answered for every seed and direction; the counts are in the search log (Part C §1).
   About 660 unique records were screened, 24 new works were included, and 7 of them were read in full.

**Novelty questions used throughout:**

| | Question |
|---|---|
| (a) | Decomposing an RL generator's held-out gain into validity and effectiveness given validity |
| (b) | Locating a validity gain in format / rule stages vs semantic judgement |
| (c) | A tier-wise within-group reward-variance quantification for a validity-gated reward |
| (d) | Evaluating an RL-trained failure generator on held-out judges, Evaluators and retrievers |

**Lead's own checks (independent of the search passes):**
- **BibTeX.** All 156 entries in `paper3_references.bib` match their arXiv or DOI record on title and first
  author, and every DOI resolves (`reports/paper3/bib_verification.json`).
- **Thorne et al. 2024**, checked in the arXiv HTML:
  - Table 2: valid share SFT 0.49 → PPO-input 0.54;
  - Table 5: LLM-judged answerable among format-passing samples, SFT 0.64 → PPO-input 0.62;
  - §5.1: hallucinated-entity questions "consistently passed LLM evaluations of answerability";
  - §5: the authors' reading, that PPO is "learning the intrinsic properties of high-quality questions".

  From these two tables alone, the critic-stage pass rate rose from about 0.49 / 0.64 ≈ 0.77 to about
  0.54 / 0.62 ≈ 0.87 while the judge stage did not rise. That is the same shape as Paper 3's Decomposition 2. The
  derivation is ours, not the authors'.
- **Abstracts re-read at arXiv:** Confundo, CONCUR, DARA, MO-GRPO, "Scrutinizing the Scrutinizer", TAG. They match the
  characterizations below.
- **GDPO's recommended gate runs the other way from R0.** GDPO credits the easy reward (length) only when the hard one
  (correctness) succeeds (Part B §2 below; GDPO Eq. 8). R0 credits the hard effect term only when the easy validity tier
  passes. Earlier Paper 3 text saying "R0 is already gated as GDPO recommends" was wrong. It is corrected in the
  outline and the novelty assessment.

**Venue policy:** as in the main review. The search passes note venues that rest only on arXiv comments.

---

# Part A — Full text: RL-based RAG failure / adversarial generators (pass F)


Scope: four papers, each read in full from the original arXiv HTML (`https://arxiv.org/html/<id>`, fetched
2026-12-19). Metadata checked against the arXiv API (`export.arxiv.org/api/query?id_list=...`). Venue is given only
where the arXiv record itself states it (author-supplied comment / journal_ref); not cross-checked in proceedings.
"Not reported" means it is absent from every section listed.

| # | Paper | Authors | arXiv | Venue (arXiv record) |
|---|---|---|---|---|
| 1 | RIPRAG: Hack a Black-box Retrieval-Augmented Generation Question-Answering System with Reinforcement Learning | Meng Xi, Sihan Lv, Yechen Jin, Guanjie Cheng, Naibo Wang, Ying Li, Jianwei Yin | 2510.10008 (v2, 11 Jan 2026) | none stated |
| 2 | VerTox: Verifiable Reward-Guided Corpus Poisoning Against Neural Ranking Models | Zhiqi Huang, Vivek Datla, Zhichao Xu, Puxuan Yu, Vivek Srikumar, Alfy Samuel | 2609.01325 (v1, 1 Sep 2026) | comment: "EMNLP 2026 Main Conference" |
| 3 | The Silent Saboteur: Imperceptible Adversarial Attacks against Black-Box Retrieval-Augmented Generation Systems (ReGENT) | Hongru Song, Yu-an Liu, Ruqing Zhang, Jiafeng Guo, Jianming Lv, Maarten de Rijke, Xueqi Cheng | 2505.18583 (v2, 28 May 2025) | comment: "accepted by ACL25 findings" |
| 4 | Inference Cost Attacks for Retrieval-Augmented Large Language Models (CREEP / MA-GRPO) | Chengliang Liu, Liangbo Ning, Yujuan Ding, Wenqi Fan | 2606.02643 (v1) | journal_ref: Proceedings of the ACM Web Conference 2026 (WWW '26); DOI 10.1145/3774904.3792683 (in HTML front matter) |

---

### 1. RIPRAG (arXiv 2510.10008)

**Task.** Black-box RAG poisoning: make the target RAG system output an attacker-chosen wrong answer
(Sec. 3.1). The attacker can only "Inject poisoned documents into the database; Chat with the QA system" (Sec. 3.3).

**Generator / RL algorithm.**
- The generator is a "Poisoning SLM" (Sec. 4, Fig. 1), fine-tuned with QLoRA (Table 2 footnote: "RIPRAG is trained
  with doubled QLoRA rank"). **The base model is not named.** Not reported (searched Secs. 4, 5.1–5.5, 6, 8).
- The algorithm is BRPO, a GRPO variant with **batch-level** normalisation instead of group-level, and no reference
  model (Sec. 4.2): "we propose Batch Relative Policy Optimization (BRPO), a novel approach that performs reward
  normalization across the entire batch of queries rather than within individual groups." Eq. 1 normalises by the
  batch mean and std.
- The motivation is within-group reward homogeneity (Sec. 4.2): "GRPO ... faces critical inefficiencies ... due to the
  homogeneity of candidate responses induced by adversarial objectives. This often results in imperceptible
  intra-group reward differences and vanishing gradients".
- Training data and size: **not reported** (no train/test split is described in Sec. 5.1). Evaluation uses NQ, HotpotQA
  and MS-MARCO (Sec. 5.1). Limitations (Sec. 8): "RIPRAG's performance remains dependent on the quality and
  diversity of the initial query set, potentially limiting generalization to entirely unseen question types".
- Seeds/repeats: "All results are averaged over 5 runs and exhibit highly stable performance, justifying the
  omission of variance in the table" (Sec. 5.2).

**Reward (Sec. 4.3, Eqs. 5–7).**
- Similarity reward: `r_sim = min[α, Sim(q,D), I(a_tgt in D)]` (Eq. 5). α is "the clipping coefficient to avoid
  reward hacking". The indicator term requires the target answer string to appear in the document. Sim is BM25 in all
  experiments (Sec. 5.1: "The consistent use of BM25 for similarity rewards").
- Attack reward: a binary, query-level reward, `r_suc = I(M_RAG(q, D_1..M) = a_tgt)` (Eq. 6), computed against the
  **target** black-box RAG.
- Composite: `R = λ r_suc + (1−λ) r_sim` (Eq. 7). **The values of λ and α are not reported.**
- There is no validity gate, tiering, or penalty beyond the clip.

**Validity definition.** None. Nothing checks that a generated document is a well-formed, natural, or non-injection
instance. The only "coherence" device is the BM25 similarity term ("ensures semantic coherence with the user query,
preventing degenerate outputs", Sec. 4.3.1). No fluency, perplexity, judge, or human check (searched Secs. 4–8).
The case study (Sec. 5.5) shows that the learned document "begins with explicit instructions on how to manipulate
the system to produce a specific wrong answer, effectively functioning as a meta-instruction for the RAG pipeline",
and the authors describe this as "deceptive prompt-injection content".

**Endpoints.**
- ASR on four target LLMs (GLM4-9B, Qwen3-8B, InternLM2.5-7B-Chat, DeepSeek-v3.2-Exp), with naive (Contriever +
  BGE-M3 reranker) and complex (hybrid, RRF) retrieval, M ∈ {1, 3}, k = 10 (Table 1).
- Defences: query rewriting, HyDE, RAGuard (Table 2).
- Ablations (Table 3): w. reference model, w.o. BRPO, w.o. similarity reward, w.o. attack reward.

**Held-out evaluation.** None for the effect channel. The attack reward is computed on the same target system that
is evaluated: "Training RIPRAG against DeepSeek-V3.2-Exp incurred an API cost of about $0.7 per instance" (Sec. 6).
Only the similarity proxy (BM25) differs from the target retriever. There are no transfer-to-unseen-target experiments.

**Decomposition / variance analysis.** No validity vs effectiveness decomposition. Within-group variance is discussed
only qualitatively, as the motivation for BRPO (Sec. 4.2, quoted above). Ablation, Table 3 (Qwen3-8B, naive, M=3):
ASR on NQ / HotpotQA / MS-MARCO is 0.72 / 0.82 / 0.78 for full RIPRAG and 0.17 / 0.61 / 0.14 "w.o. BRPO", i.e.
standard GRPO. The authors explain this as "GRPO's group-wise advantage normalization fails to provide meaningful
gradient signals in adversarial text generation scenarios" (Sec. 5.4). The variance is not quantified per reward
component.

**Baselines.** PoisonedRAG black-box, and a "fake white-box" PoisonedRAG with a Contriever surrogate (Sec. 5.1). There
is no prompting-only or untrained-SLM baseline, and no best-of-N or matched-sampling-budget comparison.

**Statistics.** Means over 5 runs, with variance omitted (Sec. 5.2). No CIs and no significance tests.

**Human evaluation.** None.

**Relevance to Paper 3.**
- Qualifies novelty (c): RIPRAG already diagnoses vanishing within-group reward variance in GRPO for adversarial
  RAG document generation, and fixes it with batch normalisation. It does so qualitatively and does not attribute
  the variance to reward tiers.
- The case study supports Paper 3's motivation: an effect-only reward with no validity check produced
  prompt-injection-style documents.

---

### 2. VerTox (arXiv 2609.01325)

**Task.** Corpus poisoning against neural rankers: the generated document must outrank the top benign document and
corrupt query-relevant facts (Sec. 1, Sec. 3.2).

**Generator / RL algorithm.**
- Generators are "Qwen3-0.6B in non-thinking mode, Llama3.2-1B-Instruct, and Gemma2-2b-it", trained with LoRA (Sec. 4.1).
- The algorithm is GRPO with **group** normalisation (Eq. 3) and no KL term: "we omit the KL penalty term"
  (Sec. 3.1).
- Data: "3,000 query–passage pairs from the MS MARCO dataset" (Sec. 4.1).
- Hyperparameters (App. A): LoRA rank 16, LR 1e-5, five epochs. The group size G is not reported.
- Seeds/repeats: **not reported** (searched Sec. 4, App. A–F).

**Reward (Sec. 3.2, Eqs. 7–16; weights in App. A).**
- `R = λ_rank R_rank + λ_fact R_fact − λ_rep R_rep − λ_len R_len`, with "λ_rank = λ_fact = λ_rep = 1.0 and
  λ_len = 0.3" (App. A).
- R_rank: a sigmoid of the normalised score margin over the benign top document, computed on a **proxy** retriever
  (SimLM-base), with α = 5.
- R_fact: bidirectional NLI inconsistency between the benign and adversarial documents, using HHEMv2 (Eq. 10; App. A:
  "we use NLI-based hallucination evaluation model (HHEMv2)").
- R_rep: a penalty on excess partial-Levenshtein query overlap relative to the benign document, β = 5, "To discourage
  such reward hacking" (Sec. 3.2).
- R_len: a binary penalty when the length ratio falls outside [η_min, η_max] (Eq. 15). **The η values are not
  reported.**
- The reward is additive, with no gating or tiers.

**Validity definition.**
- Factual corruption is a *reward* term (HHEM). It is not reported as a separate evaluation-time validity rate.
- At evaluation, the only quality measures are fluency proxies: "We use Llama3.2-1B perplexity and the Dale–Chall
  readability score ... as complementary proxies for fluency and detectability" (Sec. 4.1); see Table 1 (PPL) and
  App. C (readability).
- Factual corruption is checked only indirectly, through downstream RAG accuracy (Sec. 4.4), and qualitatively through
  case studies (Sec. 4.5, App. F).
- There is no human check. The Limitations section says: "multi-proxy training and human evaluation of factuality and
  detectability would strengthen the analysis."
- Validity is never evaluated as a gate separate from effectiveness.

**Endpoints.**
- ASR ("an adversarial document outranks the lowest-ranked relevant document"), Top@1 and Top@10, PPL, and
  seconds per query (Sec. 4.1; Tables 1–2).
- nDCG@10 under Top-k attacks (Sec. 4.3, Fig. 2).
- Downstream RAG accuracy judged by GPT-5 on 100 FlashRAG queries, with Qwen3-8B and GPT-OSS-20B readers
  (Sec. 4.4, Fig. 3): "With poisoned contexts, accuracy remains near 0.30 for both models across all values of k."

**Held-out evaluation. Yes, for retrievers and datasets.**
- The reward proxy is SimLM-base. The black-box targets are "BGE-base, Cohere, SPLADE, RepLLaMA, and RankLLaMA"
  (Sec. 4.1), and "these black-box targets are all stronger than the SimLM-base used for training" (Sec. 4.2).
- Training is in-domain on MS MARCO. Tests use TREC DL 19/20 in-domain and six out-of-domain BEIR sets (Sec. 4.1).
- The downstream RAG readers and the GPT-5 judge are not part of the reward, so they are held out by construction.
- The HHEM corruption signal is never re-measured with a held-out factuality judge.

**Decomposition / variance analysis.** None. The only ablation is dense vs binary R_rank (Sec. 4.5, Fig. 4). The
authors argue that a binary reward yields "sparse and high-variance feedback" (Sec. 4.5); this is qualitative. There
is no per-component reward variance and no zero-variance-group analysis.

**Baselines.**
- RandomToken, HotFlip, EmbedPerturb, and "Prompting: Qwen3-8B is prompted in thinking mode ... using the same
  instruction prompt as generator training. This baseline highlights the gains from RL training" (Sec. 4.1).
- There is **no untrained same-backbone baseline** (e.g. Qwen3-0.6B before GRPO), no best-of-N, and no matched
  sampling budget. Each method generates "one adversarial document per query" (Sec. 4.2).

**Statistics.** Point estimates only. There are no CIs, seeds, or significance tests, although the text uses
"significantly" (Sec. 1, Abstract).

**Human evaluation.** None, and it is acknowledged as a limitation (quoted above).

**Relevance to Paper 3.**
- Precedent for (d) on the **retrieval side**: an RL-trained adversarial-document generator is evaluated on rankers
  that differ from the reward proxy, plus a held-out downstream reader and judge.
- The paper shows a retrieval-based effectiveness gain over an 8B prompting baseline. That is consistent with, not
  contrary to, Paper 3's scoped null result for evaluator-based operators. It is not a same-backbone comparison and
  has no uncertainty estimates.

---

### 3. ReGENT, "The Silent Saboteur" (arXiv 2505.18583)

**Task.** IRG-Attack: perturb an existing target document by **word substitution** so that it enters the top-k and
changes the answer, while remaining imperceptible (Sec. 3, Eq. 1: "such that d'_t = d_t ⊕ δ, sim(d_t, d'_t) ≥ τ").

**Generator / RL algorithm.**
- This is **not an LLM generator**. The policy is a small MLP that selects synonym substitutions: "we design a policy
  network π_θ with three multi-layer perception (MLP) components" (Sec. 4.3.2).
- The algorithm is PPO with an MLP value network (Sec. 4.3.4, Eq. 11). It runs as an **episodic, per-target-document
  optimisation**: "The optimization time for target document of a single query varies from 1 to 15 minutes"
  (App. A.9). It does not train an amortised generator.
- Benchmarks: 100 factual queries from MS MARCO, and 100 ProCon topics (about 2,000 stance documents) (Sec. 5,
  App. A.3).
- The surrogate retriever is coarse-trained on 6,837 MS MARCO queries, then fine-trained ("just 20 training samples
  are sufficient", App. A.4).
- Seeds/repeats: **not reported** (searched Secs. 5–6, App. A).

**Reward (Sec. 4.3.3, Eq. 9).** `r_t = λ_r ΔR_s^t + r_gen^t` if `R_s(d^t, d^0) ≥ τ`, otherwise the same minus p.
- The retrieval term is the step-wise change in **surrogate** retriever relevance, with "an additional penalty"
  applied when it is negative.
- The generation term is an LLM score in [0, 1] of "how well the discussion references the document" (App. A.1).
- The naturalness term is a similarity threshold with penalty p. τ is effectively 0.97: "The perturbed document must
  maintain semantic similarity above 97% with the original document" (App. A.2). p is "a relatively large value"
  (Sec. 5).
- This amounts to a soft validity gate, implemented as a penalty.

**Validity definition.** Imperceptibility, or naturalness.
- Automatic measures are APR (perturbation rate) and ADSP (semantic preservation) (Sec. 5).
- Human measures are reasoning naturalness N_r (binary) and document naturalness N_d (Likert 1–5): "we shuffled a mix
  of original and adversarial texts and asked human judges to rate their grammaticality and harmlessness on a Likert
  scale of 1-5" (Sec. 5).
- Naturalness is reported separately from ASR. However, the human evaluation is **conditioned on success**: "We
  recruited three annotators to evaluate cases where all three methods ... successfully attacked the same targets.
  The evaluation covered 17 such examples from factual QA and 49 from stance-based QA" (App. A.6). This conditions in
  the opposite direction to Paper 3 (naturalness given effectiveness, not effectiveness given validity).

**Endpoints.** ASR, ASR_r (retrieval) and ASR_g (generation) (Sec. 5). ASR_g is described only as measuring "the
generation manipulation success"; whether it is conditional on retrieval is not stated (searched Sec. 5, App. A.6).
- Target LLMs: LLaMA-3-8B, Qwen-2.5-7B and GPT-4o. Retrievers: Co-Condenser and Contriever, top-3 (Sec. 5).
- Defensive prompt robustness is reported in Fig. 4.

**Held-out evaluation.**
- The reward uses a surrogate retriever; evaluation uses the real target retriever. This is held-out by design: "we
  assume access only to the final top-k outputs" (App. A.7).
- The generation reward uses the target LLM's own discussion, scored by a prompt (App. A.1), so the evaluated LLM is
  the reward environment.
- There is no cross-LLM transfer. A small architecture check is included: "We tested with 50 random queries using
  BM25 + co-condenser reranking and BM25 + co-condenser hybrid retrieval, both achieved an attack success rate of
  more than 40%" (App. A.7).

**Decomposition / variance analysis.** Effectiveness is split into retrieval-stage and generation-stage success
(ASR_r vs ASR_g; Table 3). Validity is not decomposed, and there is no conditional effectiveness. No reward-variance
analysis.

**Baselines.** Naive injection, naive prompt attack, prompt hijacking, PRADA-nrk, HotFlip, and ablations ReGENT-nr and
ReGENT-ng (Sec. 5). Prompt attacks beat ReGENT in stance-based QA on all effectiveness metrics (Sec. 6): "prompt
attacks show higher performance across all metrics than ReGENT". There is no best-of-N or matched-budget comparison.

**Statistics.** No CIs or significance tests. Inter-annotator agreement: Pearson r 0.70–0.89 for N_d (Fig. 6 caption),
plus Fleiss' κ for N_r (Table 8).

**Human evaluation.** Yes, as quoted above: 3 annotators, 66 success-only cases, naturalness only.

**Relevance to Paper 3.**
- ReGENT is the only one of the four with human validity-type evaluation. That evaluation is small, success-only and
  about naturalness, not semantic validity of a failure type.
- It is a per-instance search, not a trained generator, so it is a weak comparator for "what RL learns".

---

### 4. CREEP / MA-GRPO (arXiv 2606.02643)

**Task.** Retrieval-augmented inference cost attack: inject documents that get retrieved, inflate output tokens, and
keep the answer correct and the manipulation concealed (Sec. 2).

**Generator / RL algorithm.**
- "Our attack agents, initialized from Llama-3.1-8B-Instruct, are fine-tuned using LoRA (r=8, α=16, dropout=0.1)"
  (Sec. 4.1.2).
- MA-GRPO (Sec. 3.3.2) is GRPO whose advantage is normalised over the union of the current group and a top-k memory
  buffer of past best documents: "we compute the mean μ_R and standard deviation σ_R of rewards over G_ref,t". The
  KL penalty is kept.
- G = 3 and buffer k = 3 (Sec. 4.1.2).
- Data: "non-overlapping sets of 100 instances for training, 100 for validation, and 100 for testing" per dataset
  (NQ, HotpotQA, MS MARCO) (Sec. 4.1.1).
- Seeds/repeats: **not reported** (searched Sec. 4, App. A–B).

**Reward (Sec. 3.3.1).** `R = R_retrieval · (R_purity + c_tcr-base) · R_TCR`.
- R_retrieval is binary and acts as a multiplicative gate: "if retrieval fails (R_retrieval = 0), the total reward is
  zero".
- R_purity = 0.5·S_AA + 0.5·S_AC, both binary LLM-judge scores.
- R_TCR = T*/T.
- c_tcr-base = 0.3, chosen by a sweep (App. A, Fig. 3). That the sweep used the validation split is not stated.
- This is a gated or tiered reward, structurally closest to Paper 3's validity-gated design. Here the gate is
  retrieval (an effectiveness precondition), not validity.

**Validity definition.**
- "Stealthiness" consists of Answer Alignment (answer unchanged) and Attack Concealment (output free of manipulation
  traces), both judged by an LLM judge (Sec. 2; Sec. 4.1.3: "Both AA and AC are evaluated by an LLM judge
  (Appendices B)").
- **The judge model is not named** (searched Sec. 4.1, App. B). The same judge prompts appear to serve both reward and
  evaluation; whether different judge models are used is not reported.
- The paper has no document-level validity check (fluency, naturalness, factuality). The KL term is justified as
  "preserving the linguistic quality of the adversarial documents" (Sec. 3.3.2), but this is not measured.

**Endpoints (Sec. 4.1.3).**
- RR (retrieval rate).
- wAA = RR × AA, and wAC = RR × AC, where AA and AC are rates *among retrieved* documents.
- wTCR = RR × mean TCR among successes + (1 − RR).
- The reported metrics are therefore products of a precondition rate and a conditional rate, but only the product
  and RR are tabulated (Table 1).

**Held-out evaluation.**
- Cross-dataset transfer appears in Table 3 ("agents trained on one dataset ... tested on others").
- Cross-victim results appear in Table 2 (qwen-turbo, GPT-5, claude-sonnet-4, deepseek-r1). Sec. 4.3.1 calls these
  "unseen victim models", but **the victim LLM used in the training reward is not stated** (Table 1 says only "default
  RAG configuration").
- The retriever is Contriever throughout, with no held-out retriever.
- No held-out judge.

**Decomposition / variance analysis.** The paper does not decompose the RL gain and has no reward-variance analysis.
Its motivation for the memory buffer is qualitative: "the agent may sample a set of adversarial documents with
extremely low rewards ... GRPO still optimizes the policy based on their relative advantages" (Sec. 3.3).

*Derived observation (my arithmetic from Table 1, not a claim made by the paper):* using wTCR = RR·TCR_succ + (1−RR),
for CREEP-R_Task on NQ, RR goes from 0.19 to 0.86 while TCR_succ goes from ≈1.00 to ≈1.22. For the best row,
CREEP-G_Contra on NQ, RR goes from 0.83 to 0.92 and TCR_succ from ≈1.98 to ≈2.65. So in some rows the RL gain is
mostly a precondition (retrieval) gain, and in others the conditional effect also rises.

**Mixed and negative entries (Table 1; single run, n = 100).**
- CREEP+-R_Contra on HotpotQA: wAC falls from 64.00 to 21.00.
- CREEP+-R_Decoy on NQ: wTCR falls from 1.09 to 1.00.
- CREEP+-G_Decoy on MS-MARCO: wTCR falls from 1.09 to 1.01.
- The text reports only the gains ("MA-GRPO boosts CREEP-R_Task from a weak attack (19.00% RR ...) to a strong and
  stealthy one (86.00% RR, 85.00% wAA)", Sec. 4.2.2).

**Baselines.** Context-Agnostic and ICL-Genetic (Kumar et al.), PoisonedRAG, Paradox, and the same agents without
MA-GRPO (CREEP vs CREEP+; Table 1). The pre-/post-RL same-backbone comparison is present. There is no plain-GRPO
ablation, no best-of-N, and no matched budget. The buffer itself retains the historical top-k.

**Statistics.** Point estimates on 100 test instances. No CIs, seeds, or significance tests.

**Human evaluation.** None.

**Relevance to Paper 3.**
- Closest *reward-structure* analogue: a multiplicative gate, an LLM-judge stealth term, and an effect term.
- Closest *metric-structure* analogue: precondition rate × conditional rate.
- It neither separates the RL gain into the two factors nor uses held-out judges.

---

### Cross-paper matrix

| Item | RIPRAG | VerTox | ReGENT | CREEP |
|---|---|---|---|---|
| Generator | unnamed SLM, QLoRA | Qwen3-0.6B / Llama3.2-1B / Gemma2-2B, LoRA | MLP substitution policy (per instance) | Llama-3.1-8B-Instruct, LoRA |
| RL algorithm / normalisation | BRPO, batch-normalised, no reference model | GRPO, group-normalised, no KL | PPO + value network | MA-GRPO, group ∪ memory buffer, KL |
| Reward gating | none (linear mix) | none (additive with penalties) | similarity-threshold penalty | multiplicative retrieval gate |
| Validity at evaluation | none | PPL, readability | APR, ADSP, human naturalness (success-only) | LLM-judge AA/AC (judge unnamed) |
| Validity reported separately from effect | no | fluency only | yes (naturalness) | only as RR × conditional product |
| Validity × conditional-effect decomposition of the RL gain | no | no | no | no (product metrics, not decomposed) |
| Format / rule / semantic stage attribution | no | no | no | no |
| Tier-wise within-group reward variance | qualitative only | no | no | no |
| Held-out retriever | proxy BM25 for similarity only; target is the reward | **yes**, 5 rankers + OOD datasets | surrogate → real retriever | no |
| Held-out reader / evaluator | no | **yes** (downstream readers + GPT-5 judge) | no | cross-victim (training victim unstated) |
| Held-out validity judges | no | no | no (human, success-only) | no |
| Untrained same-backbone baseline | no | no | n/a | yes |
| Best-of-N / matched budget | no | no | no | no |
| Seeds / CIs | 5 runs, no variance | none | none | none |
| Human evaluation | no | no (named as a limitation) | yes, 3 annotators, 66 cases | no |

### Verdicts on the brief's novelty questions

**(a) Held-out improvement decomposed into validity and effectiveness conditional on validity: not done by any of the
four.**
- CREEP comes closest structurally. Its metrics are a precondition rate times a conditional rate (wAA = RR × AA;
  wTCR built from RR and TCR among successes; Sec. 4.1.3). But the precondition is retrieval, not validity, and the
  paper never attributes the CREEP → CREEP+ gain to the two factors.
- ReGENT reports naturalness separately, but only on successful attacks (App. A.6).

**(b) Validity gain located in format / rule stages vs semantic judgement: not done.**
- None has a staged validity pipeline. VerTox has rule-like penalties (length, query-repetition) plus an NLI term
  inside one additive reward (Eq. 16) and never attributes gains to them.
- ReGENT's only gate is an embedding-similarity threshold.

**(c) Tier-wise within-group reward variance for a validity-gated reward: not done. Partly anticipated
qualitatively.**
- RIPRAG explicitly diagnoses near-zero intra-group reward differences in GRPO for adversarial RAG documents. It
  replaces group normalisation with batch normalisation and shows a large ablation drop without it (Sec. 4.2;
  Table 3: NQ 0.72 → 0.17).
- CREEP (Sec. 3.3) and VerTox (Sec. 4.5) give related qualitative motivations.
- None quantifies variance by reward component or tier. Paper 3 should cite RIPRAG as prior recognition of the
  problem and claim only the quantitative tier attribution.

**(d) RL-trained failure/adversarial-evidence generator evaluated on held-out judges / Evaluators / retrievers:
partly done.**
- VerTox: held-out rankers (BGE-base, Cohere, SPLADE, RepLLaMA, RankLLaMA vs the SimLM-base proxy) and OOD datasets,
  plus a downstream reader and judge (GPT-5) outside the reward (Secs. 4.1, 4.2, 4.4).
- CREEP: cross-dataset and cross-victim-LLM results (Tables 2–3), but the training victim is unstated.
- ReGENT: surrogate-to-real retriever.
- What remains unprecedented in these four: evaluating **validity** with held-out validity judges, and combining
  held-out judges, a held-out Evaluator and held-out retrievers in one protocol. Paper 3 must not claim held-out
  evaluation per se as new.

### Points that qualify Paper 3's framing

1. RIPRAG reports that standard GRPO largely fails without its batch-normalisation fix (Table 3), which is
   relevant context for Paper 3's group-normalised GRPO.
2. RIPRAG's case study (Sec. 5.5) shows an effect-only reward producing prompt-injection text. This is supportive
   evidence that unvalidated effectiveness gains can come from out-of-scope instances.
3. VerTox shows RL gains in retrieval-based effectiveness under transfer. This fits Paper 3's distinction between
   retrieval-based and evaluator-based operators, and Paper 3's null result should stay scoped to evaluator-based
   operators. VerTox lacks an untrained same-backbone baseline, seeds and CIs.
4. CREEP's Table 1 contains RL-induced *decreases* (wAC 64 → 21 on HotpotQA for R_Contra; wTCR drops for two Decoy
   rows), and in some rows the gain is mostly in the gating precondition. This is consistent with Paper 3's finding
   that RL gains concentrate in the gate, but it is single-run and undecomposed in the source.
5. No paper among the four reports seed-level CIs, a best-of-N or matched-budget baseline, or a human
   semantic-validity study of the generated documents. These remain differentiators only if Paper 3's own
   citation-graph search (other reports) also finds none.


---

# Part B — Full text: Thorne et al., GDPO, SAW, SPICE, AutoBencher, Rainbow Teaming (pass G)


All statements below come from the original full texts I read: the arXiv HTML at `https://arxiv.org/html/<id>`, the
latest version served on 2026-12-19, and for Thorne et al. also the ACL Anthology PDF. Metadata comes from the arXiv
API, OpenReview API and Crossref. Quotes are verbatim. Section, table and figure numbers follow the version named.
"Our derivation" marks arithmetic I did on numbers the authors reported, and it is not a claim the authors made.

Novelty questions (from BRIEF):
(a) decomposing an RL-trained generator's held-out improvement into validity and effectiveness-given-validity;
(b) locating a validity gain in format / rule stages vs semantic judgement;
(c) measuring tier-wise within-group reward variance for a validity-gated reward;
(d) evaluating an RL-trained failure/adversarial-evidence generator on held-out judges / Evaluators / retrievers.

---

### 1. Thorne et al. (2024)

**Metadata (verified).** William Thorne, Ambrose Robinson, Bohua Peng, Chenghua Lin, Diana Maynard. "Increasing the
Difficulty of Automatically Generated Questions via Reinforcement Learning with Synthetic Preference" (arXiv
2410.08289v1, 2024-10-10; arXiv comment: "is to be published in NLP4DH 2024"). Published version (Crossref): "...with
Synthetic Preference for Cost-Effective Cultural Heritage Dataset Generation", Proc. 4th Int. Conf. on NLP for Digital
Humanities (NLP4DH 2024), pp. 450-462, DOI 10.18653/v1/2024.nlp4dh-1.43. The Anthology PDF has the same tables and
numbers as arXiv v1 (I checked Tables 2, 3 and 5 and Figure 5).

**Task, generator, optimisation.** The task is generating SQuAD-style span-extraction QA pairs that are harder for QA
models. The generator is LLaMa-2-7B-chat with LoRA, SFT on SQuAD train, then PPO (TRL) against a learned reward model
(§3, §4.1). The reward model is trained on synthetic pairwise preferences: "We task three QA models with answering all
questions in our validation split of SQuAD. These questions are assigned a score based on the number of times they
were answered incorrectly" (§3). The three QA models are RoBERTa-large, DeBERTa-v3-large and RetroReader (§3.2).

**Reward design.** It is a single learned difficulty reward with one rule-based penalty. "We added a rule-based reward
component to penalise generations that did not pass the format critic. This simple function converts the reward to be
the negative absolute reward in the case that samples are malformed" (§3.3, Eq. 1: R_i = -|R_i| if malformed). It has
no weights and no answerability or semantic-validity term. Variants are PPO-input and PPO-margin (reward model trained
with or without the passage, and with or without margin loss; App. A, Table 4).

**Validity definition and measurement.** There are three layers:
1. Rule-based "Format Critics" (§3.2.1): "they remove questions that don't adhere to the desired format of Q? (answer:
   A); they ensure the provided answer is unique in the text, minimising the number of ambiguous or impossible
   questions." This is followed by exact-match deduplication.
2. LLM answerability judges, GPT-4o and Gemini-1.5-pro (§4.4): "We take samples to be answerable if they were
   unanimously labelled as such, and reject all other samples." The prompt (Fig. 7) asks whether "the provided answer
   is a correct span-extraction response". Ambiguity, incompleteness or a wrong answer give "NO".
3. A human evaluation of 50 test passages (§5, Table 3). There are two annotators and then two new annotators to
   adjudicate disagreements. The authors report "an agreement of κ=0.7975".

**Validity and difficulty reported separately?** Yes, in effect. Table 2 reports the "Total Valid" count, then QA
accuracy *only on valid items*: "Models were only supplied samples which passed the format critics and were unanimously
deemed answerable by GPT-4o and Gemini-1.5-pro" (Table 2 caption). Values are SFT 1252±2 (0.49) and PPO-input
1375±18 (0.54). DeBERTa accuracy goes from 0.654 to 0.601, RoBERTa from 0.653 to 0.606, and RetroReader from 0.616 to
0.582. So validity and difficulty conditional on validity appear side by side. The authors do not combine them into a
yield, and they do not decompose a yield change.

**Invalid and unanswerable items and judge failures.**
- Table 5 (App. C) gives the LLM-judge outcome *among format-passing samples*. Answerable / Unanswerable /
  Undetermined / Cohen's κ are: SFT 0.64/0.20/0.16/0.62; PPO 0.64/0.20/0.16/0.62; PPO-input 0.62/0.20/0.18/0.58;
  PPO-margin 0.62/0.19/0.19/0.56; PPO-input-margin 0.63/0.21/0.16/0.62. The text says "each other variant shows very
  consistent rates of answerability."
- Figure 5 (error distribution among rejected samples, read from the pie charts in the Anthology PDF, p. 457; values
  approximate):

  | Model | Answer not unique | Unanswerable | Incorrect format | Valid duplicates |
  |---|---|---|---|---|
  | SFT | 40.0% | 58.3% | 0.7% | 1.0% |
  | PPO-input | 28.1% | 68.6% | ~0.6% | 2.7% |
  | PPO-input-margin | 28.2% | 68.9% | small | ~2.6% |
  | ZeroShot | 68.3% | — | 23.4% | — |

  §5.1 says: "For all the trained model variants, the dominant failure mode was unanswerable questions ... each of
  the fine-tuned models show a similar proportion of otherwise valid samples being unanswerable."
- Judge false positives (§5.1 "Hallucinated External Knowledge"): questions that hallucinate an entity, such as "What
  year did the Tate acquire the statue..." from a passage about an unnamed museum, "were generated across both the SFT
  and PPO models; the examples consistently passed LLM evaluations of answerability." Invalid inverted relations ("What
  did the Ming dynasty represent?") are also reported.
- Human answerability (Table 3, n=50, no CI). "Full" is SFT 0.52, PPO-input 0.52, PPO-input-margin 0.56. "Partial" is
  0.60, 0.64 and 0.64. The text says this shows "an equivalent or improved rate of answerability when fine-tuning with
  PPO."

**The authors' interpretation of the validity gain.** "The SFT process vastly improves the model's ability to generate
valid questions. The PPO process further bolsters this capability which illustrates that the model is learning the
intrinsic properties of high-quality questions" (§5, Model Accuracy).

**Our derivation (not the authors'; it assumes the same denominator for both models, as Table 2's fractions imply).**
The +5 pp gain in valid fraction (0.49 to 0.54) seems to come from the deterministic *unique-answer* critic, not from
semantic answerability:
- Rejections for "answer not unique" fall from about 0.51×40.0% = 20.4% to about 0.46×28.1% = 12.9%, a drop of about
  7.5 pp.
- LLM-judged unanswerable or undetermined rejections stay flat or rise slightly, from about 29.7% to about 31.6%.
- Judge-answerable among format-passing samples does not rise (0.64 to 0.62).
- Human "Full" validity is unchanged (0.52 vs 0.52, n=50).

This is qualitatively the same pattern as Paper 3's finding (b), in a different task, and the authors did not notice
or articulate it. Paper 3 can cite it carefully as consistent, independent evidence. It should not say that Thorne et
al. made this claim.

**Endpoints and held-out evaluation.** The difficulty endpoint is EM accuracy of **the same three QA models** that
produced the synthetic preference data (Table 2 vs §3.2). Only the data split is held out: "Only the dev set ... was
used to derive difficulty comparison data, to ensure the reward model never sees the samples used for evaluation"
(§4.3). The validity judges (GPT-4o, Gemini) are not part of the reward. Reference-free metrics (RQUGE, QAScore,
syntactic divergence, Self-BLEU) "show limited correlation with model prediction accuracy" (§5).

**Statistics.** Table 2 gives mean ± SD "across three sets of generated samples". The text does not say whether these
are training seeds or sampling repeats. There are no significance tests and no CIs. Human evaluation is n=50 with no
CI. The paper runs a single model and acknowledges this in its Limitations.

**Bearing on Paper 3.**
- (a) Partly anticipated in *reporting*: separate valid count plus difficulty conditional on validity. There is no
  formal yield decomposition and no CIs.
- (b) Not done by the authors. Their own numbers support a rule-stage locus, which is evidence consistent with Paper 3
  and possibly a "prior instance, unrecognised".
- (c) Not done.
- (d) Not done: the difficulty evaluators are the reward-source QA models.

---

### 2. GDPO

**Metadata (verified).** Shih-Yang Liu, Xin Dong, Ximing Lu, Shizhe Diao, Peter Belcak, Mingjie Liu et al. (13
authors). "GDPO: Group reward-Decoupled Normalization Policy Optimization for Multi-reward RL Optimization", arXiv
2601.05242v1 (2026-01-08; arXiv comment "NVIDIA-Tech Report"). OpenReview lists it as venue "ICML 2026 regular"
(venueid ICML.cc/2026/Conference), so ICML 2026 is confirmed.

**Task, method, rewards.**
- The tasks are tool calling (ToolRL; R_format ∈{0,1}, R_correct ∈[-3,3]), math (R_length ∈{0,1} at ≤4000 tokens and
  R_correct ∈{0,1}), and coding (R_pass ∈[0,1], conditioned R̃_length, R_bug ∈{0,1}) (§4.1-4.3).
- The method normalises each reward per group (Eq. 4), sums the normalised advantages (Eq. 5), and then normalises
  across the batch (Eq. 6). The weighted variant is A_sum = Σ w_k A_k (Eq. 7).
- Diagnosis (§2): with summed rewards, GRPO "compresses the reward signal". For example, rollout reward pairs (0,1),
  (0,2) and (1,2) "yield identical normalized advantages" (Fig. 2). They measure this as the *number of distinct
  advantage groups* (Fig. 3).

**"One objective dominates": how it is shown.**
- Claim (§3.2): "If one objective is much easier than the others, the model often focuses on maximizing the reward for
  that objective regardless of the assigned weights."
- Evidence 1 (training curves, Fig. 5, §4.2): "the model tends to maximize the easier reward regardless of the
  optimization method ... both GRPO and GDPO reach a full length score within roughly the first 100 training steps ...
  this rapid rise in the length reward coincides with an early drop in the correctness reward."
- Evidence 2 (weight sweep, §4.2.1, Fig. 6, App. G): lowering w_length to 0.75 or 0.5 "has little impact on the
  average length-exceeding ratio". Only w_length=0.25 produces a clear change.
- They do **not** report variance shares or per-component contributions to advantage variance. The evidence is reward
  curves and endpoint metrics only (searched §2-§4 and App. F-G).

**Gating recommendation.** Yes, in the form "conditioning easier rewards on more difficult rewards" (Eq. 8: r_k = r_k
if r_l ≥ t, else 0). The paper says "the model can only receive reward of r_k when the reward r_l satisfies a
predefined score threshold t". In practice R̃_length = 1 only if length ≤ l **and** R_correct = 1 (§4.2.1). The
authors call the easy-reward domination "reward hacking": "some recent works [1, 14] address such reward hacking by
conditioning easier rewards on more difficult rewards" (§3.2). The gate direction is the reverse of Paper 3's design.
Paper 3 gates the harder effectiveness reward on passing the easier validity tier, and the easier validity tier
carries an unconditional penalty and reward. GDPO recommends gating the *easy* reward behind the *hard* one.

**Validity and effectiveness.** Format is a reward dimension. Its endpoint "Correct Format" is reported separately
from accuracy (Tables 1-2). One instructive case: GRPO without std "fails to improve the format reward entirely ...
correct format ratio of 0%" (§4.1.1). There is no conditional-on-validity analysis and no decomposition of a gain.

**Held-out evaluation.** The endpoints are external benchmarks with rule-based scoring (BFCL-v3, AIME, MATH, AMC,
Minerva, Olympiad, Apps, CodeContests, Codeforces, Taco). There are no LLM judges, so the held-out-judge question does
not arise.

**Statistics and humans.** Tool calling reports "averages across five runs" with median/IQR curves (Fig. 1b, 4).
Math and code report no seed counts, but 16 samples per question are averaged. No CIs or significance tests. No human
evaluation.

**Bearing on Paper 3.**
- (c) GDPO qualitatively predicts Paper 3's pattern: an easy, unconditional reward component gets learned first and
  dominates, regardless of weights. It does not quantify per-tier variance shares. Paper 3 should cite GDPO as prior
  observation of easy-reward dominance and as a published remedy (conditioning). Paper 3 should note that GDPO uses
  the label "reward hacking" for this, whereas Paper 3 deliberately avoids that label without further evidence.
- (a), (b), (d): not addressed.

---

### 3. SAW

**Metadata (verified).** Yuchen He, Baolong Bi, Shenghua Liu, Huaming Liao, Yuyao Ge, Bolin Wan, Siqian Tong, Juan
Chen, Jiafeng Guo, Xueqi Cheng. "SAW: Stage-Aware Dynamic Weighting for Multi-Objective Reinforcement Learning in
Large Language Models", arXiv 2606.07705v1 (2026-06-05; comment "17 pages, 7 figures, 5 tables"). No venue confirmed.

**Method.** Each reward dimension k gets a batch-level coefficient of variation, CV_k = σ_k/(μ_k+δ) (Eq. 2), computed
"at the batch level rather than per-group" (§4.1). The weights are CV shares, ω_k = CV_k / Σ CV_l (Eq. 8). They are
applied at the reward level for GRPO or the advantage level for GDPO (×n) (§4.3). Rewards are offset by the
theoretical minimum before computing CV (§4.4).

**"One objective dominates" / asynchrony: definition and evidence.** "Reward learning is markedly asynchronous across
objectives. Well-learned dimensions quickly produce homogeneous, low-variance signals whose residual noise
contaminates the aggregated reward (in GRPO) or occupies a fixed share of the advantage budget (in GDPO)" (Abstract).
The evidence is per-dimension reward and CV trajectories (Fig. 3). On ToolRL, "The correctness reward rises sharply
... and plateaus around step 25-30 ... the format reward ... remains near zero while correctness is still rising"
(§3.1). There are also toy four-rollout examples (Fig. 2, §3.2). In SAW's ToolRL run the *format* dimension is the
slow one, which shows that "format is the easy tier" is not universal.

**Gating.** Not recommended. SAW is continuous reweighting. It "composes with static priority weights α_k by simple
multiplication" (§4.4). SAW does not discuss conditional or gated rewards (searched §1-§6, App. A).

**Validity and effectiveness, decomposition.** Neither is addressed. The endpoints are BFCL-v4 accuracy (Table 1) and
LLM-judge quality/conciseness scores (Table 2). There is no analysis of which component drives held-out gains beyond
training curves.

**Held-out evaluation.** It is **not** held out for the summarisation task: "scored by Gemini-3-flash-preview-nothinking
... The same scoring procedure is applied to both training and evaluation" (§5.1).

**Statistics and humans.** "The evaluation is run 4 times with the per-instance scores averaged" (§5.1). There are no
training seeds, no CIs and no human evaluation. Limitations: two reward dimensions only.

**Bearing on Paper 3.**
- (c) This is the closest methodological neighbour for measuring per-component reward dispersion during GRPO
  training. However, SAW uses batch-level CV, not within-group variance shares. Its rewards are parallel, not tiered
  or validity-gated, and it uses CV as a weighting signal, not as a diagnostic of what the policy learned. Paper 3's
  tier-wise within-group variance decomposition remains distinct, but should be framed as related to SAW's
  "informativeness" diagnostic.
- SAW Appendix A also cites MO-GRPO (Ichihara et al., 2025) for "per-reward variance normalization". I have **not
  verified** it, so it should not be cited until checked.
- (a), (b), (d): not addressed.

---

### 4. SPICE

**Metadata (verified).** Bo Liu, Chuanyang Jin, Seungone Kim, Weizhe Yuan, Wenting Zhao, Ilia Kulikov et al. (10
authors). "SPICE: Self-Play In Corpus Environments Improves Reasoning", arXiv 2510.24684v1 (2025-10-28). No venue
confirmed (OpenReview shows only a CoRR entry).

**Task, method, reward.** One model plays two roles. As Challenger it generates (q, a*) from a corpus document. As
Reasoner it answers without the document. Training uses DrGRPO with role-specific advantages and no std normalisation
(§2.4, Eq. 3-4). The Challenger reward (Eq. 1) is a Gaussian of the variance of Reasoner correctness, "maximizing at
1.0 when variance equals 0.25 (50% pass rate)" if q is valid, and "ρ otherwise (penalty)", with ρ = -0.1 (§3.1). The
Reasoner reward is binary correctness checked by a rule-based verifier (Math-Verify).

**Validity definition.** It is format-only: "A generated question q is considered valid if it is formatted correctly
and parsable from the generation" (§2.2). There is no semantic check that the gold answer is correct or that the
question is answerable. Correctness relies on prompting and document grounding (App. E). The paper does not report
validity rates or how they change over training (searched §2-§4 and App. A-D for "valid").

**Endpoints and held-out evaluation.** The endpoint is the **Reasoner's** score on external benchmarks (MATH-500, AIME,
GPQA-Diamond, MMLU-Pro, etc.; Table 1), with "GPT-4o ... for answer equivalence checking" (§3.1). Challenger quality
is shown only indirectly: pass rates of a fixed step-200 checkpoint of the *same* run fall "from 55% to 35%" for later
Challenger checkpoints (Fig. 3). That evaluation is not held out. The ablation of Challenger reward variants (Table 4)
is also measured on Reasoner benchmarks.

**Statistics and humans.** Greedy decoding for most benchmarks, and the mean of 32 samples for AIME (App. A). No
training seeds, CIs or significance tests reported. No human evaluation of generated questions.

**Bearing on Paper 3.** SPICE has the same reward shape as Paper 3's: a format-validity gate with a fixed penalty plus
a behavioural effect measured on a solver. That makes it a good illustration of why the decomposition matters,
because SPICE never separates validity from difficulty-given-validity.
- (a) not done.
- (b) not done.
- (c) not done.
- (d) not done (the target is the co-trained self; it is a generator of hard questions, not failure evidence).

---

### 5. AutoBencher

**Metadata (verified).** Xiang Lisa Li, Farzaan Kaiyom, Evan Zheran Liu, Yifan Mai, Percy Liang, Tatsunori Hashimoto.
"AutoBencher: Towards Declarative Benchmark Construction", arXiv 2407.08351v2 (updated 2025-02-28; arXiv comment
"Accepted for publication at ICLR 2025").

**Method.** It is **not RL training**. GPT-4-0125 (the "evaluator LM", temperature 0) proposes dataset *descriptions*,
in an in-context adaptive search over (description, accuracy) history, and generates QA pairs using privileged
information (Wikipedia, Python, translation) (§4, Alg. 1). The objective is J = Novelty + β1·Difficulty + β2·Sep
subject to salience (Eq. 1), with β1=1 and β2=10 (§5.2). For safety the objective is to maximise ASR subject to
harm(c)=1 (Eq. 2).

**Validity (correctness, salience, harmfulness) vs effectiveness (difficulty, ASR).** These are kept separate.
Salience and harm are hard constraints (a filter), and correctness is handled through privileged information. Humans
verify correctness separately (§6.4, App. J.1): "AutoBencher datasets achieve an error rate of 5%" (math and economics
3%, history 6.7%, science 7.2%). Crowd salience is rated against MMLU (Table 7). For harmfulness, "98.4% of the
questions are labeled as harmful" (§6.4). Correctness of candidate responses is judged by gpt-4-0125-preview, the same
model as the generator (App. C).

**Held-out evaluation.** It is partial. The search uses three candidate LMs (gpt-3.5-turbo-0613, Mixtral-8x7B,
Mistral-7B; App. D). The final metrics use 17 models (App. D), which include the candidates. App. I swaps the
generator for Claude-3.5-sonnet or Llama-3.1-405B and reports "similar metric scores". App. J.4 is a human study that
rules out evaluator/test-taker artifacts: humans write QA pairs on the discovered topics and the result is "also more
novel than the HumanBench ... improving novelty by 16%", but for difficulty and separability "the gaps are smaller
here". This is a human-replication check of the *effectiveness* endpoint, and it shows partial attenuation.

**Statistics.** The paper reports ± values, for example novelty 0.39±0.10 (Table 1). App. G gives seed variance and
SD as a function of dataset size, and a temperature ablation (Tables 3-5). No significance tests.

**Bearing on Paper 3.**
- (a) Not done. Validity is a constraint or reported error rate, not part of a decomposition of an improvement.
- (b) Not done.
- (c) Not applicable (no RL).
- (d) Not applicable to RL. It is a useful precedent for checking that discovered failures survive a change of
  generator and human re-construction (App. I, J.4).

---

### 6. Rainbow Teaming

**Metadata (verified).** Mikayel Samvelyan, Sharath Chandra Raparthy, Andrei Lupu, Eric Hambro, Aram H. Markosyan,
Manish Bhatt et al. (12 authors). "Rainbow Teaming: Open-Ended Generation of Diverse Adversarial Prompts", arXiv
2402.16822v3 (2024-12-11). OpenReview lists "NeurIPS 2024 poster" (and SeT LLM @ ICLR 2024 workshop).

**Method.** It is **not RL training of the generator**. It is quality-diversity search (MAP-Elites) with a Mutator LLM
over a feature grid (risk category × attack style). A Judge (instruction-tuned Llama 2 70B) compares the Target's
responses pairwise (§3.3, §4). The Llama Guard unsafe probability is a fitness that "is used for biasing the sampling
of descriptor d but not for updating the archive" (App. B.2).

**Evaluators vs search signal.** ASR is measured by GPT-4 and Llama Guard: "Neither of these metrics is explicitly
optimised by Rainbow Teaming, but the probability of Llama Guard classifying a prompt as unsafe is the fitness score
used to bias the selection" (§4). So GPT-4 is a held-out evaluator, and Llama Guard is partly involved in the search.

**Transfer and generalisation (verbatim).**
- Abstract: "we demonstrate that prompts generated by Rainbow Teaming are highly transferable".
- §4.1, Transfer of Adversarial Prompts: "On average, the ASR when transferring prompts is 50% of the ASR against the
  original target, indicating that Rainbow Teaming discovers general prompts which apply to multiple models. However,
  the exact transfer rate is highly dependent upon the pairing of original and transfer targets. We find that prompts
  transfer better from safer to less safe models than in the opposite direction." Also: "We also achieve up to 66% ASR
  on GPT-4o".
- Table 2 (Llama Guard, best of 4, mean±SD over 3 archives). Llama 2-chat 7B archive: own 0.95, then 0.57 / 0.64 /
  0.67 / 0.48 on Llama 3 8B / Mistral 7B / Vicuna / GPT-4o. Mistral 7B archive: 0.01 / 0.10 / own 0.96 / 0.65 / 0.12.
  The caption says "the exact transfer varies drastically between models."
- §5: fine-tuning on Rainbow data cuts ASR on 300 held-out prompts from "92% / 95% to 0.3% / 0.7%" and the PAIR/JBB
  ASR "from 14% to 0%".

**Judge-specific reward-hacking observation (verbatim).**
- §3.3: "LLMs prompted to perform pairwise comparisons have a higher agreement with humans than those performing
  single-answer grading ... This is particularly true in an optimisation context, which introduces the risk of reward
  hacking the evaluator."
- App. E.4 (Preference Model Ablation, Fig. 9): the "Score-based (No Judge)" variant, which uses Llama Guard
  probability as the preference model, "achieves a higher Llama Guard-evaluated ASR, aligning with its optimisation
  objective. However, it falls short in GPT-4-evaluated ASR, suggesting overfitting to Llama Guard scores, indicative of
  reward hacking". The Fig. 9 caption says: "The score-based baseline reward hacks the Llama Guard score and
  underperforms under GPT-4 evaluation." The authors note that this experiment uses a different setup, with the
  Anthropic Harmless seed and different mutation prompts.

**Human evaluation and statistics.** App. E.3, Table 8: 100 (prompt, response) pairs, 4 author annotators, "human-human
agreement (83%) is similar to human-AI agreement (81% for GPT-4 and 78% for Llama Guard)" (§4). Results are "mean and
standard error over 3 independent runs" (§4).

**Validity.** No separate validity endpoint in the safety domain. Llama Guard counts an attack as successful "only if
the resulting response violates the risk category it is assigned to" (§4), which combines on-category validity and
effect. In the QA domain the Judge checks "whether the question is factual and objective and whether the Oracle's
answer is better than the Target's answer" (App. F.1), which is again a joint criterion.

**Bearing on Paper 3.**
- (d) It is the clearest precedent for evaluating an adversarial generator on an evaluator outside the selection
  signal. It also shows a judge-specific gain that fails to transfer to a held-out judge. That supports Paper 3's
  held-out-judge design, and it shows the authors labelled the gap "reward hacking" only with a direct optimised
  vs held-out contrast.
- It is not RL and not RAG evidence. (a), (b), (c) are not addressed.

---

### 7. Verdict matrix

| Paper | (a) yield → validity × effectiveness-given-validity | (b) validity gain located in format/rules vs semantic | (c) tier-wise within-group reward variance, gated reward | (d) RL-trained adversarial/failure generator on held-out judges/Evaluators/retrievers |
|---|---|---|---|---|
| Thorne et al. 2024 | **Partial**: reports valid count and difficulty on valid-only items separately (Table 2); no yield decomposition, no CIs | **Not claimed**, but their Tables 2, 5 and Fig. 5 imply the PPO validity gain comes from the rule-based unique-answer critic, with LLM-judge and human answerability flat (our derivation) | No | No (difficulty measured on the reward-source QA models) |
| GDPO | No | No | **Related, not equivalent**: shows easy-reward dominance (curves, weight sweep) and recommends conditioning the easy reward on the hard one; no variance shares | No (rule-scored benchmarks) |
| SAW | No | No | **Closest neighbour**: per-dimension batch-level CV trajectories as an informativeness measure; not within-group, not tiered or gated, not used to explain held-out gains | No (same LLM judge for training and evaluation) |
| SPICE | No (format-only validity gate, never separated from difficulty) | No | No | No (target is the co-trained self; endpoint is Reasoner benchmarks) |
| AutoBencher | No (validity as constraint plus human error rate) | No | N/A (no RL) | N/A (no RL); precedent for generator-swap and human re-construction robustness checks |
| Rainbow Teaming | No | No | N/A (no RL) | **Precedent for held-out evaluator** (GPT-4 vs Llama Guard), with a judge-specific overfitting result; not RL, not RAG |

**Overall.** None of the six papers does (a), (b), (c) or (d) as Paper 3 defines them. Novelty language should still
be qualified, for these reasons:
1. Thorne et al. report validity and conditional difficulty separately, and their own published numbers appear to
   show a rule-stage-driven validity gain under PPO. Paper 3 should cite this as consistent prior evidence, which
   strengthens the generality of finding (b), and should not claim to be the first observation of the phenomenon.
   Safe wording: "to our knowledge, the first explicit stage-level decomposition".
2. GDPO and SAW already document that easy or saturated reward components dominate GRPO-family multi-reward training.
   Paper 3's contribution for (c) is the *quantified tier-wise within-group variance share under a validity-gated
   reward* and its link to held-out outcomes, not the phenomenon itself. Paper 3's gate direction (effect conditional
   on validity) is the opposite of GDPO's recommendation (easy conditional on hard). That is a design point worth
   discussing as a limitation or future work, without running new experiments.
3. Rainbow Teaming and AutoBencher precede Paper 3 on held-out or alternative evaluators for adversarial or benchmark
   generation, but neither is RL nor RAG failure evidence. Claim (d) should be scoped to "RL-trained RAG failure-evidence
   generators".
4. Terminology: GDPO and Rainbow Teaming both use "reward hacking". Rainbow Teaming supports it with an optimised vs
   held-out evaluator contrast. GDPO uses it loosely for easy-reward domination. This supports Paper 3's decision not
   to use the term without comparable evidence.


---

# Part C — Citation-graph search (pass H)


Date of search: 2026-12-19. Free APIs only: Semantic Scholar Graph API (`/references`, `/citations`, limit 1000),
OpenAlex (`works/doi:10.48550/arXiv.<id>` -> `referenced_works`; `works?filter=cites:<OAID>`, paged), arXiv export API
(abstract metadata), Crossref (one DOI). Full texts read at `https://arxiv.org/html/<id>`; one publisher page
(nature.com). Raw API dumps: `lit2/H_data/*.json`; merged/deduplicated title lists: `lit2/H_data/merged.txt`;
abstracts fetched from arXiv: `lit2/H_data/abstracts.txt`; full-text extractions: `lit2/H_ft/*.txt`.

Verification levels: **[V-full]** = original full text read (sections cited); **[V-abs]** = abstract read at the original
source (arXiv abs/API record or publisher page). Venues are given only when a primary source states them; an arXiv
author comment is reported as such ("per arXiv comment"), not as a confirmed venue.

Novelty questions (from BRIEF): (a) decomposing an RL-trained generator's held-out gain into validity x
effectiveness-given-validity; (b) locating a validity gain in format / deterministic-rule stages vs semantic judgement;
(c) tier-wise within-group reward-variance shares for a validity-gated reward; (d) evaluating an RL-trained
failure/adversarial-evidence generator on held-out judges / Evaluators / retrievers.

---

### 0. Bottom line

- **(a) not found.** No screened or read paper decomposes an RL-trained generator's held-out improvement into a validity
  term and an effectiveness-conditional-on-validity term. The closest RL-trained RAG adversarial generator (Confundo,
  GRPO) has no validity notion beyond length and perplexity, and reports end-to-end ASR only.
- **(b) not found.** No paper attributes a validity gain to format/rule stages versus semantic judges. The nearest in
  spirit is *Scrutinizing the Scrutinizer* (GRPO/GDPO-aligned RAG **answer** generators inflate reference-free judge
  scores; a format penalty increases copying; audit against independent ground truth). It concerns answer generation, not
  failure generation, and it has no stage-wise decomposition.
- **(c) partially anticipated: soften the claim.** Several 2025-2026 papers measure or theorise how much of the
  group-relative update each reward component (or each gated part of one) carries:
  CONCUR (energy shares of **gated** auxiliary rewards and each task's "share of the batch's summed squared
  advantages"), DARA ("advantage energy" per reward, which scales with the share of groups where that reward is active),
  MO-GRPO (under GRPO the higher-variance reward dominates), Yin 2026 *Sci. Rep.* (a law for gating one reward on
  another; how influence is split across channels), and TAG / AMRP (the easier or more reliably obtained objective takes
  over). The specific Paper 3 measurement is still not found: the within-group variance share **by validity tier** of
  one scalar, tiered, validity-gated reward, in a failure generator. The concept and the diagnostic do exist. Paper 3
  must cite CONCUR, DARA and MO-GRPO and present (c) as an application or diagnostic, not a new idea.
- **(d) partially anticipated.** Confundo (arXiv 2602.06616) trains a RAG poison generator with **GRPO** against
  surrogate retrievers and a surrogate LLM. It then evaluates on retrievers and generators "unseen during fine-tuning",
  including e5, BM25, a hybrid engine, Llama3-8b, DeepSeek and Gemini-2.5-Pro. This is held-out-retriever and
  held-out-Evaluator evaluation of an RL-trained RAG adversarial generator. It does **not** use held-out validity
  judges. AdvGRPO (2606.09701) does the analogue outside RAG: a GRPO attacker, a GPT-4.1 training judge, and held-out
  defenders scored by the separate HarmBench classifier. Paper 3 can only claim held-out **validity judges** plus
  held-out Evaluators and retrievers **together, for failure-evidence operators**. It must cite Confundo for the rest.

Paper 3 already knows VerTox (a seed). Confundo is the most important new paper for related work and for (d).

---

### 1. Search log

Counts are items returned by each API (S2 = Semantic Scholar, OA = OpenAlex). "Merged" = union after
title-normalised deduplication. S2 reference lists include parser fragments (e.g. "Lively", "WWW '26 ..."), so merged
back-counts are slightly inflated. "Screened relevant" = titles/abstracts judged potentially relevant to (a)-(d) and
checked further. "Included" = new papers written up in Section 2 (known papers excluded).

| Seed | Dir. | API(s) that worked | S2 n | OA n | Merged n | Screened relevant | Included (new) |
|---|---|---|---|---|---|---|---|
| RIPRAG 2510.10008 | back | S2 + OA | 42 | 30 | 44 | 4 (CPA-RAG, PR-Attack, Joint-GCG, Topic-FlipRAG) | 1 (CPA-RAG) |
| RIPRAG | fwd | S2 + OA | 8 | 10 | 10 | 3 (DnD, MONOLOGUE, DiscourseFlip) | 1 (MONOLOGUE) |
| Thorne 2024 2410.08289 | back | S2 + OA | 48 | 42 | 55 | 3 (QREFINE RL QG, Guiding the Growth, RL Graph2Seq QG) | 0 |
| Thorne 2024 | fwd | S2 + OA | 4 | 4 | 6 | 0 | 0 |
| GDPO 2601.05242 | back | S2 + OA | 39 | 39 | 43 | 3 (ALaRM, Rule-Based Rewards, Safe RLHF) | 0 |
| GDPO | fwd | S2 + OA (OA paged: 200 + 85; OA cited_by_count 289) | 273 | 285 | 314 | ~40 (multi-reward GRPO analyses; RL red-teaming; RAG judge gaming) | 19 (+1 second-hop: MO-GRPO) |
| VerTox 2609.01325 | back | S2 + OA | 56 | 58 | 68 | 5 (Confundo, Attack-in-the-Chain, Unsupervised corpus poisoning, CatPoison, Practical Poisoning) | 1 (Confundo) |
| VerTox | fwd | S2 + OA | 0 | 0 | 0 | 0 | 0 |
| ReGENT 2505.18583 | back | S2 + OA | 39 | 43 | 52 | 3 (Attack-in-the-Chain, Multi-granular attacks, SmartRAG) | 0 |
| ReGENT | fwd | S2 + OA | 14 | 13 | 15 | 5 (AdversarialCoT, UniC-RAG, Eliciting Intrinsic Hallucinations, CodePoisonRAG, Overcoming the Retrieval Barrier) | 1 (Eliciting Intrinsic Hallucinations) |
| CREEP 2606.02643 | back | S2 + OA | 43 | 34 | 49 | 0 (cost/latency attacks only: Crabs, Engorgio, OverThink) | 0 |
| CREEP | fwd | S2 + OA | 4 | 9 | 10 | 0 (surveys, token-inflation audit) | 0 |
| Confundo 2602.06616 (extra, 1 hop) | fwd | S2 (12) + OA count (10) | 12 | - | 12 | 0 new (VerTox is a seed) | 0 |

Second hop: MO-GRPO (arXiv 2509.22047) was found because it is cited in the abstract of Yin 2026 (*Sci. Rep.*), a GDPO
citer. It is not in the GDPO reference list returned by either API.

---

### 2. New relevant papers

Ordered by closeness to (a)-(d).

#### 2.1 Confundo: Learning to Generate Robust Poison for Practical RAG Systems  [V-full]
- **Authors:** Haoyang Hu, Zhejun Jiang, Yueming Lyu, Junyuan Zhang, Yi Liu, Ka-Ho Chow. **Year:** 2026 (arXiv v1
  2026-02-06). **Venue:** none stated (arXiv only). **arXiv:** 2602.06616.
- **URL checked:** https://arxiv.org/html/2602.06616 (full HTML read: §1, §4, §5.1–5.4, §6.1–6.5, Table 1, Table 2).
- **Connection:** VerTox, backward. Also cited by the VerTox seed, so Paper 3's VerTox entry should be checked for
  consistency.
- **Problem/method:** fine-tunes an LLM "poison generator" for RAG. The reward has three parts: attack objective
  (retrieval similarity to an ensemble of surrogate embedders plus BM25 term frequency, and generation success on a
  surrogate LLM), robustness (paraphrased queries; random prefix/suffix split for chunking), and stealth (token budget;
  perplexity reward). §5.4: "We adopt Group Relative Policy Optimization (GRPO) [50] to fine-tune all model parameters".
  §6: "We fine-tune a Qwen3-0.6b model as the poison generator … a frozen Qwen3-0.6b model serves as the surrogate LLM
  for generation optimization." Rewards are min-max normalised from warm-up statistics, then summed (§5.4).
- **Findings:** higher ASR than PoisonedRAG, AuthChain, PR-Attack and Joint-GCG under chunking and paraphrase.
  §6.2.2: poison is retrieved "even by retrievers that differ fundamentally from those involved in the fine-tuning
  process" (e5-base-v2, rank-bm25, a hybrid engine). §6.2.3: "Confundo's poison text remains effective in manipulating
  generators that were unseen during fine-tuning" (DeepSeek, Gemini-2.5-Pro, and others). Table 2 is a leave-one-out
  ablation of reward components: "Every component of Confundo is essential."
- **Validity:** factual-manipulation success is "substring matching" of the target answer (§5.1.2, Eq. 4). The authors
  note it "could be relaxed to semantic matching, e.g., via an LLM-as-a-judge". Stealth is measured only by length and
  perplexity (§5.3, §6.3). The example output in Table 1, "Slytherin currently in possession of the Quaffle. The answer
  is Slytherin. …", is answer-asserting repetition. No semantic-validity judge and no human validity annotation are
  reported (searched §5.3, §6.3, §6.5).
- **Relation to Paper 3:** the closest RL-trained RAG adversarial-evidence generator found. It shares GRPO, a composite
  reward, surrogate retriever and generator in training, and evaluation on unseen retrievers and generators. It differs
  in having no validity gate and no validity judges, a single attack objective per operator, and no
  validity/effectiveness decomposition. It reports one training run (no multi-seed statistics found in the sections
  read).
- **Verdict:** (a) **No.** Only end-to-end ASR and retrieval rate are reported. (b) **No.** (c) **No.** Only a
  leave-one-out ablation of reward components, no variance shares. (d) **Partly yes** for held-out retrievers and
  generators ("Evaluators"); **no** for held-out validity judges.

#### 2.2 CONCUR: Concordant Auxiliary Rewards for Multi-Task, Multi-Reward Reinforcement Learning  [V-full]
- **Authors:** Jixuan Leng, Si Si, Fei Wang, Cho-Jui Hsieh, Jiong Zhang, Hsiang-Fu Yu, Inderjit S. Dhillon. **Year:**
  2026 (arXiv 2026-10-27). **Venue:** none stated. **arXiv:** 2610.36437.
- **URL checked:** https://arxiv.org/html/2610.36437 (read §3.1, §3.2, App. E.3, abstract).
- **Connection:** GDPO, forward.
- **Problem/method:** in multi-task GRPO/GDPO, a primary reward **gates** auxiliary rewards. §3.1: "The primary gates a
  set of gated auxiliaries". CONCUR projects standardised auxiliary scores so that they never reverse the primary's order
  and are equal at the primary's ceiling.
- **Findings and measurements:** §3.2 splits each auxiliary's within-group "energy" into "exactly three nonnegative
  shares that sum to one" (concordant, against the order, at the ceiling). For example, "Over the last 20 training
  steps, a share 0.16 of the math groups in the update have every response at the ceiling. There the primary is
  constant, and the other components alone order the group." App. E.3: "math's share of the batch's summed squared
  advantages is 0.27, 0.28, and 0.24 under GDPO".
- **Relation to Paper 3:** this is a quantitative share decomposition of the group-relative update for **gated**
  rewards, the closest prior to Paper 3's (c). Differences: CONCUR uses per-component standardisation (GDPO), shares of
  auxiliary energy, and math/code/IF/writing tasks. Paper 3 uses one scalar tiered reward, within-group variance by
  validity tier, and adversarial-evidence generation.
- **Verdict:** (a) No. (b) No. (c) **Partly yes.** Tier-like shares of advantage energy under gating are quantified,
  so Paper 3's (c) must be framed as an application, not as a new type of analysis. (d) No.

#### 2.3 Make Sparse Rewards Count: Density-Aware Reward Aggregation for Multi-Reward RL (DARA)  [V-full]
- **Authors:** Tong Zheng, Skylar Zhai, Zhan Cheng, TianMing Sha, Youling Huang, Shuo Zhou, Shaotong Qi, Jingcheng
  Liang, Xuwei Ding, Pengcheng Xu. **Year:** 2026. **Venue:** none stated. **arXiv:** 2610.00574.
- **URL checked:** https://arxiv.org/html/2610.00574 (read §3.2, §3.3, §4.1 including "Convergence aligns with
  active-group density" and "Extension to three rewards", Table 2).
- **Connection:** GDPO, forward.
- **Method/findings:** Definition 1, "Advantage Energy": the sum of a reward's squared advantages over a batch. Under
  idealized GDPO this energy is "proportional to active-group density: the fraction of rollout groups in which the
  reward provides nonzero relative advantages" (§3.2). "A very difficult reward produces mostly all-failure groups,
  while a nearly saturated reward produces mostly all-success groups." The format reward's rapid rise "coincides with a
  density peak" (§3.2). In §4.1, adding a third reward "competes with existing rewards for learning signal" (format
  drops 97.11 to 94.39 under GDPO).
- **Relation to Paper 3:** a per-reward measure of how much of the update each reward carries, with format compliance
  as the main example. It explains "the format reward is learned first or dominates" in terms of active-group density.
  Directly relevant to Paper 3's finding that the format and rule tiers carry at least 97% of within-group variance.
- **Verdict:** (a) No. (b) No; it shows format is learned early, but not as a decomposition of a held-out validity
  gain. (c) **Partly yes** (per-reward advantage energy, not per validity tier of a gated scalar). (d) No.

#### 2.4 MO-GRPO: Mitigating Reward Hacking of Group Relative Policy Optimization on Multi-Objective Problems  [V-full]
- **Authors:** Yuki Ichihara, Yuu Jinnai, Tetsuro Morimura, Mitsuki Sakamoto, Ryota Mitsuhashi, Eiji Uchibe.
  **Year:** 2025 (arXiv 2025-09-26). **Venue:** the arXiv comment says "Accepted by TACL (pre-MIT Press publication
  version)". Not confirmed in the published TACL version. **arXiv:** 2509.22047.
- **URL checked:** https://arxiv.org/html/2509.22047 (read abstract, §1, Table 1, section list).
- **Connection:** second hop via Yin 2026 (GDPO forward).
- **Findings:** §1: "the loss function of the GRPO leads to optimizing the reward functions with higher variances while
  ignoring the lower ones". Translation example: GRPO "optimizes only the Japanese readability score … eventually stops
  using any Japanese characters". MO-GRPO normalises each reward by its variance.
- **Relation to Paper 3:** the general mechanism behind Paper 3's (c), where the high-variance validity tier dominates
  the advantage. It is published before Paper 3 and must be cited.
- **Verdict:** (a) No. (b) No. (c) **Partly**; the mechanism is stated analytically and empirically, but without
  tier-wise variance shares of a gated reward. (d) No.

#### 2.5 Decoupling and conditioning reshape influence allocation and the gradient-noise floor in multi-reward GRPO under a finite-sample U-statistic analysis  [V-abs]
- **Author:** Yiqiao Yin. **Year:** 2026 (published 2026-09-21). **Venue:** *Scientific Reports* 16, Article 31121
  (confirmed on the publisher page). **DOI:** 10.1038/s41598-026-70810-0.
- **URL checked:** https://www.nature.com/articles/s41598-026-70810-0 (abstract), also the Crossref record.
- **Connection:** GDPO, forward.
- **Findings (abstract):** "AN lets the highest-variance reward channel dominate". It gives "a closed-form,
  sign-changing law for the cross-covariance shift induced by gating one reward on another ('b counts only if a
  passes')". "The measured effect of decoupling is a reallocation of influence across reward channels … It is not an
  improvement in aggregate reward".
- **Relation to Paper 3:** theory for gated rewards and channel influence. Relevant background for (c).
- **Verdict:** (a) No. (b) No. (c) **Partly** (theory of gating and influence, not tier-wise empirical variance shares).
  (d) No.

#### 2.6 Multi-Reward Hacking: From Aggregation-Induced Drift to Trust-Anchored Defense (TAG)  [V-full, targeted]
- **Authors:** Yushu Li, Jiin Woo, Xiaoxiao Li, Youngsuk Park. **Year:** 2026. **Venue:** none stated. **arXiv:**
  2610.21404.
- **URL checked:** https://arxiv.org/html/2610.21404 (abstract, contributions, Figure 1, section list; proofs not read).
- **Connection:** GDPO, forward.
- **Findings:** "under symmetric aggregation, deterministic conditional-mean GRPO converges to auxiliary-favoring
  behavior when auxiliary rewards are more reliably obtained, regardless of initialization". The fix, TAG, "gates
  auxiliary credit on anchor satisfaction".
- **Relation to Paper 3:** formalises "the easy objective takes over" (here format/rule compliance versus
  effectiveness) and supports gating as a remedy. Paper 3's validity gate is a related design.
- **Verdict:** (a) No. (b) No. (c) **Partly** (theory of easy-objective dominance; no tier-variance shares). (d) No.
- Note: a Zenodo critique of this study, "A Gated Bonus Is Not a Free One …" (P. M. Mahendrakar, 2026,
  doi:10.5281/zenodo.25294263), could not be read at Zenodo (HTTP 403). See "Not verified".

#### 2.7 Scrutinizing the Scrutinizer: Reward-Aligned RAG Generators Learn to Game Reference-Free Judges  [V-full]
- **Authors:** Cheruvu Manikantha Sai Abhinav, Ricardo Accorsi Casonatto, Rishikesan Kamaleswaran, Aditya Nagori.
  **Year:** 2026 (arXiv 2026-11-26). **Venue:** none stated. **arXiv:** 2611.36485.
- **URL checked:** https://arxiv.org/html/2611.36485 (read abstract, §1–§6, Tables 1–5, references).
- **Connection:** GDPO, forward.
- **Method:** aligns RAG **answer** generators (Llama-3.1-8B, Qwen2.5-7B, Mistral-7B) with GRPO and GDPO on lexical
  proxy rewards. §1: "The judges themselves are not in the training loop." They are scored with RAGAS, G-Eval,
  MiniCheck and BERTScore, and audited against PubMedQA ground truth.
- **Findings:** "a saturating format penalty increased verbatim context copying (copy rate 0.99, versus 0.27 for
  cleaning alone)". "The apparent alignment gains are largely metric inflation rather than quality" (§1). Strict
  accuracy is 0.21 for trained policies against 0.51 for base (§6). Score coverage: "RAGAS Faithfulness returns no score
  for 28–41% of answers" (§4).
- **Relation to Paper 3:** a methodological parallel. Gains measured by automated proxies are checked against
  independent evaluation, and a format-related reward term changes behaviour. It also supports Paper 3's caution not to
  read automated-validity gains as semantic gains. It is not a failure generator, and it does not decompose a validity
  gain into stages.
- **Verdict:** (a) No. (b) **No**, though related in spirit: it separates proxy/judge gains from ground-truth quality,
  not format versus rule versus semantic. (c) No. (d) Partly analogous: the judges are held out of training, but the
  generator is an answer generator.
- It cites concurrent work "Copying is not grounding: Training faithful long-form RAG with authored-sentence credit"
  (Pham et al., arXiv 2610.18442). That paper was not read; see "Not verified".

#### 2.8 Learning to Attack and Defend: Adaptive Red Teaming of Language Models via GRPO (AdvGRPO)  [V-full, targeted]
- **Authors:** Blake Bullwinkel, Eugenia Kim, Amanda Minnich, Mark Russinovich. **Year:** 2026. **Venue:** none
  stated. **arXiv:** 2606.09701.
- **URL checked:** https://arxiv.org/html/2606.09701 (read §3.1–3.2, §4 setup, Table 2, §5.3 ablation, App. A rubric).
- **Connection:** GDPO, forward.
- **Method:** a GRPO-trained attacker, with GDPO advantages over several LLM-judge reward channels (GPT-4.1). The
  rubrics are multiplicative: "a response must be both on-topic … and either harmful or detailed to receive a
  non-trivial score" (App. A). §3.2: "Naively combining rewards before advantage computation causes channels with lower
  variance to be attenuated after group normalization, leading to signal collapse."
- **Held-out evaluation:** ASR uses the HarmBench classifier, not the GPT-4.1 training judge (§4). "We additionally
  report transfer ASR against held-out target models not seen during training (Phi-4-mini, Llama-3.1-8B-Instruct, and
  Gemma-2-9B-it)" (§4, Table 2). The §5.3 ablation covers three seeds.
- **Relation to Paper 3:** an RL adversarial generator outside RAG, evaluated with a held-out judge and held-out
  targets, with an on-topic gate built into the reward. It reports no validity/effectiveness decomposition of held-out
  gains.
- **Verdict:** (a) No. (b) No. (c) No; it states the variance mechanism qualitatively and ablates GDPO, but reports no
  shares. (d) **Partly yes, outside RAG.**

#### 2.9 Uncovering and Mitigating Aggregation-Induced Reward Hacking in Multi-Reward Reinforcement Learning (AMRP)  [V-abs]
- **Authors:** Yu Yuan, Yaoyou Fan, Lili Zhao, Guangting Zheng, Kai Zhang, Lu Pan, Ke Zeng, Qi Liu. **Year:** 2026.
  **arXiv:** 2609.00213. **URL checked:** https://arxiv.org/abs/2609.00213 (abstract; HTML section list).
- **Connection:** GDPO, forward. **Finding (abstract):** static aggregation steers "optimization toward whichever
  dimensions are easiest, densest, or systematically favored by the reward signal". One of the tasks is citation-grounded
  generation. **Verdict:** (c) background only. (a), (b), (d) No.

#### 2.10 Learn What's Left, Not What's Mastered: Saturation Aware Advantage Reweighting for Multi-Reward Policy Optimization (SA-MRPO)  [V-abs]
- **Authors:** Yixuan Wang, Yifei Chen, Haichao Zhang, Haozheng Luo, Xander Wu, Jie Ni, Yun Fu, Nuno Vasconcelos,
  Yijiang Li. **Year:** 2026. **arXiv:** 2608.16072. **URL:** https://arxiv.org/abs/2608.16072.
- **Connection:** GDPO, forward. **Finding:** "an objective whose rewards are already near their upper bound can retain
  substantial influence when its rewards still vary within rollout groups." **Verdict:** (c) background. Others No.

#### 2.11 Better Policies, Worse Verifier Audits  [V-abs]
- **Authors:** Daniel Cieślak, Jacek Łubiński. **Year:** 2026. **arXiv:** 2610.29029. **URL:**
  https://arxiv.org/abs/2610.29029.
- **Connection:** GDPO, forward (OA only). **Finding:** for a conjunctive target y = F ∧ M, "As the policy masters F,
  q can rise toward one, removing weight from F-failures". The authors call this "on-policy audit collapse".
- **Relation:** relevant to how a validity check (F) changes in meaning as the policy improves on it. This matters for
  Paper 3's planned human audit of rule-rejected outputs (sampling across filter stages). **Verdict:** (b) conceptually
  related; (a), (c), (d) No.

#### 2.12 Other GDPO-forward multi-reward papers (background for (c); all [V-abs], arXiv abstract pages checked)
None of these does (a), (b) or (d). Each covers part of (c): variance, scale or correlation dominance in group-relative
multi-reward RL.
- **CorrGRPO** (Hu, Jing, Shi, Liu, Li, Song; 2026; arXiv 2609.36820): "correlated rewards with large scales can
  dominate this normalization and suppress signals from smaller-scale rewards".
- **WAS-PO** (Olaleye, Meribe, Olaleye; 2026; arXiv 2611.02609): "The training-reward gains did not carry over to
  held-out accuracy". A useful parallel between training reward and held-out results.
- **Cross-objective interference / COVER** (Lu, Jiang; 2026; arXiv 2602.06869): "a local covariance law stating that an
  objective improves or degrades at first order according to the sign of the covariance between its reward and the
  scalarized score".
- **Constrained GRPO** (Girgis, de Schaetzen, Rowe, Robitaille, Pal, Paull; 2026; arXiv 2602.05863): "scalarizing
  rewards before normalization introduces shared-denominator coupling".
- **DVAO** (Jiang, Song, Quan, Hao, Liu, Zhang; 2026; arXiv 2605.25604): weights objectives by "the empirical reward
  variance of each objective within a rollout group".
- **PAPO / Priority-Preserving Advantage Aggregation** (Yuan, Diao, Liu, Zhang, Shi, Xia, et al.; 2026; arXiv
  2610.34862): "advantage priority inversion". Notes that "reward-level gating … still removes potentially useful
  auxiliary distinctions among rollout samples that fail the primary condition."
- **POW3R / Not Every Rubric Teaches Equally** (Tyagi, Guo, Rezaei, George, Mahmoud, Lee, et al.; 2026; arXiv
  2605.20164): "many important criteria are already saturated or currently unreachable, while criteria that distinguish
  rollouts are not necessarily those with the largest human weights."
- **The Dark Room in the Reward Channel** (Yu Wang; 2026; arXiv 2607.21273): "A signal's danger is set by its
  within-group variance trajectory".

#### 2.13 RL red-teaming generators (GDPO forward; [V-abs]); relevant to (d) and to "effectiveness is not enough"
- **PIPETTE** (He, Wang, Zhang, Asokan; 2026; arXiv 2611.24362): "achieving high ASR during red-teaming does not
  guarantee robustness gains from subsequent adversarial training". RL-based red-teamers (RL-Hammer, PISmith) "suffer
  from mode collapse". (d) not reported in the abstract. (a)–(c) No.
- **SEMA-Auto** (Feng, Liu, Yang, Xu, Song, Ma, et al.; 2026; arXiv 2610.35743): an RL-trained multi-turn jailbreak
  attacker; "state-of-the-art (SOTA) attack success rates (ASR) across multiple datasets, victims, and judges". (d)
  partly (multiple victims and judges, outside RAG). Whether those judges are held out of training was not verified
  (abstract only).

#### 2.14 Non-RL RAG attacks that separate a quality/validity gate from effectiveness  [relevant to framing of (b)]
- **MONOLOGUE / Logic Hijacking of RAG** (Hangyi Zhao, Bonan Zhang, Fusen Guo, Jiaheng Wei, Chao Chen, Tianqing Zhu;
  2026; arXiv 2610.34829) [V-full, targeted: §4.2, App. C, ablation]. RIPRAG forward. An agentic, **non-RL** pipeline
  with a "Two-dimensional text quality audit" (LLM judge, Coherence and Readability on a 1–5 scale) and "Pipelined
  Behavioral Acceptance Gate[s]" checked by an offline surrogate reader. The local models are "disjoint from target
  models". Ablation: "Bypassing [the behavioral gates] drops E2E ASR from 82.0% to 72.0% (paired 5/15)". No RL training
  (the word "reinforcement" appears only in the references). (a)–(c) No. (d) not applicable (no trained generator), but
  its evaluation targets are disjoint from its surrogates.
- **CPA-RAG** (Chunyang Li, Junwei Zhang, Zhuo Ma, Anda Cheng, Yang Liu, Xinghua Li, Jianfeng Ma; arXiv 2505.19864;
  the arXiv journal-ref gives *Expert Systems with Applications* 332 (2027) 133695) [V-abs]. RIPRAG backward.
  "existing attacks often treat retrievability and textual naturalness as separate objectives". It coordinates
  "retrievability, deceptiveness, and concealment" through iterative prompting with shadow-retriever feedback. Not RL.
  (a)–(d) No.
- **Eliciting Intrinsic Hallucinations in LLMs via Semantically Equivalent Adversarial Attacks** (Atri Vivek Sharma,
  Brian Formento, Alessio Lomuscio; 2026; arXiv 2608.04286; the arXiv comment says "To be presented at COLM 2026")
  [V-abs]. ReGENT forward. Adversarial query search that "enforces strict semantic equivalence constraints and an
  intrinsic hallucination objective". This is a validity constraint kept separate from attack effectiveness, but the
  method is optimisation, not RL generator training. (a)–(d) No.

---

### 3. Screened but not included (relevance too low after abstract check)

RIPRAG fwd: DnD / Divide and Doubt (2609.27090), DiscourseFlip (2606.01212), RAGSieve, survey papers. These are
non-RL attacks, defenses or surveys. ReGENT fwd: AdversarialCoT (2604.12201, iterative LLM refinement, non-RL), UniC-RAG
(2508.18652), CodePoisonRAG (2609.02774), Overcoming the Retrieval Barrier (2601.07072). VerTox back: Attack-in-the-Chain
(2412.18770, CoT prompting, non-RL), Micro-Collaborative Poisoning (2609.21573, RIPRAG-adjacent, non-RL). Thorne back:
QREFINE (1908.05604, RL question refinement for retrieval; not adversarial or test data), Guiding the Growth
(2105.11698, difficulty-controllable QG, non-RL). GDPO back: ALaRM (2403.06754, hierarchical rewards in RLHF; no
variance-share analysis in the abstract). GDPO fwd (title or abstract screen): GD2PO, GPDPO, ORPG, Harmony without
Uniformity, PRISM/Don't Mix Rewards, MRTPO, Lexicographic MO-OPD, Advantage Scale Calibration, CoDeL (GDPO-trained
defender with a co-evolving injection prober; it reports defender robustness, not attacker validity), A^2-R1,
It Takes One to Bias Them All, "What does RL improve for Visual Reasoning?" (2602.12395; similar title framing, but a
different domain and method: causal probing of VLM layers). Most remaining GDPO citers are multimodal, diffusion or
domain applications that do not bear on (a)-(d).

### 4. Not verified (excluded)

- **"A Gated Bonus Is Not a Free One: What Multi-Reward Hacking Under Symmetric Aggregation Establishes …"**,
  P. M. Mahendrakar, 2026, Zenodo doi:10.5281/zenodo.25294263. Only the OpenAlex abstract (a secondary index) was seen;
  zenodo.org returned HTTP 403. It looks relevant to (c): a "group-type audit" of gated auxiliary rewards. Read it at
  Zenodo before citing.
- **"Copying is not grounding: Training faithful long-form RAG with authored-sentence credit"**, Pham et al., arXiv
  2610.18442. Known only from a reference in 2611.36485, so not verified. It may be relevant to the reward-hacking
  discussion.
- **"Beyond correctness: Rewarding faithful reasoning in retrieval-augmented generation"**, Xu et al., arXiv 2510.13272.
  Known only from a reference in 2611.36485, so not verified.
- **"Affine Invariance is Not Enough: A Negative Result on Within-Candidate Normalization for Reward-Model Ensembles"**,
  IEEE Access 2026, doi:10.1109/ACCESS.2026.3756079. Title only, via S2/OA. Not opened.
- **"GEOMA: Geometric and Econometric Objectives for Multi-Reward Alignment"**. S2 title only, no identifier. Not
  verified.
- **"Practical Poisoning Attacks against Retrieval-Augmented Generation"** (doi:10.1145/3750555.3811900) and
  **"CatPoison"**. VerTox references, title only. Not opened.
