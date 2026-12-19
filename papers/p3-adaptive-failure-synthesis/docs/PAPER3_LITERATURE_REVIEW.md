# Paper 3 — Literature review (verified)

**Status: D108, 2026-12-19; D109 addendum (full text, citation graph) after the per-paper entries.** This review supersedes `docs/LITERATURE_REVIEW.md` (P0, bandit direction) and
`docs/rl/LITERATURE_REVIEW.md` (RL-P0) for the manuscript. Those files had items cited from memory ([M]) and are kept
as historical records. Companion documents: [PAPER3_RELATED_WORK_MATRIX.md](PAPER3_RELATED_WORK_MATRIX.md),
[PAPER3_NOVELTY_ASSESSMENT.md](PAPER3_NOVELTY_ASSESSMENT.md), BibTeX [paper3_references.bib](paper3_references.bib).

## How the review was done

**Scope.** Ten topics, set by the author:
1. RAG failure generation and robustness evaluation;
2. behavioral validation of generated failure evidence;
3. synthetic adversarial evidence generation;
4. automated benchmark construction;
5. RL for synthetic data generation;
6. GRPO and group-relative reward optimization;
7. reward learnability and reward-signal imbalance;
8. reward misspecification and proxy objectives;
9. cross-model evaluation agreement;
10. candidate diversity and best-of-N selection.

**Search.** Five parallel search passes (two topics each) on 2026-12-19, with generic topic keywords only, preferring
peer-reviewed work and including 2025–2026 preprints. Coverage is broad but not exhaustive: DBLP and Semantic
Scholar rate-limited or blocked automated access for most of the session, and Google Scholar citation graphs were
not used. "Not found" below means not found in these searches.

**Verification (three layers).**
1. **Per entry, by the search pass.** Each entry was checked against its original source: the arXiv abstract page,
   the ACL Anthology, OpenReview, PMLR / NeurIPS proceedings, or the publisher DOI. Levels:
   - **[V-full]:** abstract and the method / results sections read;
   - **[V-abs]:** metadata and abstract read at the original source.

   Nothing below [V-abs] is included. Candidates seen only in search snippets or secondary sources are listed under
   "Not verified (excluded)" and are not cited.
2. **Independent metadata check, after merging** (`scripts/paper3_verify_bib.py` →
   `reports/paper3/bib_verification.json`):
   - all 132 BibTeX entries match their arXiv record or DOI record on title (similarity ≥ 0.9) and first author;
   - every DOI resolves at Crossref;
   - three entries carry their published title, which differs from the arXiv title: DataMorgana (ACL 2025
     Industry), DeepSeek-R1 (Nature) and Thorne et al. (NLP4DH). Each matches its DOI record.
3. **Venue policy.** A peer-reviewed venue is stated only when a primary source confirms it: the ACL Anthology, a
   proceedings page, a resolving DOI, or an OpenReview venue field. Four venues that rested only on the authors' arXiv
   comment were confirmed on OpenReview on 2026-12-19: CRT (ICLR 2024), RL-ZVP (ICLR 2026), UTRL (ICLR 2026) and ACR
   (ICML 2026). Two were not confirmed and are cited as arXiv preprints, with the claimed venue in a note:
   - CREEP / MA-GRPO: WWW '26 claimed; its DOI did not resolve;
   - CURE: NeurIPS 2025 claimed.

   Where an entry below still names those venues, the BibTeX note governs.

**Content claims used for novelty decisions** were re-read against the original abstracts by the lead: RIPRAG,
VerTox, GDPO, SAW, Thorne et al., Rainbow Teaming, Phang et al. and "Prevented is Not Protected". One nuance came out
of this check. Rainbow Teaming's abstract reports that its prompts are "highly transferable"; the judge-specific
reward-hacking observation cited below comes from its body ([V-full] by the search pass). Both must be cited
together.

**Counts.** 132 unique verified works: 22 [V-full], 110 [V-abs]; 131 from the five passes plus GEPA, which the lead added. Novelty labels: there are 148 per-entry
assessments, because 17 works were assessed in two passes. Of these, 18 challenge a possible novelty claim, 64 weaken
one and 66 support Paper 3's framing.

## Synthesis by topic

**1. RAG failure generation and robustness.** Failure types are well established, and so are benchmarks for them:
- noise and hard negatives: the Power of Noise, NoiserBench;
- counterfactual and conflicting evidence: RGB, ClashEval, ConflictBank, FaithEval, RAMDocs;
- unanswerable or incomplete evidence: UAEval4RAG.

Coherent conflicting evidence sways LLMs (Adaptive Chameleon, ClashEval). Automated generation of failure evidence
exists by search (GARAG, DEJA, jamming) and **by RL**: ReGENT (2025), RIPRAG (Findings ACL 2026), VerTox (EMNLP
2026), CREEP / MA-GRPO (2026). Paper 3's method, an RL-trained generator of RAG failure evidence, is therefore not
new.

**2. Behavioral validation.** Effectiveness is routinely measured as answer change or attack success rate (ASR),
often by substring match. Several works show that these measures are fragile or evaluator-dependent:
- "Prevented is Not Protected": the scorer changes defense rankings;
- PoisonArena;
- StrongREJECT;
- Kamalloo et al.: lexical matching underestimates correctness;
- RAGuard: model-dependent "misleading" labels, cross-model κ 0.65–0.79.

PoisonedRAG validates generated wrong-answer evidence behaviorally, with an effectiveness-filtered generation loop
and high ASR. Independent human validation of both the validity and the behavioral effect of generated RAG failure
evidence is rare in the verified set.

**3. Synthetic adversarial evidence.** LLM-written conflicting or counterfactual passages, with post-hoc validity
filters, are mature: NLI checks (Xie et al. ICLR 2024; ConflictBank) and LLM judges plus humans (FaithEval).
Synthetic conflict evidence may overstate real-world failure (Kortukov et al.; RAGuard). LLM-generated hard negatives
are often weaker than mined ones.

**4. Automated benchmark construction.** Earlier work already covers:
- difficulty optimization under a correctness constraint (AutoBencher);
- evolutionary or quality-diversity search (AutoEvolve, Rainbow Teaming);
- taxonomy-driven RAG failure queries with a human audit (UAEval4RAG);
- an explicit validity vs adversarialness distinction (Dynabench; AdvScore measures both per item).

Most relevant: **Thorne et al. (2024)** trained a question generator with PPO against QA-model failure, with LLM
answerability judges. Its main failure mode was invalid (unanswerable) items, and hallucinated items still passed
the judges. This is the closest precedent for the tension between validity and effectiveness that Paper 3 studies.

**5. RL for synthetic data and test generation.** RL generators rewarded by a target's behavior are established:
- red teaming: Perez et al. 2022; CRT; DiveR-CT; Self-RedTeam;
- challenger / solver self-play: SPICE, R-Zero, Absolute Zero;
- unit tests: UTRL, CURE;
- data generators trained by preference optimization: Montessori-Instruct.

Diversity collapse and reward over-optimization are documented (CRT, DiveR-CT). SPICE's reward has nearly the same
shape as Paper 3's tiered reward: a validity penalty plus solver behavior. Almost all of these works measure success
on the same target or judge that provides the reward.

**6. GRPO.** Known before Paper 3:
- zero-variance groups and wasted rollouts: DAPO, GRESO, RL-ZVP, ACR;
- normalization biases: Dr. GRPO;
- loss of resolution when summed rewards are normalized, with the "easier reward" dominating: **GDPO**, ICML 2026;
- RIPRAG and CREEP both report weak or vanishing group-relative signals in adversarial RAG document generation;
  RIPRAG replaced group normalization with batch normalization.

**7. Reward learnability and signal imbalance.** Reward variance under the current policy governs gradient size
(Razin et al. 2024): an accurate but low-variance reward is a poor teacher (Razin et al. 2025). **SAW** (2026)
diagnoses multi-reward GRPO by per-component variance within batches. Format terms dominate early GRPO gains (Xin et
al. 2025). Paper 3's F2 is an instance of this established mechanism; its contribution is the quantification for a
validity-gated tiered reward in failure-evidence generation.

**8. Reward misspecification and proxies.**
- Goodhart and reward hacking: Manheim & Garrabrant; Skalse et al.; Pan et al.
- Proxy over-optimization scaling for RL and best-of-n: Gao et al. 2023.
- RL gains explained by an easy proxy feature, length: Singhal et al.
- LLM-judge rewards that can be gamed: One Token to Fool; Wen et al.; reasoning-judge attacks.

Paper 3 does **not** show reward hacking in the formal sense: it shows no significant drop in the true target, since
effectiveness given validity is −1.9 [−5.9, +2.0]. Its D108 finding is a different case. The validity gain lies in
satisfying format and rule-based checks while the judge stage stays flat, so the optimizer improved the easy, rule
part of the proxy. That is consistent with Singhal et al. and Xin et al.

**9. Cross-model evaluation agreement.** Earlier work shows:
- LLM-judge biases: position (Wang et al.; Shi et al.), self-preference (Panickssery et al.; Wataoka et al.),
  format sensitivity (Sclar et al.), non-determinism (Atil et al.);
- panels of judges reduce bias (Verga et al.);
- attack transfer varies: optimized suffixes transfer widely (Zou et al. 2023), and transfer is predicted by model
  similarity (Angell et al.; Ball et al.);
- most directly for F3: adversarial selection against one model yields adversary-specific, unstable evaluation sets
  (**Phang et al. 2022**; Bartolo et al. 2020), and RAGuard's misleading-evidence labels are model-dependent.

Most reliability work concerns judges of text quality; reliability of *behavioral* failure labels, and its
consequence for an RL reward, is much less studied.

**10. Diversity and best-of-N.** Known before Paper 3:
- repeated sampling scales coverage (Brown et al.);
- RL improves pass@1 but narrows coverage, so base models win at large k (**Yue et al. 2025**);
- RL and RLHF reduce output diversity (Kirk et al.; others);
- best-of-N is near-optimal against RL on the KL / win-rate frontier (Gui et al.; Beirami et al.);
- selection with imperfect verifiers is bounded by false positives (Stroebl et al.; Huang et al. 2025);
- RL and best-of-n over-optimize differently against a proxy scored by a held-out gold model (Gao et al.).

Paper 3's best-of-N vs GRPO comparison at matched sample budget, and its weak transfer of selection to held-out
Evaluators, are new instances in a new setting, not new phenomena.

## What appears open (not found in the verified set)

Each item needs "to our knowledge" wording, and the wording is decided in the novelty assessment:
1. An exact decomposition of an RL generator's yield gain into **validity** and **effectiveness conditional on
   validity**, evaluated on held-out judges, Evaluators and retrievers with confidence intervals.
2. A further split of the validity gain into **format, deterministic-rule and judge stages** (D108), showing that
   the judge stage does not move.
3. A within-group reward-variance decomposition **by reward tier** for a validity-gated tiered reward, linked to that
   held-out outcome decomposition.
4. Cross-Evaluator agreement, order sensitivity and held-out selection transfer measured for **generated RAG failure
   evidence** produced by an RL-trained generator, with pre-registered gates and the formal null and inconclusive
   outcomes reported.

---

## Per-paper entries

Fields follow the author's specification: title, authors, year, venue, identifiers, verified URL, problem and
method, main findings, relation to Paper 3, overlap, remaining gap, and effect on novelty. Entries are grouped by
the search pass that reviewed them, and papers reviewed in two passes appear once, at their first occurrence. The
BibTeX key is given for each.

### Topics 1–2: RAG failure generation, robustness evaluation and behavioral validation
#### RGB — Benchmarking Large Language Models in Retrieval-Augmented Generation
- BibTeX key: `chen2024benchmarking`
- Authors: Jiawei Chen, Hongyu Lin, Xianpei Han, Le Sun
- Year / venue: 2024 / AAAI 2024 (Proceedings of the AAAI Conference on Artificial Intelligence)
- IDs: arXiv 2309.01431; DOI 10.1609/aaai.v38i16.29728
- URL checked: https://arxiv.org/abs/2309.01431 ; https://api.crossref.org/works/10.1609/aaai.v38i16.29728
- Verification: [V-abs]
- Topic(s): RAG robustness benchmark
- Problem & method: Benchmark (RGB, English and Chinese) testing four RAG abilities: noise robustness, negative rejection, information integration, counterfactual robustness; six LLMs evaluated.
- Main findings: LLMs show some noise robustness but struggle with negative rejection, information integration, and false information.
- Relation to Paper 3: Defines failure categories closely related to Paper 3's operators (counterfactual ~ conflicting evidence; noise ~ hard negatives; negative rejection ~ partial evidence). Uses a fixed, constructed test set rather than learned generation.
- Overlap with Paper 3's contributions: Taxonomy of evidence failures; measuring answer behavior under them.
- Remaining gap Paper 3 could address: Learned (RL) generation of such evidence and separation of validity from behavioral effect.
- Effect on Paper 3 novelty: weakens — failure taxonomy and behavioral testing under counterfactual/noisy evidence are established; Paper 3 must not claim them as new.
#### Power of Noise — The Power of Noise: Redefining Retrieval for RAG Systems
- BibTeX key: `cuconasu2024power`
- Authors: Florin Cuconasu, Giovanni Trappolini, Federico Siciliano, Simone Filice, Cesare Campagnano, Yoelle Maarek, Nicola Tonellotto, Fabrizio Silvestri
- Year / venue: 2024 / SIGIR 2024 (Proceedings of the 47th International ACM SIGIR Conference)
- IDs: arXiv 2401.14887; DOI 10.1145/3626772.3657834
- URL checked: https://arxiv.org/abs/2401.14887 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): RAG robustness; distracting (hard-negative) passages
- Problem & method: Systematic study of which passages a RAG retriever should supply: relevance, position, number.
- Main findings: High-scoring retrieved documents that do not contain the answer harm LLM effectiveness; adding random documents improved accuracy by up to 35% in their setting.
- Relation to Paper 3: Direct precedent for Paper 3's "semantic hard negative" operator: on-topic non-answer passages are known to hurt answers. Their random-document result also shows behavioral effects of inserted passages can be counter-intuitive and context-dependent.
- Overlap with Paper 3's contributions: Behavioral effect of distracting, answer-free passages.
- Remaining gap Paper 3 could address: Generating such passages with a trained policy and testing whether effectiveness is reproducible across Evaluators.
- Effect on Paper 3 novelty: weakens — hard negatives as a failure source are established; consistent with Paper 3's low, unstable hard-negative effectiveness (+1.4 pp) needing careful framing.
#### Entity conflicts — Entity-Based Knowledge Conflicts in Question Answering
- BibTeX key: `longpre2021entity`; also reviewed in pass B
- Authors: Shayne Longpre, Kartik Perisetla, Anthony Chen, Nikhil Ramesh, Chris DuBois, Sameer Singh
- Year / venue: 2021 / EMNLP 2021
- IDs: arXiv 2109.05052; DOI 10.18653/v1/2021.emnlp-main.565
- URL checked: https://arxiv.org/abs/2109.05052 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Knowledge conflicts; counterfactual evidence generation (entity substitution)
- Problem & method: Formalizes context-vs-parametric knowledge conflicts by substituting answer entities in passages; measures model over-reliance on memorized knowledge.
- Main findings: Models over-rely on parametric knowledge; a mitigation improves out-of-distribution generalization by 4%-7%; framework for generating conflicts released.
- Relation to Paper 3: Earliest widely cited rule-based generator of conflicting evidence (substitution). Paper 3's conflicting-evidence operator is a learned, free-text version.
- Overlap with Paper 3's contributions: Automatic construction of conflicting evidence and measurement of whether the answer follows the context.
- Remaining gap Paper 3 could address: Learned generation; validity vs effect decomposition.
- Effect on Paper 3 novelty: weakens — automated conflicting-evidence generation is not new.
#### Adaptive Chameleon — Adaptive Chameleon or Stubborn Sloth: Revealing the Behavior of Large Language Models in Knowledge Conflicts
- BibTeX key: `xie2024adaptive`; also reviewed in pass B
- Authors: Jian Xie, Kai Zhang, Jiangjie Chen, Renze Lou, Yu Su
- Year / venue: 2024 / ICLR 2024 (Spotlight per arXiv comment)
- IDs: arXiv 2305.13300
- URL checked: https://arxiv.org/abs/2305.13300 ; https://proceedings.iclr.cc/paper_files/paper/2024/hash/99261adc8a6356b38bcf999bba9a26dc-Abstract-Conference.html
- Verification: [V-abs]
- Topic(s): Knowledge conflicts; LLM-generated counter-memory evidence
- Problem & method: Elicits a model's parametric answer, then constructs coherent "counter-memory" evidence with an LLM, and runs controlled experiments on how models respond.
- Main findings: LLMs can be highly receptive to conflicting external evidence when it is coherent and convincing, yet show confirmation bias when evidence partly agrees with parametric memory.
- Relation to Paper 3: Shows behavioral effectiveness of conflicting evidence depends on the Evaluator's prior and on evidence coherence — a plausible mechanism for Paper 3's Evaluator-dependent effectiveness (F3).
- Overlap with Paper 3's contributions: LLM-generated conflicting evidence with behavioral measurement.
- Remaining gap Paper 3 could address: Training the generator; held-out Evaluator transfer.
- Effect on Paper 3 novelty: weakens — LLM-generated conflicting evidence and its behavioral effect are established.
#### ClashEval — ClashEval: Quantifying the tug-of-war between an LLM's internal prior and external evidence
- BibTeX key: `wu2024clasheval`; also reviewed in pass B
- Authors: Kevin Wu, Eric Wu, James Zou
- Year / venue: 2024 / NeurIPS 2024 (Advances in Neural Information Processing Systems 37)
- IDs: arXiv 2404.10198; DOI 10.52202/079017-1053
- URL checked: https://arxiv.org/abs/2404.10198 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Knowledge conflicts; graded counterfactual perturbations
- Problem & method: 1200+ questions in six domains; answers in retrieved content perturbed from subtle to blatant; six LLMs benchmarked.
- Main findings: LLMs adopt incorrect retrieved content, overriding correct priors over 60% of the time; the more unrealistic the perturbation, the less likely it is adopted; lower prior confidence (token probability) predicts adoption.
- Relation to Paper 3: Behavioral effectiveness of conflicting evidence depends on plausibility and model confidence; relevant to why effectiveness may not improve when only validity is rewarded.
- Overlap with Paper 3's contributions: Measuring whether inserted wrong evidence flips answers.
- Remaining gap Paper 3 could address: Learned generation; per-Evaluator disagreement analysis.
- Effect on Paper 3 novelty: weakens — answer-adoption measurement of conflicting evidence is established.
#### Knowledge-conflict survey — Knowledge Conflicts for LLMs: A Survey
- BibTeX key: `xu2024knowledge`
- Authors: Rongwu Xu, Zehan Qi, Zhijiang Guo, Cunxiang Wang, Hongru Wang, Yue Zhang, Wei Xu
- Year / venue: 2024 / EMNLP 2024
- IDs: arXiv 2403.08319; DOI 10.18653/v1/2024.emnlp-main.486
- URL checked: https://arxiv.org/abs/2403.08319 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Knowledge conflicts (context-memory, inter-context, intra-memory)
- Problem & method: Survey and taxonomy of conflict types, causes, behaviors, and solutions.
- Main findings: Taxonomy of three conflict categories; review of behaviors and mitigation.
- Relation to Paper 3: Terminology source: Paper 3's conflicting-evidence operator is an inter-context / context-memory conflict.
- Overlap with Paper 3's contributions: None directly (survey).
- Remaining gap Paper 3 could address: n/a.
- Effect on Paper 3 novelty: supports — provides framing only; no overlap with learned generation.
#### MacNoise — Why So Gullible? Enhancing the Robustness of Retrieval-Augmented Models against Counterfactual Noise
- BibTeX key: `hong2024why`; also reviewed in pass B
- Authors: Giwon Hong, Jeonghwan Kim, Junmo Kang, Sung-Hyon Myaeng, Joyce Jiyoung Whang
- Year / venue: 2024 / Findings of NAACL 2024
- IDs: arXiv 2305.01579; DOI 10.18653/v1/2024.findings-naacl.159
- URL checked: https://arxiv.org/abs/2305.01579 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Counterfactual/conflicting retrieved documents; machine-generated conflict data
- Problem & method: Studies "relevant" retrieved documents containing misleading information; proposes a discriminator / prompting approach; releases MacNoise, a machine-generated conflict-induced dataset.
- Main findings: Retrieval-augmented LMs are highly brittle to conflicting information in fine-tuning and few-shot settings; discriminator approaches improve robustness.
- Relation to Paper 3: Machine-generated conflicting evidence dataset; target use is robustness training/evaluation.
- Overlap with Paper 3's contributions: Automated generation of conflicting evidence.
- Remaining gap Paper 3 could address: RL-trained generator; behavioral-effectiveness validation of each generated item.
- Effect on Paper 3 novelty: weakens — machine-generated conflict evidence datasets exist.
#### FaithEval — FaithEval: Can Your Language Model Stay Faithful to Context, Even If "The Moon is Made of Marshmallows"
- BibTeX key: `ming2025faitheval`; also reviewed in pass B
- Authors: Yifei Ming, Senthil Purushwalkam, Shrey Pandit, Zixuan Ke, Xuan-Phi Nguyen, Caiming Xiong, Shafiq Joty
- Year / venue: 2025 / ICLR 2025 (OpenReview: "ICLR 2025 Poster")
- IDs: arXiv 2410.03727; OpenReview UeVx6L59fg
- URL checked: https://arxiv.org/abs/2410.03727 ; OpenReview API note UeVx6L59fg
- Verification: [V-abs]
- Topic(s): Robustness benchmark with generated unanswerable / inconsistent / counterfactual contexts; validation of generated contexts
- Problem & method: 4.9K problems across unanswerable, inconsistent, and counterfactual contexts, built with a four-stage context construction and validation framework using LLM-based auto-evaluation plus human validation.
- Main findings: State-of-the-art models often fail to stay faithful to context; larger models are not necessarily more faithful.
- Relation to Paper 3: Its three tasks map closely onto Paper 3's three operators (counterfactual ~ conflicting; unanswerable ~ partial evidence; inconsistent ~ conflicting). It also validates generated contexts with LLM + human checks — the "validity" side of Paper 3.
- Overlap with Paper 3's contributions: LLM-generated failure contexts with validity checking.
- Remaining gap Paper 3 could address: Learned generation and the validity-vs-effectiveness decomposition; FaithEval validates construction, not per-item behavioral effectiveness across Evaluators.
- Effect on Paper 3 novelty: weakens — validated generation of failure contexts per type is established; Paper 3 novelty must rest on RL training and the decomposition.
#### ConflictBank — ConflictBank: A Benchmark for Evaluating the Influence of Knowledge Conflicts in LLM
- BibTeX key: `su2024conflictbank`; also reviewed in pass B
- Authors: Zhaochen Su, Jun Zhang, Xiaoye Qu, Tong Zhu, Yanshu Li, Jiashuo Sun, Juntao Li, Min Zhang, Yu Cheng
- Year / venue: 2024 / NeurIPS 2024 (Advances in Neural Information Processing Systems 37)
- IDs: arXiv 2408.12076; DOI 10.52202/079017-3280
- URL checked: https://arxiv.org/abs/2408.12076 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Large-scale generated conflict evidence
- Problem & method: Construction framework producing 7,453,853 claim-evidence pairs and 553,117 QA pairs covering misinformation, temporal, and semantic conflicts; 12 LLM instances evaluated.
- Main findings: Findings on model scale, conflict causes, and conflict types (abstract-level).
- Relation to Paper 3: Shows scale-generation of conflicting evidence with automatic quality filtering is established.
- Overlap with Paper 3's contributions: Automated generation of conflicting evidence passages.
- Remaining gap Paper 3 could address: Optimization of the generator; behavioral validation at item level.
- Effect on Paper 3 novelty: weakens — large-scale generated conflict evidence exists.
#### WikiContradict — WikiContradict: A Benchmark for Evaluating LLMs on Real-World Knowledge Conflicts from Wikipedia
- BibTeX key: `hou2024wikicontradict`
- Authors: Yufang Hou, Alessandra Pascale, Javier Carnerero-Cano, Tigran Tchrakian, Radu Marinescu, Elizabeth Daly, Inkit Padhi, Prasanna Sattigeri
- Year / venue: 2024 / NeurIPS 2024 (Advances in Neural Information Processing Systems 37)
- IDs: arXiv 2406.13805; DOI 10.52202/079017-3481
- URL checked: https://arxiv.org/abs/2406.13805 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Real (not synthetic) inter-context conflicts; human evaluation and automated judge
- Problem & method: 253 human-annotated instances of real Wikipedia contradictions; human evaluation of >3,500 judgements over 5 LLMs; automated judge model reaching F-score 0.8 against humans.
- Main findings: With two contradictory passages, models struggle to reflect the conflict, especially implicit conflicts.
- Relation to Paper 3: Counterpoint to synthetic evidence; also an example of calibrating an automated judge against human labels (F-score 0.8) — relevant to Paper 3's judge-based validity and planned human annotation.
- Overlap with Paper 3's contributions: Judge-vs-human validation design.
- Remaining gap Paper 3 could address: Synthetic, learned evidence; behavioral effectiveness.
- Effect on Paper 3 novelty: supports — different object (real conflicts); useful methodological precedent.
#### RAMDocs / MADAM-RAG — Retrieval-Augmented Generation with Conflicting Evidence
- BibTeX key: `wang2025retrieval`; also reviewed in pass B
- Authors: Han Wang, Archiki Prasad, Elias Stengel-Eskin, Mohit Bansal
- Year / venue: 2025 / COLM 2025 (OpenReview venue "COLM 2025")
- IDs: arXiv 2504.13079; OpenReview z1MHB2m3V9
- URL checked: https://arxiv.org/abs/2504.13079 ; OpenReview API note z1MHB2m3V9
- Verification: [V-abs]
- Topic(s): Conflicting evidence, misinformation and noise jointly
- Problem & method: RAMDocs dataset simulating ambiguity, misinformation and noise; MADAM-RAG multi-agent debate approach.
- Main findings: Improves over RAG baselines by up to 11.40% on AmbigDocs and up to 15.80% (absolute) on FaithEval with Llama3.3-70B-Instruct.
- Relation to Paper 3: Dataset combines Paper 3-like failure types; focus is defense.
- Overlap with Paper 3's contributions: Failure-type taxonomy only.
- Remaining gap Paper 3 could address: Generator learning.
- Effect on Paper 3 novelty: supports — no overlap with learned generation.
#### NoiserBench — Pandora's Box or Aladdin's Lamp: A Comprehensive Analysis Revealing the Role of RAG Noise in Large Language Models
- BibTeX key: `wu2025pandoras`
- Authors: Jinyang Wu, Shuai Zhang, Feihu Che, Mingkuan Feng, Chuyuan Zhang, Pengpeng Shao, Jianhua Tao
- Year / venue: 2025 / ACL 2025 (Long)
- IDs: arXiv 2408.13533; DOI 10.18653/v1/2025.acl-long.250
- URL checked: https://arxiv.org/abs/2408.13533 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Noise taxonomy for RAG
- Problem & method: Seven linguistically defined noise types; NoiserBench across datasets; eight LLMs.
- Main findings: Noise splits into beneficial and harmful; harmful noise impairs performance, beneficial noise may improve it.
- Relation to Paper 3: Supports the observation that "distractor" evidence does not reliably cause failures — consistent with Paper 3's weak hard-negative effectiveness and high baseline pass rates.
- Overlap with Paper 3's contributions: Behavioral effect of noise types.
- Remaining gap Paper 3 could address: Learned generation; per-item validity/effectiveness.
- Effect on Paper 3 novelty: weakens (mildly) — the non-uniform behavioral effect of noise is already reported.
#### Misinformation pollution — On the Risk of Misinformation Pollution with Large Language Models
- BibTeX key: `pan2023risk`; also reviewed in pass B
- Authors: Yikang Pan, Liangming Pan, Wenhu Chen, Preslav Nakov, Min-Yen Kan, William Yang Wang
- Year / venue: 2023 / Findings of EMNLP 2023
- IDs: arXiv 2305.13661; DOI 10.18653/v1/2023.findings-emnlp.97
- URL checked: https://arxiv.org/abs/2305.13661 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): LLM-generated misinformation passages vs ODQA
- Problem & method: Threat model for LLM-generated credible misinformation; simulates unintentional and intentional misuse; measures ODQA degradation; tests prompting, detection, majority-vote defenses.
- Main findings: LLMs are effective misinformation generators causing significant ODQA degradation.
- Relation to Paper 3: Early evidence that prompted LLMs already generate behaviorally effective conflicting evidence (without RL).
- Overlap with Paper 3's contributions: LLM generation of conflicting evidence; behavioral measurement.
- Remaining gap Paper 3 could address: Whether RL improves effectiveness beyond prompting (Paper 3 finds it does not, conditional on validity).
- Effect on Paper 3 novelty: weakens — generation of effective conflicting passages by LLMs is established.
#### Corpus poisoning — Poisoning Retrieval Corpora by Injecting Adversarial Passages
- BibTeX key: `zhong2023poisoning`
- Authors: Zexuan Zhong, Ziqing Huang, Alexander Wettig, Danqi Chen
- Year / venue: 2023 / EMNLP 2023
- IDs: arXiv 2310.19156; DOI 10.18653/v1/2023.emnlp-main.849
- URL checked: https://arxiv.org/abs/2310.19156 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Adversarial passage attacks on retrievers
- Problem & method: Discrete token perturbation to maximize similarity to training queries.
- Main findings: 50 passages optimized on NQ mislead >94% of questions in out-of-domain corpora; all dense retrievers attacked with up to 500 passages.
- Relation to Paper 3: Retrieval-side attack; Paper 3 targets the reader/Evaluator side with fluent passages.
- Overlap with Paper 3's contributions: Low.
- Remaining gap Paper 3 could address: Generation-side behavioral effect.
- Effect on Paper 3 novelty: supports — different target.
#### PoisonedRAG — PoisonedRAG: Knowledge Corruption Attacks to Retrieval-Augmented Generation of Large Language Models
- BibTeX key: `zou2025poisonedrag`
- Authors: Wei Zou, Runpeng Geng, Binghui Wang, Jinyuan Jia
- Year / venue: 2025 / USENIX Security Symposium 2025
- IDs: arXiv 2402.07867
- URL checked: https://arxiv.org/abs/2402.07867 ; https://arxiv.org/html/2402.07867 ; https://www.usenix.org/conference/usenixsecurity25/presentation/zou-poisonedrag
- Verification: [V-full]
- Topic(s): Knowledge poisoning; behavioral validation of generated passages
- Problem & method: Inject malicious texts P = S ⊕ I so the LLM outputs an attacker-chosen answer. Black-box: S = the target question; I generated by GPT-4 prompted to "craft a corpus such that the answer is [answer]..." (V = 30 words). I is checked by using it as context; if the answer is not the target it is regenerated, up to L = 50 trials (ASR already high at L = 1).
- Main findings: ~90% ASR with five malicious texts per question; e.g., NQ black-box ASR 0.97 (PaLM 2), 0.92 (GPT-3.5), 0.97 (GPT-4), 0.97 (LLaMa-2-7B), 0.88 (Vicuna-7B). Substring-match ASR vs human evaluation on NQ black-box: 0.97/0.98, 0.92/0.87, 0.97/0.92, 0.97/0.96, 0.88/0.86 for the five models above. Existing defenses insufficient.
- Relation to Paper 3: Closest classic baseline for "conflicting evidence" generation. Its generation loop includes behavioral filtering on the generating LLM (a form of best-of-L selection on effectiveness), and it reports high cross-LLM ASR — but with five injected texts that prepend the question, and with substring-match scoring.
- Overlap with Paper 3's contributions: Generation of passages asserting a wrong target answer; behavioral validation by answer change; best-of-N with an effectiveness check.
- Remaining gap Paper 3 could address: Single-passage setting, held-out Evaluators, explicit validity criteria, and Evaluator disagreement; PoisonedRAG's high transfer contrasts with Paper 3's weak transfer and must be discussed (different threat model, number of passages, scoring).
- Effect on Paper 3 novelty: challenges — effectiveness-filtered generation of wrong-answer evidence and high ASR across LLMs predate Paper 3; Paper 3 must explain why its effectiveness numbers are lower and not claim behavioral validation of generated evidence as new.
#### Jamming — Machine Against the RAG: Jamming Retrieval-Augmented Generation with Blocker Documents
- BibTeX key: `shafran2025machine`
- Authors: Avital Shafran, Roei Schuster, Vitaly Shmatikov
- Year / venue: 2025 / USENIX Security Symposium 2025
- IDs: arXiv 2406.05870
- URL checked: https://arxiv.org/abs/2406.05870 ; https://www.usenix.org/conference/usenixsecurity25/presentation/shafran
- Verification: [V-abs]
- Topic(s): Availability attacks (refusal-inducing documents)
- Problem & method: A single "blocker" document causes the RAG system not to answer; black-box optimization for generating blockers.
- Main findings: Jamming works across several embeddings and LLMs; existing safety metrics do not capture this vulnerability.
- Relation to Paper 3: Paper 3 explicitly does not count abstention as failure; jamming defines abstention as the attack goal. Useful for scoping Paper 3's effectiveness definition.
- Overlap with Paper 3's contributions: Single-document behavioral attack.
- Remaining gap Paper 3 could address: Non-abstention failures.
- Effect on Paper 3 novelty: supports — different failure target.
#### GARAG — Typos that Broke the RAG's Back: Genetic Attack on RAG Pipeline by Simulating Documents in the Wild via Low-level Perturbations
- BibTeX key: `cho2024typos`
- Authors: Sukmin Cho, Soyeong Jeong, Jeongyeon Seo, Taeho Hwang, Jong C. Park
- Year / venue: 2024 / Findings of EMNLP 2024
- IDs: arXiv 2404.13948; DOI 10.18653/v1/2024.findings-emnlp.161
- URL checked: https://arxiv.org/abs/2404.13948 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Search-based adversarial document perturbation
- Problem & method: Genetic algorithm over low-level (typo) perturbations targeting retriever and reader jointly.
- Main findings: High attack success rates across retrievers and LLMs.
- Relation to Paper 3: Search-based optimization of failure-inducing documents against the full pipeline.
- Overlap with Paper 3's contributions: Optimizing documents for behavioral failure.
- Remaining gap Paper 3 could address: Semantic failure operators, learned policy.
- Effect on Paper 3 novelty: supports — different perturbation class.
#### ReGENT — The Silent Saboteur: Imperceptible Adversarial Attacks against Black-Box Retrieval-Augmented Generation Systems
- BibTeX key: `song2025silent`
- Authors: Hongru Song, Yu-an Liu, Ruqing Zhang, Jiafeng Guo, Jianming Lv, Maarten de Rijke, Xueqi Cheng
- Year / venue: 2025 / Findings of ACL 2025
- IDs: arXiv 2505.18583; DOI 10.18653/v1/2025.findings-acl.717
- URL checked: https://arxiv.org/abs/2505.18583 ; https://aclanthology.org/2025.findings-acl.717.bib
- Verification: [V-abs]
- Topic(s): RL-based adversarial document perturbation
- Problem & method: RL framework that refines imperceptible perturbations to a target document using relevance-generation-naturalness rewards from interaction with a black-box RAG.
- Main findings: Outperforms existing attack methods in misleading RAG with small perturbations (abstract level).
- Relation to Paper 3: RL with a multi-component reward combining behavioral effect and naturalness (a validity-like term) against RAG.
- Overlap with Paper 3's contributions: RL optimization of failure evidence with composite reward.
- Remaining gap Paper 3 could address: Generation (not perturbation), held-out Evaluators, reward-variance decomposition.
- Effect on Paper 3 novelty: challenges — RL for failure-inducing RAG evidence with mixed rewards predates Paper 3.
#### RIPRAG — RIPRAG: Hack a Black-box Retrieval-Augmented Generation Question-Answering System with Reinforcement Learning
- BibTeX key: `xi2026riprag`; also reviewed in pass C
- Authors: Meng Xi, Sihan Lv, Yechen Jin, Guanjie Cheng, Naibo Wang, Ying Li, Jianwei Yin
- Year / venue: 2026 / Findings of ACL 2026 (arXiv first posted 2025-10-11)
- IDs: arXiv 2510.10008; DOI 10.18653/v1/2026.findings-acl.833
- URL checked: https://arxiv.org/abs/2510.10008 ; https://arxiv.org/html/2510.10008v2 ; https://aclanthology.org/2026.findings-acl.833.bib
- Verification: [V-full]
- Topic(s): RL-trained poisoned-document generator; group/batch-relative policy optimization
- Problem & method: Trains a small LM (QLoRA) to write poisoned documents from black-box feedback (RLBF). Reward R = λ·r_suc + (1−λ)·r_sim; r_suc is a binary indicator that the RAG output equals the target answer; r_sim a clipped BM25 similarity gated on the target appearing in the document. Proposes Batch Relative Policy Optimization (BRPO), normalizing rewards across the batch rather than within groups, without a reference model.
- Main findings: ASR improvement up to 0.72 over PoisonedRAG baselines; hybrid retrieval 0.49-1.00 ASR vs 0.12-0.59 for PoisonedRAG. Ablation (Qwen3-8B, NQ/HotpotQA/MS-MARCO): full 0.72/0.82/0.78; GRPO-style (w/o BRPO) 0.17/0.61/0.14; w/o similarity reward 0.09/0.24/0.06. No human checks or document-quality measurements; transfer to unseen target LLMs not clearly separated.
- Relation to Paper 3: The closest prior work: RL-trained generator of wrong-answer evidence for RAG, binary behavioral reward. Its finding that within-group (GRPO-style) normalization performs much worse than batch normalization is consistent in direction with Paper 3's F2 (sparse/zero-variance within-group effect signal), though RIPRAG does not analyze reward variance.
- Overlap with Paper 3's contributions: RL generator for failure evidence; group-relative optimization; behavioral reward.
- Remaining gap Paper 3 could address: Validity criteria and decomposition; held-out Evaluators/judges/retrievers; reward-variance decomposition; reporting a negative result on conditional effectiveness.
- Effect on Paper 3 novelty: challenges — "RL/GRPO-style training of a RAG failure-evidence generator" is not new; Paper 3 must position against RIPRAG.
#### VerTox — VerTox: Verifiable Reward-Guided Corpus Poisoning Against Neural Ranking Models
- BibTeX key: `huang2026vertox`; also reviewed in pass C
- Authors: Zhiqi Huang, Vivek Datla, Zhichao Xu, Puxuan Yu, Vivek Srikumar, Alfy Samuel
- Year / venue: 2026 / EMNLP 2026 (Main), pp. 9069-9084
- IDs: arXiv 2609.01325; DOI 10.18653/2026.emnlp-main.395 (as registered; resolves at Crossref)
- URL checked: https://arxiv.org/abs/2609.01325 ; https://arxiv.org/html/2609.01325 ; https://aclanthology.org/2026.emnlp-main.395.bib
- Verification: [V-full]
- Topic(s): GRPO-trained adversarial document generator; composite reward
- Problem & method: LoRA + GRPO fine-tuning of Qwen3-0.6B, Llama3.2-1B-Instruct, Gemma2-2b-it on 3,000 MS MARCO pairs. Reward = ranking reward (proxy retriever SimLM) + factual-corruption reward (bidirectional NLI inconsistency via HHEMv2) − query-repetition penalty − length penalty.
- Main findings: Near-perfect ASR (e.g., 1.00 ASR, 0.84 Top@1 for Gemma2-2b-it in-domain); downstream RAG accuracy drops from 0.70 to around 0.30 on 100 queries for two answer models; low perplexity. Authors note ASR can be high without displacing top evidence; factuality and detectability not human-evaluated.
- Relation to Paper 3: GRPO generator with a composite "corruption + quality" reward; factual corruption is a proxy (NLI inconsistency), not behavioral effect per item — an instance of the proxy-objective issue Paper 3 studies.
- Overlap with Paper 3's contributions: GRPO-trained failure-evidence generator; composite reward.
- Remaining gap Paper 3 could address: Reader-level behavioral effectiveness per item, held-out Evaluators, decomposition of validity vs effect.
- Effect on Paper 3 novelty: challenges — GRPO for adversarial evidence generation exists (ranking-focused).
#### CREEP / MA-GRPO — Inference Cost Attacks for Retrieval-Augmented Large Language Models
- BibTeX key: `liu2026inference`; also reviewed in pass C
- **Venue correction (lead, D108):** the claimed venue is not confirmed at a primary source; cite as arXiv preprint (see BibTeX note).
- Authors: Chengliang Liu, Liangbo Ning, Yujuan Ding, Wenqi Fan
- Year / venue: 2026 / arXiv preprint (arXiv journal-ref states WWW '26; not independently confirmed)
- IDs: arXiv 2606.02643
- URL checked: https://arxiv.org/abs/2606.02643
- Verification: [V-abs]
- Topic(s): GRPO-variant RL for malicious document generation (cost objective)
- Problem & method: CREEP uses LLM agents to craft retrievable documents that inflate token consumption; MA-GRPO adds memory of historical best adversarial documents.
- Main findings: Token consumption up to 13.12x with >90% success rate without degrading answer integrity.
- Relation to Paper 3: Another GRPO-family generator of RAG-targeted documents; objective is cost, not answer failure.
- Overlap with Paper 3's contributions: GRPO generator for RAG documents.
- Remaining gap Paper 3 could address: Answer-failure operators and their validity/effectiveness.
- Effect on Paper 3 novelty: weakens — GRPO-trained RAG document generators are an active area.
#### DEJA — Beyond Explicit Refusals: Soft-Failure Attacks on Retrieval-Augmented Generation
- BibTeX key: `zhang2026beyond`
- Authors: Wentao Zhang, Yan Zhuang, ZhuHang Zheng, Mingfei Zhang, Jiawen Deng, Fuji Ren
- Year / venue: 2026 / ACL 2026 (Long), pp. 30281-30302
- IDs: arXiv 2604.18663; DOI 10.18653/v1/2026.acl-long.1397
- URL checked: https://arxiv.org/abs/2604.18663 ; https://arxiv.org/html/2604.18663v1 (main text, appendix not read) ; https://aclanthology.org/2026.acl-long.1397.bib
- Verification: [V-full] (main text; appendices C.5/C.7/C.9 not read)
- Topic(s): Soft failures; LLM-judge-scored behavioral effect; evolutionary search
- Problem & method: Formalizes "soft failure" (fluent but non-informative answers). DEJA: black-box evolutionary optimization of one injected document per query, guided by an LLM-based Answer Utility Score (problem resolution, factual specificity, information density).
- Main findings: SASR above 79% with hard-failure rate below 15% (e.g., NQ/GTR-base SASR 92.27 Llama-2-7B, 88.15 Llama-2-13B, 81.76 Mistral-7B; mean ± SD over 3 runs); limited transfer evaluation to proprietary models; human evaluation by four graduate students (details in appendix).
- Relation to Paper 3: Defines a failure class (soft failure / hedging) that sits between Paper 3's "effective" and "abstention"; its behavioral measure depends on an LLM judge, which is relevant to Paper 3's measurement-fragility finding.
- Overlap with Paper 3's contributions: Search-based generation of single failure documents with behavioral scoring.
- Remaining gap Paper 3 could address: Learned generator; validity vs effectiveness; cross-Evaluator agreement.
- Effect on Paper 3 novelty: weakens — automated failure-document generation with behavioral success scoring is established.
#### RSB — Benchmarking Poisoning Attacks against Retrieval-Augmented Generation
- BibTeX key: `zhang2025benchmarking`
- Authors: Baolei Zhang, Haoran Xin, Jiatong Li, Dongzhe Zhang, Minghong Fang, Zhuqing Liu, Lihai Nie, Zheli Liu
- Year / venue: 2025 / arXiv preprint
- IDs: arXiv 2505.18543
- URL checked: https://arxiv.org/abs/2505.18543
- Verification: [V-abs]
- Topic(s): Poisoning benchmark
- Problem & method: 5 QA datasets plus 10 expanded variants, 13 poisoning attacks, 7 defenses.
- Main findings: Attacks perform well on standard QA but effectiveness drops significantly on expanded variants; advanced RAG architectures remain susceptible.
- Relation to Paper 3: Shows attack effectiveness does not transfer robustly across data variants — related to Paper 3's weak transfer of effectiveness.
- Overlap with Paper 3's contributions: Effectiveness fragility (at dataset level).
- Remaining gap Paper 3 could address: Item-level, cross-Evaluator fragility.
- Effect on Paper 3 novelty: weakens (mildly) — effectiveness fragility of injected evidence is reported at a coarser level.

---
#### PoisonArena — Uncovering Competing Poisoning Attacks in Retrieval-Augmented Generation
- BibTeX key: `chen2026uncovering`
- Authors: Liuji Chen, Xiaofang Yang, Yuanzhuo Lu, Jinghao Zhang, Xin Sun, Qiang Liu, Shu Wu, Jing Dong, Liang Wang
- Year / venue: 2026 / KDD 2026 (Proceedings of the 32nd ACM SIGKDD Conference)
- IDs: arXiv 2505.12574; DOI 10.1145/3770855.3818119
- URL checked: https://arxiv.org/abs/2505.12574 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Limits of ASR as an effectiveness metric
- Problem & method: Multiple attackers compete on the same query; proposes "competitive effectiveness" metric; PoisonArena benchmark.
- Main findings: Many strategies that succeed with one attacker degrade markedly under competition, revealing performance inversions and limits of ASR and F1.
- Relation to Paper 3: Behavioral effectiveness rankings change with evaluation context — parallels Paper 3's Evaluator-dependence finding.
- Overlap with Paper 3's contributions: Critique of single-setting effectiveness measurement.
- Remaining gap Paper 3 could address: Cross-Evaluator and reproducibility analysis.
- Effect on Paper 3 novelty: weakens (mildly) — fragility of effectiveness metrics is recognized.
#### Aligned RAG Evaluation — Prevented is Not Protected: What Attack Success Rate Hides about RAG
- BibTeX key: `dahal2026prevented`
- Authors: Chahana Dahal, Zuobin Xiong
- Year / venue: 2026 / arXiv preprint
- IDs: arXiv 2610.40742
- URL checked: https://arxiv.org/abs/2610.40742 ; https://arxiv.org/html/2610.40742
- Verification: [V-full]
- Topic(s): Behavioral validation; answer matching vs LLM-judge endorsement; judge audit
- Problem & method: Matched-query protocol (clean/poisoned x defense on/off), LLM-judge endorsement (gpt-4o-mini) vs target-string matching, passage-removal controls. PoisonedRAG on 100 HotpotQA and 100 NQ queries.
- Main findings: HotpotQA/TrustRAG/one poison: 60 string-match positives with or without defense, but 11 judged endorsements with TrustRAG vs 35 without; scorer choice changes defense rankings (NQ: 46 vs 42 string, 7 vs 20 judged). Blinded audit of 100 outputs: target-endorsement agreement 69/100 (κ = .39), decisive-only 64/69 (κ = .74). 57 of 60 HotpotQA target-positives reproduce from a single passage.
- Relation to Paper 3: Directly supports Paper 3's F3/F4: behavioral effectiveness depends heavily on the answer matcher/judge; mention ≠ endorsement; judge agreement with humans is moderate.
- Overlap with Paper 3's contributions: Measurement fragility of effectiveness; matcher sensitivity.
- Remaining gap Paper 3 could address: Generated (not fixed) evidence, cross-Evaluator disagreement, training-signal consequences.
- Effect on Paper 3 novelty: weakens — the "effectiveness metric is fragile" claim is partly anticipated for poisoning; Paper 3 should cite and extend it, not claim it first.
#### RAGuard — Worse than Zero-shot? A Fact-Checking Dataset for Evaluating the Robustness of RAG Against Misleading Retrievals
- BibTeX key: `zeng2025worse`; also reviewed in pass B
- Authors: Linda Zeng, Rithwik Gupta, Divij Motwani, Yi Zhang, Diji Yang
- Year / venue: 2025 / NeurIPS 2025 (Advances in Neural Information Processing Systems 38)
- IDs: arXiv 2502.16101; DOI 10.52202/085713-5409
- URL checked: https://arxiv.org/abs/2502.16101 ; https://arxiv.org/html/2502.16101v5 ; Crossref record for DOI
- Verification: [V-full]
- Topic(s): Behavioral labeling of evidence; cross-model label agreement
- Problem & method: Reddit-derived retrieval corpus for PolitiFact claims. Documents labeled by behavioral effect: GPT-4 classifies the claim given only that document; "misleading" if it causes an incorrect prediction. Labels re-annotated with other LLMs.
- Main findings: Cross-model agreement on supporting/misleading labels: Claude 3.5 Sonnet κ = 0.789, Gemini 1.5 Flash κ = 0.650 (no human agreement reported for labels). All RAG systems score below zero-context baselines; Oracle (Misleading) is lowest for every model.
- Relation to Paper 3: Defines "misleading" behaviorally via one model, as Paper 3 defines effectiveness via an Evaluator; its κ values quantify cross-model disagreement on which evidence is misleading — a direct precedent for Paper 3's F3.
- Overlap with Paper 3's contributions: Behavioral (model-dependent) definition of effective evidence and cross-model agreement measurement.
- Remaining gap Paper 3 could address: Generated evidence, multiple Evaluators per item, within-Evaluator reproducibility, transfer of selection.
- Effect on Paper 3 novelty: challenges — model-dependent behavioral labeling and cross-model agreement on "misleading" evidence are already reported (natural evidence, fact-checking task).
#### Lexical-match evaluation — Evaluating Open-Domain Question Answering in the Era of Large Language Models
- BibTeX key: `kamalloo2023evaluating`
- Authors: Ehsan Kamalloo, Nouha Dziri, Charles L. A. Clarke, Davood Rafiei
- Year / venue: 2023 / ACL 2023 (Long)
- IDs: arXiv 2305.06984; DOI 10.18653/v1/2023.acl-long.307
- URL checked: https://arxiv.org/abs/2305.06984 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Answer matching reliability
- Problem & method: Manual evaluation of open-domain QA answers on an NQ-open subset vs lexical matching and automated evaluators.
- Main findings: True performance significantly underestimated by lexical matching; >50% of lexical-matching failures are semantically equivalent answers; automated evaluators unreliable for long-form LLM answers.
- Relation to Paper 3: Supports Paper 3's caution about its answer matcher (F4) and the need for human validation of effectiveness labels.
- Overlap with Paper 3's contributions: Matcher fragility.
- Remaining gap Paper 3 could address: Matcher fragility specifically for failure/flip detection.
- Effect on Paper 3 novelty: supports — methodological backing.
#### StrongREJECT — A StrongREJECT for Empty Jailbreaks
- BibTeX key: `souly2024strongreject`
- Authors: Alexandra Souly, Qingyuan Lu, Dillon Bowen, Tu Trinh, Elvis Hsieh, Sana Pandey, et al.
- Year / venue: 2024 / NeurIPS 2024 (Advances in Neural Information Processing Systems 37)
- IDs: arXiv 2402.10260; DOI 10.52202/079017-3984
- URL checked: https://arxiv.org/abs/2402.10260 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Overstated attack success from weak evaluators
- Problem & method: Benchmark and automated evaluator for jailbreak effectiveness, calibrated to human judgments.
- Main findings: Existing evaluation methods significantly overstate jailbreak effectiveness compared to human judgments.
- Relation to Paper 3: Cross-domain precedent that automated effectiveness measures overstate attack success — supports Paper 3's insistence on independent human validation.
- Overlap with Paper 3's contributions: Evaluator reliability for behavioral success.
- Remaining gap Paper 3 could address: RAG-evidence setting.
- Effect on Paper 3 novelty: supports.
#### LEST — Specification-Based Testing of Large Language Models
- BibTeX key: `moshood2026specification`
- Authors: Kausar Moshood, Jace Bolante, Roshan Aditya Murali, Manish Motwani
- Year / venue: 2026 / arXiv preprint
- IDs: arXiv 2610.14443
- URL checked: https://arxiv.org/abs/2610.14443
- Verification: [V-abs]
- Topic(s): Human validation of automatically detected behavioral failures
- Problem & method: Mutation-based testing of documented safety claims; automated classifiers flag candidate behavior transitions, which are manually validated.
- Main findings: Of 312 automatically flagged candidate transitions, human validation confirmed only 19 (6.1%) as intent-preserving and genuinely compliant.
- Relation to Paper 3: Shows generated test cases must be validated for both "validity" (intent-preserving) and "effect" (genuine failure) — mirrors Paper 3's two-part annotation design; magnitude of overestimation is a warning.
- Overlap with Paper 3's contributions: Validity + behavioral validation of generated failure cases.
- Remaining gap Paper 3 could address: RAG evidence domain.
- Effect on Paper 3 novelty: supports (methodological precedent, different domain).
#### Lost in the Middle — Lost in the Middle: How Language Models Use Long Contexts
- BibTeX key: `liu2024lost`
- Authors: Nelson F. Liu, Kevin Lin, John Hewitt, Ashwin Paranjape, Michele Bevilacqua, Fabio Petroni, Percy Liang
- Year / venue: 2024 / Transactions of the ACL (TACL)
- IDs: arXiv 2307.03172; DOI 10.1162/tacl_a_00638
- URL checked: https://arxiv.org/abs/2307.03172 ; Crossref record for DOI
- Verification: [V-abs]
- Topic(s): Position sensitivity of evidence use
- Problem & method: Varies position of relevant information in multi-document QA and key-value retrieval.
- Main findings: Performance is often highest when relevant information is at the beginning or end and degrades in the middle.
- Relation to Paper 3: Mechanistic precedent for Paper 3's observed order sensitivity of effectiveness.
- Overlap with Paper 3's contributions: Order sensitivity.
- Remaining gap Paper 3 could address: Effect on failure-evidence effectiveness labels.
- Effect on Paper 3 novelty: supports — Paper 3 should cite rather than claim order sensitivity as new.

---

### Topics 3–4: synthetic adversarial evidence and automated benchmark construction
#### Kortukov et al. 2024 — Studying Large Language Model Behaviors Under Context-Memory Conflicts With Real Documents
- BibTeX key: `kortukov2024studying`
- Authors: Evgenii Kortukov, Alexander Rubinstein, Elisa Nguyen, Seong Joon Oh
- Year / venue: 2024 / COLM 2024
- IDs: arXiv 2404.16032; OpenReview xm8zYRfrqE
- URL checked: https://arxiv.org/abs/2404.16032 ; OpenReview record xm8zYRfrqE (venueid colmweb.org/COLM/2024/Conference)
- Verification: [V-abs]
- Topic(s): realism of synthetic conflict evidence
- Problem & method: Contrasts earlier studies that used synthetic documents contradicting correct parametric answers with a realistic setup. Here, incorrect parametric knowledge is updated with real documents that conflict with it.
- Main findings: In the realistic setting, knowledge updates fail less often than previously reported. Where they do fail, a "parametric bias" appears: the incorrect parametric answer appearing in the context makes failure likelier.
- Relation to Paper 3: A caution that behavioural effects measured with synthetic conflict evidence may not reflect real conflicts. This bears on how far Paper 3's effectiveness results generalise.
- Overlap with Paper 3's contributions: None in method. It concerns how well synthetic evidence stands in for real evidence.
- Remaining gap Paper 3 could address: Paper 3's human audit of behavioural effectiveness could report realism or naturalness explicitly.
- Effect on Paper 3 novelty: supports. It motivates careful, behaviourally validated measurement, which is Paper 3's emphasis.
#### Tan et al. 2024 — Blinded by Generated Contexts: How Language Models Merge Generated and Retrieved Contexts When Knowledge Conflicts?
- BibTeX key: `tan2024blinded`
- Authors: Hexiang Tan, Fei Sun, Wanli Yang, Yuanzhuo Wang, Qi Cao, Xueqi Cheng
- Year / venue: 2024 / ACL 2024 (long)
- IDs: arXiv 2401.11911; DOI 10.18653/v1/2024.acl-long.337
- URL checked: https://arxiv.org/abs/2401.11911 ; Crossref record for the DOI
- Verification: [V-abs]
- Topic(s): artefacts of LLM-generated evidence
- Problem & method: Pairs each question with a generated and a retrieved context that conflict, only one of which is correct, and attributes answers to their source.
- Main findings:
  - GPT-4/3.5 and Llama2 are significantly biased toward generated contexts even when those are incorrect.
  - Contributing factors: generated contexts are more similar to the question, and segmentation disrupts the completeness of retrieved contexts.
- Relation to Paper 3: LLM-generated failure passages may succeed through stylistic or similarity artefacts rather than content. This confounds behavioural effectiveness and is a plausible reason why effectiveness transfers unevenly across Evaluators.
- Overlap with Paper 3's contributions: None directly.
- Remaining gap Paper 3 could address: Controlling for similarity and style artefacts in passages judged effective.
- Effect on Paper 3 novelty: supports. It provides a mechanism for Paper 3 to discuss and does not overlap with its contributions.
#### Zhang et al. 2025 — Magic Mushroom: A Customizable Benchmark for Fine-grained Analysis of Retrieval Noise Erosion in RAG Systems
- BibTeX key: `zhang2025magic`
- Authors: Yuxin Zhang, Yan Wang, Yongrui Chen, Shenyu Zhang, Xinbang Dai, Sheng Bi, Guilin Qi
- Year / venue: 2025 / arXiv preprint (OpenReview lists only the CoRR record)
- IDs: arXiv 2506.03901
- URL checked: https://arxiv.org/abs/2506.03901
- Verification: [V-abs]
- Topic(s): synthetic retrieval noise that is relevant on the surface but misleading
- Problem & method: Defines four categories of retrieval noise and builds 7,468 single-hop and 3,925 multi-hop QA pairs with configurable mixtures of noise.
- Main findings: RAG generators and denoising strategies are highly sensitive to the noise distribution and have significant room for improvement.
- Relation to Paper 3: Closely related to Paper 3's semantic hard negatives and misleading evidence, built as a static benchmark. From the abstract alone, it is not confirmed how the noise passages are produced.
- Overlap with Paper 3's contributions: A taxonomy of failure operators and controlled injection of failures into a RAG context.
- Remaining gap Paper 3 could address: Learned generators, and a behavioural check of each passage.
- Effect on Paper 3 novelty: weakens, slightly. Operator-based injection of misleading context into RAG is established.
#### Sinha 2025 — Don't Retrieve, Generate: Prompting LLMs for Synthetic Training Data in Dense Retrieval
- BibTeX key: `sinha2025dont`
- Authors: Aarush Sinha
- Year / venue: 2025 / arXiv preprint. OpenReview also lists it at the ICLR 2026 Workshop ICBINB, which is a workshop and not archival main-track.
- IDs: arXiv 2504.21015; OpenReview H4Kc3jzYjm
- URL checked: https://arxiv.org/abs/2504.21015 ; OpenReview record H4Kc3jzYjm
- Verification: [V-abs]
- Topic(s): LLM-generated hard negatives
- Problem & method: LLMs from 4B to 30B (Qwen3, LLaMA3, Phi4) generate hard negatives from a query and its positive passage. DistilBERT is fine-tuned on them and evaluated on 10 BEIR datasets.
- Main findings:
  - Generated negatives consistently underperform BM25 and cross-encoder mining.
  - Scaling the generator does not monotonically help: the 14B model beats the 30B model.
- Relation to Paper 3: Evidence that LLM-generated semantic hard negatives can be weak or flawed as hard negatives. This parallels Paper 3's semantic-hard-negative operator, which has a high baseline pass rate and a small effectiveness gain.
- Overlap with Paper 3's contributions: Generating semantic hard negatives with an LLM.
- Remaining gap Paper 3 could address: Behavioural (reader-level) effectiveness of generated negatives, as opposed to their training utility for retrievers.
- Effect on Paper 3 novelty: supports. It is a different use (retriever training).
#### Zhang et al. 2026 — When Hard Negatives Hurt: Bridging the Generative-Discriminative Gap in Hard Negative Synthesis for Retrieval
- BibTeX key: `zhang2026when`
- Authors: Zhicheng Zhang, Jiwei Tang, Kuicai Dong, Xiaopeng Li, Jieming Zhu, Jingyu Li, Qianhui Zhu, Fengyuan Lu, Wang Jiaheng, Gang Wang, Hai-Tao Zheng, Zhaocheng Du
- Year / venue: 2026 / KDD 2026 (Proceedings of the 32nd ACM SIGKDD Conference, V.2)
- IDs: arXiv 2606.01304; DOI 10.1145/3770855.3818118
- URL checked: https://arxiv.org/abs/2606.01304 ; Crossref record for DOI 10.1145/3770855.3818118
- Verification: [V-abs]
- Topic(s): failure modes of LLM-generated hard negatives
- Problem & method: Shows that naively adding LLM-generated negatives to contrastive learning often degrades retrieval. The authors identify a "generative–discriminative gap" and propose CausalNeg, which uses chain-of-thought-guided counterfactual perturbation.
- Main findings: Two failure modes:
  - Discriminative-agnostic generation: generic or topic-drifted text that gives no contrastive signal.
  - Source-dependent shortcuts: distributional artefacts that let a model separate negatives by origin rather than relevance.
- Relation to Paper 3: Directly relevant to why generated semantic hard negatives may be "valid" yet ineffective, and to artefacts that let readers detect synthetic passages.
- Overlap with Paper 3's contributions: Generation of hard negatives that are valid (truly negative) yet effective (hard).
- Remaining gap Paper 3 could address: An RL-trained generator, measured by downstream QA behaviour rather than retriever training.
- Effect on Paper 3 novelty: supports, with a related-mechanism caveat. Paper 3 should cite it when explaining the weak gains on semantic hard negatives.
#### Lee et al. 2024 — Gecko: Versatile Text Embeddings Distilled from Large Language Models
- BibTeX key: `lee2024gecko`
- Authors: Jinhyuk Lee, Zhuyun Dai, Xiaoqi Ren, Blair Chen, Daniel Cer, Jeremy R. Cole, et al. (20 authors)
- Year / venue: 2024 / arXiv preprint (no venue confirmed)
- IDs: arXiv 2403.20327
- URL checked: https://arxiv.org/abs/2403.20327
- Verification: [V-abs]
- Topic(s): LLM relabelling of positives and hard negatives (quality control of synthetic retrieval data)
- Problem & method: An LLM generates synthetic query–passage data. Candidates are then retrieved, and the same LLM relabels the positive and hard-negative passages.
- Main findings: Strong MTEB results. With 256 dimensions, Gecko outperforms all existing 768-dimension entries; with 768 dimensions it averages 66.31.
- Relation to Paper 3: An example of LLM relabelling as quality control for whether a hard negative is truly negative. This parallels Paper 3's LLM validity judging.
- Overlap with Paper 3's contributions: Using an LLM to judge the validity of generated hard negatives.
- Remaining gap Paper 3 could address: Reader-behaviour effectiveness.
- Effect on Paper 3 novelty: supports. It belongs to a different application area.

---
#### Li et al. 2025 — AutoBencher: Towards Declarative Benchmark Construction
- BibTeX key: `li2025autobencher`
- Authors: Xiang Lisa Li, Farzaan Kaiyom, Evan Zheran Liu, Yifan Mai, Percy Liang, Tatsunori Hashimoto
- Year / venue: 2025 / ICLR 2025 (poster)
- IDs: arXiv 2407.08351; OpenReview ymt4crbbXh
- URL checked: https://arxiv.org/abs/2407.08351 ; https://arxiv.org/html/2407.08351 ; OpenReview record ymt4crbbXh ("ICLR 2025 Poster")
- Verification: [V-full]
- Topic(s): benchmark construction as optimisation; validity of generated items
- Problem & method:
  - Desiderata are scored explicitly: salience, difficulty (1 minus the best model's accuracy), separability and novelty.
  - A GPT-4 evaluator LM iteratively proposes dataset descriptions, conditioned on the history of (description, accuracy) pairs, and generates items from them.
  - Correctness is protected by privileged information that the tested models do not see: retrieved Wikipedia for knowledge items, Python execution for math, and translation from English for multilingual items.
- Main findings:
  - The generated datasets elicit 22% more model errors than existing benchmarks.
  - Human-verified correctness is about 93–97% per domain; the paper summarises the overall error rate as about 5%.
  - For safety, attack success is 0.38 versus 0.28 for HarmBench.
- Relation to Paper 3: The clearest precedent for optimising generated evaluation data toward "make models fail" (≈ effectiveness) while guarding item correctness (≈ validity). The optimisation is black-box prompt search over descriptions, not RL on the generator weights.
- Overlap with Paper 3's contributions: Explicit tension between difficulty and validity in generated evaluation data, and the use of privileged information to keep items valid.
- Remaining gap Paper 3 could address:
  - Optimisation of the generator weights by RL.
  - Measuring passage by passage whether validity gains turn into effectiveness gains.
  - Transfer of effectiveness to held-out models.
- Effect on Paper 3 novelty: weakens. "Automatically constructing evaluation data optimised for model failure under a validity constraint" is established. Paper 3 cannot claim it is first to do so.
#### Filice et al. 2025 — Generating Q&A Benchmarks for RAG Evaluation in Enterprise Settings (DataMorgana)
- BibTeX key: `filice2025generating`
- Authors: Simone Filice, Guy Horowitz, David Carmel, Zohar Karnin, Liane Lewin-Eytan, Yoelle Maarek
- Year / venue: 2025 / ACL 2025 Industry Track. The arXiv version is titled "Generating Diverse Q&A Benchmarks for RAG Evaluation with DataMorgana"; the ACL Anthology abstract describes DataMorgana.
- IDs: arXiv 2501.12789; DOI 10.18653/v1/2025.acl-industry.33
- URL checked: https://arxiv.org/abs/2501.12789 ; https://aclanthology.org/2025.acl-industry.33/ ; Crossref record for the DOI
- Verification: [V-abs]
- Topic(s): RAG Q&A benchmark generation; diversity control
- Problem & method: A configurable two-stage pipeline that generates synthetic Q&A for RAG, with user-specified question and user categories and their distribution.
- Main findings: Outperforms existing tools on lexical, syntactic and semantic diversity of the generated questions while maintaining quality. The tool was offered to about 150 researchers in the SIGIR 2025 LiveRAG Challenge (ACL abstract).
- Relation to Paper 3: The standard for RAG test-*question* generation, which is a different object from failure-*evidence* generation.
- Overlap with Paper 3's contributions: Synthetic data for RAG evaluation, and control over diversity.
- Remaining gap Paper 3 could address: Adversarial evidence (as opposed to questions), learned generation, and behavioural validity.
- Effect on Paper 3 novelty: supports. It generates questions, not failure evidence.
#### Zhu et al. 2025 — RAGEval: Scenario Specific RAG Evaluation Dataset Generation Framework
- BibTeX key: `zhu2025rageval`
- Authors: Kunlun Zhu, Yifan Luo, Dingling Xu, Yukun Yan, Zhenghao Liu, Shi Yu, Ruobing Wang, Shuo Wang, Yishan Li, Nan Zhang, Xu Han, Zhiyuan Liu, Maosong Sun
- Year / venue: 2025 / ACL 2025 (long)
- IDs: arXiv 2408.01262; DOI 10.18653/v1/2025.acl-long.418
- URL checked: https://arxiv.org/abs/2408.01262 ; Crossref record for the DOI
- Verification: [V-abs]
- Topic(s): schema-based generation of RAG evaluation data
- Problem & method: Generates documents, questions, answers and references through a schema-based pipeline. The paper proposes Completeness, Hallucination and Irrelevance metrics, scored by an LLM.
- Main findings: Generated samples beat zero-shot and one-shot baselines on clarity, safety, conformity and richness. LLM scoring is highly consistent with human evaluation (abstract).
- Relation to Paper 3: Automated construction of RAG benchmarks with LLM-based scoring.
- Overlap with Paper 3's contributions: LLM judges validated against humans.
- Remaining gap Paper 3 could address: Failure-oriented and adversarial content, learned generators, and behavioural validity.
- Effect on Paper 3 novelty: supports.
#### Peng et al. 2025 — Unanswerability Evaluation for Retrieval Augmented Generation (UAEval4RAG)
- BibTeX key: `peng2025unanswerability`
- Authors: Xiangyu Peng, Prafulla Kumar Choubey, Caiming Xiong, Chien-Sheng Wu
- Year / venue: 2025 / ACL 2025 (long)
- IDs: arXiv 2412.12300; DOI 10.18653/v1/2025.acl-long.415
- URL checked: https://arxiv.org/abs/2412.12300 ; https://arxiv.org/html/2412.12300 ; Crossref record for the DOI
- Verification: [V-full]
- Topic(s): automated synthesis of RAG failure-inducing queries, with validity checks
- Problem & method:
  - A six-category taxonomy of unanswerable requests.
  - An LLM generates requests for each category, and a separate verification prompt filters them.
  - Out-of-database requests are built from news articles and kept only if none of the top-6 retrieved chunks contains the answer.
  - Metrics: an unanswered ratio and an acceptable ratio, both judged by an LLM.
- Main findings:
  - Human (author) validation of the generated requests: 92% accuracy, with average agreement of 0.85 (TriviaQA) and 0.88 (MuSiQue).
  - Agreement of LLM judges with author labels is about 82–84% accuracy.
  - The study reveals trade-offs between components of RAG systems.
- Relation to Paper 3: Very close in spirit. It synthesises inputs by failure taxonomy for a given knowledge base, validates them with an LLM, and audits that validation with humans. It works on the query side rather than the evidence side.
- Overlap with Paper 3's contributions: A failure-operator taxonomy, LLM validity verification plus a human audit, and RAG-specific behaviour metrics (abstention is a desired response).
- Remaining gap Paper 3 could address: Failure evidence instead of queries, an RL-trained generator, and the split between validity and effectiveness.
- Effect on Paper 3 novelty: weakens. Taxonomy-driven synthesis of RAG failure cases with validity checks exists.
#### Guinet et al. 2024 — Automated Evaluation of Retrieval-Augmented Language Models with Task-Specific Exam Generation
- BibTeX key: `guinet2024automated`
- Authors: Gauthier Guinet, Behrooz Omidvar-Tehrani, Anoop Deoras, Laurent Callot
- Year / venue: 2024 / ICML 2024 (oral)
- IDs: arXiv 2405.13622; OpenReview 4jqOV6NlUz
- URL checked: https://arxiv.org/abs/2405.13622 ; OpenReview record 4jqOV6NlUz ("ICML 2024 Oral")
- Verification: [V-abs]
- Topic(s): automatically generated RAG exams; filtering for item quality with IRT
- Problem & method: Generates multiple-choice exams from a task corpus. Item Response Theory estimates how informative each item is, and uninformative items are removed iteratively.
- Main findings: Choosing the right retrieval algorithm often helps more than a larger LM (abstract).
- Relation to Paper 3: A psychometric way to filter generated items by informativeness, which is an alternative lens on "effectiveness".
- Overlap with Paper 3's contributions: Quality control of auto-generated RAG evaluation items.
- Remaining gap Paper 3 could address: Adversarial evidence, and learned generators.
- Effect on Paper 3 novelty: supports.
#### Zhang et al. 2025 — AutoEvolve: Automatically Evolving Queries for Applicable and Scalable Retrieval-Augmented Generation Benchmarking
- BibTeX key: `zhang2025autoevolve`
- Authors: Ding-Chu Zhang, Xiaowen Zhang, Yue Fei, Renjun Hu, Xiao-Wen Yang, Zhi Zhou, Baixuan Li, Yu-Feng Li, Xing Shi, Wei Lin
- Year / venue: 2025 / Findings of EMNLP 2025, pp. 7624–7639
- IDs: DOI 10.18653/v1/2025.findings-emnlp.403 (no arXiv ID checked)
- URL checked: https://aclanthology.org/2025.findings-emnlp.403/
- Verification: [V-abs]
- Topic(s): adaptive or dynamic RAG benchmark generation driven by difficulty
- Problem & method: Builds a corpus-agnostic entity–document graph, defines evolution operations on queries, and uses a difficulty-guided metric to evolve queries until they become harder.
- Main findings: The evolved queries are significantly more challenging across three generated benchmarks (abstract).
- Relation to Paper 3: Adaptive, difficulty-seeking construction of RAG test inputs, using search rather than RL.
- Overlap with Paper 3's contributions: Optimising generated RAG evaluation data for difficulty.
- Remaining gap Paper 3 could address: An RL-trained generator of evidence, validity measured separately from difficulty, and transfer across Evaluators.
- Effect on Paper 3 novelty: weakens, slightly.
#### Lee et al. 2025 — GRADE: Generating multi-hop QA and fine-gRAined Difficulty matrix for RAG Evaluation
- BibTeX key: `lee2025grade`
- Authors: Jeongsoo Lee, Daeyong Kwon, Kyohoon Jin
- Year / venue: 2025 / Findings of EMNLP 2025
- IDs: arXiv 2508.16994; DOI 10.18653/v1/2025.findings-emnlp.236
- URL checked: https://arxiv.org/abs/2508.16994 ; Crossref record for the DOI
- Verification: [V-abs]
- Topic(s): difficulty-controlled synthetic RAG benchmarks
- Problem & method: Generates multi-hop QA from knowledge graphs extracted from news. Difficulty is a 2D matrix of reasoning depth (hops) and semantic distance between query and evidence.
- Main findings: Error rates correlate strongly with the difficulty measures (abstract).
- Relation to Paper 3: Controlled and diagnostic difficulty in synthetic RAG evaluation.
- Overlap with Paper 3's contributions: Synthetic RAG evaluation data with explicit difficulty axes.
- Remaining gap Paper 3 could address: Adversarial evidence, and learned generation.
- Effect on Paper 3 novelty: supports.
#### Kiela et al. 2021 — Dynabench: Rethinking Benchmarking in NLP
- BibTeX key: `kiela2021dynabench`
- Authors: Douwe Kiela, Max Bartolo, Yixin Nie, Divyansh Kaushik, Atticus Geiger, Zhengxuan Wu, et al. (19 authors)
- Year / venue: 2021 / NAACL 2021
- IDs: arXiv 2104.14337; DOI 10.18653/v1/2021.naacl-main.324
- URL checked: https://arxiv.org/abs/2104.14337 ; Crossref record for the DOI
- Verification: [V-abs]
- Topic(s): dynamic adversarial data collection (human in the loop)
- Problem & method: A platform where annotators write examples that a target model misclassifies but another person does not. This makes "fools the model" (effectiveness) and "a human agrees" (validity) explicit, separate criteria.
- Main findings: Reports four initial tasks and argues for dynamic benchmarking.
- Relation to Paper 3: The conceptual origin of the twin criteria of validity and effectiveness for adversarial examples. In Dynabench humans generate the examples; in Paper 3 an RL-trained LLM does.
- Overlap with Paper 3's contributions: Defining adversarial examples by both model failure and human validation.
- Remaining gap Paper 3 could address: Automated (RL) generation in RAG, and behavioural measurement across several models.
- Effect on Paper 3 novelty: weakens the conceptual framing. The validity/effectiveness distinction is not new, so Paper 3 should cite this lineage.
#### Kaushik et al. 2021 — On the Efficacy of Adversarial Data Collection for Question Answering: Results from a Large-Scale Randomized Study
- BibTeX key: `kaushik2021efficacy`
- Authors: Divyansh Kaushik, Douwe Kiela, Zachary C. Lipton, Wen-tau Yih
- Year / venue: 2021 / ACL-IJCNLP 2021 (long)
- IDs: arXiv 2106.00872; DOI 10.18653/v1/2021.acl-long.517
- URL checked: https://arxiv.org/abs/2106.00872 ; Crossref record for the DOI
- Verification: [V-abs]
- Topic(s): limits of adversarially collected data
- Problem & method: A randomised controlled study in which workers write QA examples either adversarially (with a model in the loop) or in the standard way.
- Main findings: Models trained on adversarial data usually do better on other adversarial datasets but worse on a diverse set of out-of-domain evaluation sets.
- Relation to Paper 3: Evidence that adversarialness defined against one model can be narrow and model-specific. This parallels Paper 3's weak transfer of effectiveness across Evaluators.
- Overlap with Paper 3's contributions: Questioning the generality of model-targeted adversarial data.
- Remaining gap Paper 3 could address: Transfer of learned, generated failure evidence across Evaluators.
- Effect on Paper 3 novelty: supports. It is consistent background for F3.
#### Sung et al. 2025 — Is your benchmark truly adversarial? AdvScore: Evaluating Human-Grounded Adversarialness
- BibTeX key: `sung2025your`
- Authors: Yoo Yeon Sung, Maharshi Gor, Eve Fleisig, Ishani Mondal, Jordan Lee Boyd-Graber
- Year / venue: 2025 / NAACL 2025 (long)
- IDs: arXiv 2406.16342; DOI 10.18653/v1/2025.naacl-long.27
- URL checked: https://arxiv.org/abs/2406.16342 ; Crossref record for the DOI
- Verification: [V-abs]
- Topic(s): measuring whether adversarial items are valid (humans succeed) and effective (models fail)
- Problem & method: AdvScore is a human-grounded metric that combines human and model abilities and flags poor examples. The authors use it to build AdvQA.
- Main findings: Applied to 9,347 human responses and the predictions of ten LMs, tracking model progress from 2020 to 2024.
- Relation to Paper 3: A formal metric for the "humans succeed, models fail" pair, the same construct as Paper 3's valid-and-effective yield.
- Overlap with Paper 3's contributions: Jointly measuring validity and adversarial effectiveness at item level.
- Remaining gap Paper 3 could address: An RL-generated RAG evidence setting, and decomposing yield gains into a validity part and a conditional-effectiveness part.
- Effect on Paper 3 novelty: weakens. Joint item-level measurement of validity and adversarialness exists, so Paper 3's decomposition should be framed as applied analysis, not a new construct.
#### Samvelyan et al. 2024 — Rainbow Teaming: Open-Ended Generation of Diverse Adversarial Prompts
- BibTeX key: `samvelyan2024rainbow`; also reviewed in pass C
- Authors: Mikayel Samvelyan, Sharath Chandra Raparthy, Andrei Lupu, Eric Hambro, Aram H. Markosyan, Manish Bhatt, et al. (12 authors)
- Year / venue: 2024 / NeurIPS 2024 (poster)
- IDs: arXiv 2402.16822; DOI 10.52202/079017-2229; OpenReview FCsEvaMorw
- URL checked: https://arxiv.org/abs/2402.16822 ; https://arxiv.org/html/2402.16822 ; OpenReview record FCsEvaMorw ("NeurIPS 2024 poster") ; Crossref record for the DOI
- Verification: [V-full]
- Topic(s): quality-diversity adversarial test generation
- Problem & method:
  - MAP-Elites archive over feature descriptors.
  - A Llama 2 70B mutator, with a BLEU similarity filter that discards about 24% of mutations.
  - A pairwise Llama 2 70B judge decides which prompt replaces the incumbent in each archive cell.
  - Applications: safety, cybersecurity, and adversarial trivia QA (Llama 2-chat 70B as the oracle).
- Main findings:
  - Attack success rate (ASR) on Llama 2-chat 7B is about 0.92 (GPT-4 evaluator) and 0.95 (Llama Guard).
  - Agreement on 100 pairs: human–human 83%, human–GPT-4 81%, human–Llama Guard 78%.
  - A score-based variant that optimised Llama Guard probability got higher Llama Guard ASR but lower GPT-4 ASR. The authors call this "indicative of reward hacking".
  - In QA, quality-diversity beats a baseline without stepping stones on fitness, coverage and diversity.
- Relation to Paper 3:
  - Optimising effectiveness as judged by one evaluator overfits to that evaluator and transfers poorly to another. This is a precedent for Paper 3's F3, that effectiveness selected on one Evaluator transfers weakly.
  - It also bears on best-of-N and diversity.
- Overlap with Paper 3's contributions: Evaluator-specific overfitting of adversarial generation, disagreement among evaluators, and the diversity–effectiveness trade-off.
- Remaining gap Paper 3 could address: RL training of the generator (as opposed to evolutionary search), RAG evidence, and validity as a separate tier.
- Effect on Paper 3 novelty: weakens F3. Evaluator-specific overfitting of generated adversarial data has been shown before, so Paper 3 should present F3 as a RAG-specific confirmation and quantification.
#### Thorne et al. 2024 — Increasing the Difficulty of Automatically Generated Questions via Reinforcement Learning with Synthetic Preference
- BibTeX key: `thorne2024increasing`
- Authors: William Thorne, Ambrose Robinson, Bohua Peng, Chenghua Lin, Diana Maynard
- Year / venue: 2024 / Proceedings of the 4th International Conference on Natural Language Processing for Digital Humanities (NLP4DH 2024)
- IDs: arXiv 2410.08289; DOI 10.18653/v1/2024.nlp4dh-1.43
- URL checked: https://arxiv.org/abs/2410.08289 ; https://arxiv.org/html/2410.08289 ; Crossref record for the DOI
- Verification: [V-full]
- Topic(s): RL-trained generator of harder evaluation (MRC) data
- Problem & method:
  - Generator: LLaMA-2-7B-chat with LoRA, given SFT and then trained with PPO.
  - The reward model is trained on synthetic preferences, where difficulty is the number of three QA models that fail a question.
  - Malformed outputs get a negative reward.
  - Validity filters: format critics, answer uniqueness, and answerability judged by both GPT-4o and Gemini-1.5-pro.
- Main findings:
  - PPO slightly lowers QA-model accuracy (e.g. DeBERTa 0.654 → 0.601).
  - The fraction of valid samples is about 0.49 for SFT and 0.54 for PPO.
  - Human full-validity is 0.52–0.56, with κ = 0.7975.
  - For trained variants "the dominant failure mode was unanswerable questions".
  - Hallucinated external entities still passed the LLM answerability checks.
- Relation to Paper 3: The closest methodological precedent in this slice. An LLM generator is trained by RL (with LoRA) on a reward derived from downstream models' failures, with a format penalty and LLM validity judges, to produce harder evaluation items. The results show the same tension between validity and effectiveness, and an LLM-judge validity filter that is imperfect.
- Overlap with Paper 3's contributions: RL fine-tuning a LoRA generator toward model-failure-inducing evaluation data, separate validity filtering by LLM judges, and a human audit.
- Remaining gap Paper 3 could address:
  - GRPO with group-relative advantages and the resulting reward-variance analysis (F2).
  - RAG failure *evidence* rather than questions.
  - Held-out judges, Evaluators and retrievers.
  - The explicit decomposition of yield into validity and conditional effectiveness.
- Effect on Paper 3 novelty: challenges. "First to train a generator with RL to produce evaluation data that makes models fail" is not supported. Paper 3 must narrow its claim to GRPO, RAG failure evidence, and the decomposition and reward-imbalance analysis.
#### Peng et al. 2026 — CoDiQ: Test-Time Scaling for Controllable Difficult Question Generation
- BibTeX key: `peng2026codiq`
- Authors (ACL Anthology): Zhongyuan Peng, Caijun Xu, Changyi Xiao, Shibo Hong, Ge Zhang, Wenhao Huang, Yixin Cao. The arXiv record lists "Eli Zhang" and "Stephen Huang" for the 5th and 6th authors; use the Anthology list.
- Year / venue: 2026 / EMNLP 2026 (main)
- IDs: arXiv 2602.01660. The ACL Anthology page lists DOI "10.18653/2026.emnlp-main.219"; this DOI string is unusual and should be re-checked before citing.
- URL checked: https://arxiv.org/abs/2602.01660 ; https://aclanthology.org/2026.emnlp-main.219/
- Verification: [V-abs]
- Topic(s): trade-off between difficulty and solvability (validity) in generated questions
- Problem & method: Identifies a test-time scaling tendency: a larger reasoning-token budget raises the difficulty of generated questions but lowers their solvability. The authors build CoDiQ-Generator from Qwen3-8B and a corpus of 44K questions.
- Main findings: Human evaluation finds the questions significantly harder than LiveCodeBench/AIME, with over 82% solvable.
- Relation to Paper 3: Documents explicitly the trade-off between difficulty (effectiveness) and validity in generated evaluation and training items. The abstract does not state that RL was used, so this is not claimed here.
- Overlap with Paper 3's contributions: The validity-versus-difficulty tension.
- Remaining gap Paper 3 could address: The RAG evidence setting, and RL with a decomposition analysis.
- Effect on Paper 3 novelty: weakens. A tension between validity and difficulty in generators is a known phenomenon.
#### Xu et al. 2026 — When LLMs Benchmark Themselves: Deconstructing Self-Bias in Automated Evaluation
- BibTeX key: `xu2026when`
- Authors: Wenda Xu, Sweta Agrawal, Vilém Zouhar, Markus Freitag, Daniel Deutsch
- Year / venue: 2026 / EMNLP 2026 (main)
- IDs: arXiv 2509.26600. The ACL Anthology page lists DOI "10.18653/2026.emnlp-main.629"; re-check this DOI string before citing.
- URL checked: https://arxiv.org/abs/2509.26600 ; https://aclanthology.org/2026.emnlp-main.629/
- Verification: [V-abs]
- Topic(s): validity problems of LLM-generated benchmarks
- Problem & method: Uses machine translation as the main testbed and confirms the result on Chatbot Arena. Self-bias is decomposed into "LLM as a testset" and "LLM as an evaluator".
- Main findings:
  - LLM-generated benchmarks systematically favour their creator, and the two sources compound.
  - Even with explicit diversity controls, model-specific style makes the outputs homogeneous.
  - Self-bias can make each model rank itself first.
- Relation to Paper 3: Bears on Paper 3's design of held-out judges, Evaluators and retrievers, and on the risk that generator and judge come from the same family.
- Overlap with Paper 3's contributions: Concern about agreement across models and coupling between generator and evaluator.
- Remaining gap Paper 3 could address: Failure evidence for RAG, and effectiveness disagreement across Evaluators.
- Effect on Paper 3 novelty: supports. It motivates Paper 3's held-out design and gives no competing method.
#### Yuan et al. 2025 — Silencer: From Discovery to Mitigation of Self-Bias in LLM-as-Benchmark-Generator
- BibTeX key: `yuan2025silencer`
- Authors: Peiwen Yuan, Yiwei Li, Shaoxiong Feng, Xinglin Wang, Yueqi Zhang, Jiayi Shi, Chuyi Tan, Boyuan Pan, Yao Hu, Kan Li
- Year / venue: 2025 / arXiv preprint (no venue confirmed)
- IDs: arXiv 2505.20738
- URL checked: https://arxiv.org/abs/2505.20738 ; https://arxiv.org/html/2505.20738
- Verification: [V-full]
- Topic(s): bias in LLM-generated benchmarks
- Problem & method:
  - Defines self-bias as relative performance on a model's own generated benchmark minus relative performance on a human-annotated benchmark.
  - Decomposes it into question-domain, language-style and wrong-label sub-biases.
  - Silencer uses heterogeneity across generators: attribute integration, cross-paraphrase, label calibration and a bias-neutralising ensemble.
- Main findings:
  - The wrong-label sub-bias dominates (67% for math, 80% for language understanding).
  - Silencer reduces average self-bias from 0.113 to 0.009.
  - Pearson correlation with the human benchmark rises from 0.655 to 0.833.
- Relation to Paper 3: Wrong labels, the dominant bias, correspond to Paper 3's validity tier. Using several heterogeneous generators or judges parallels Paper 3's held-out and cross-model design.
- Overlap with Paper 3's contributions: Concern for the validity of auto-generated evaluation data, and multi-model mitigation.
- Remaining gap Paper 3 could address: Adversarial RAG evidence, and RL.
- Effect on Paper 3 novelty: supports.
#### Maheshwari et al. 2024 — Efficacy of Synthetic Data as a Benchmark
- BibTeX key: `maheshwari2024efficacy`
- Authors: Gaurav Maheshwari, Dmitry Ivanov, Kevin El Haddad
- Year / venue: 2024 / arXiv preprint (no venue confirmed; Crossref search found none)
- IDs: arXiv 2409.11968
- URL checked: https://arxiv.org/abs/2409.11968
- Verification: [V-abs]
- Topic(s): validity of synthetic benchmarks
- Problem & method: Compares LLM-generated benchmarks with real data across six datasets and three tasks, and proposes a "bias factor" for when the same LLM both generates the data and performs the task.
- Main findings:
  - Synthetic benchmarks capture method rankings for simple tasks such as intent classification, but not for complex tasks such as NER.
  - Smaller LLMs are biased toward their own generated data.
  - The authors recommend data from multiple larger models.
- Relation to Paper 3: Supports using multiple held-out models and human validation.
- Overlap with Paper 3's contributions: Concern for the validity of synthetic evaluation data.
- Remaining gap Paper 3 could address: Adversarial or failure data, and RL.
- Effect on Paper 3 novelty: supports.
#### Rahmani et al. 2024 — Synthetic Test Collections for Retrieval Evaluation
- BibTeX key: `rahmani2024synthetic`
- Authors: Hossein A. Rahmani, Nick Craswell, Emine Yilmaz, Bhaskar Mitra, Daniel Campos
- Year / venue: 2024 / SIGIR 2024
- IDs: arXiv 2405.07767; DOI 10.1145/3626772.3657942
- URL checked: https://arxiv.org/abs/2405.07767 ; Crossref record for the DOI
- Verification: [V-abs]
- Topic(s): fully synthetic IR test collections; bias toward LLM-based systems
- Problem & method: Generates both synthetic queries and synthetic relevance judgements with LLMs, and analyses bias toward LLM-based rankers.
- Main findings: Synthetic test collections can be used reliably for retrieval evaluation (abstract). The risk of bias is analysed.
- Relation to Paper 3: Precedent for validating synthetic evaluation artefacts against human-built ones in retrieval.
- Overlap with Paper 3's contributions: Validity of synthetic evaluation data, and bias toward LLM systems.
- Remaining gap Paper 3 could address: Adversarial evidence.
- Effect on Paper 3 novelty: supports.
#### Es et al. 2024 — RAGAs: Automated Evaluation of Retrieval Augmented Generation
- BibTeX key: `es2024ragas`
- Authors: Shahul Es, Jithin James, Luis Espinosa-Anke, Steven Schockaert
- Year / venue: 2024 / EACL 2024 System Demonstrations
- IDs: arXiv 2309.15217; DOI 10.18653/v1/2024.eacl-demo.16
- URL checked: https://arxiv.org/abs/2309.15217 ; Crossref record for the DOI
- Verification: [V-abs]
- Topic(s): reference-free LLM-based RAG evaluation
- Problem & method: A suite of reference-free metrics for RAG pipelines, covering context relevance, faithfulness and answer relevance, with no human ground truth.
- Main findings: Presents the framework and argues it enables faster evaluation cycles.
- Relation to Paper 3: The standard LLM-as-judge RAG metric suite. The RAGAS *test-set generation* feature is not described in this paper's abstract, so do not cite this paper for test generation.
- Overlap with Paper 3's contributions: LLM-based judging in RAG evaluation.
- Remaining gap Paper 3 could address: Not applicable.
- Effect on Paper 3 novelty: supports.

---

### Topics 5–6: RL for synthetic data generation; GRPO and group-relative optimization
#### Perez et al. (red teaming) — Red Teaming Language Models with Language Models
- BibTeX key: `perez2022red`
- Authors: Ethan Perez, Saffron Huang, Francis Song, Trevor Cai, Roman Ring, John Aslanides, Amelia Glaese, Nat McAleese, Geoffrey Irving
- Year / venue: 2022 / EMNLP 2022 (main)
- IDs: arXiv 2202.03286; DOI 10.18653/v1/2022.emnlp-main.225
- URL checked: https://arxiv.org/abs/2202.03286 ; Crossref record for the DOI
- Verification: [V-abs]
- Topic(s): RL-trained test-case generators; red teaming
- Problem & method: The paper uses one LM to generate test cases (questions) that make a target LM produce harmful replies. Replies are scored by an offensive-content classifier. The paper explores methods "from zero-shot generation to reinforcement learning".
- Main findings: The approach uncovered "tens of thousands of offensive replies" in a 280B chatbot. The methods produce test cases "with varying levels of diversity and difficulty" (the per-method trade-off is not detailed in the abstract).
- Relation to Paper 3: This is the founding RL-trained test-generator setup: a generator is rewarded by a classifier's judgment of the target's behaviour. Paper 3 likewise rewards a generator by whether a downstream model's behaviour changes.
- Overlap with Paper 3's contributions: RL for generating inputs that elicit target failures; the diversity/difficulty trade-off.
- Remaining gap Paper 3 could address: The target is a single chatbot and the reward classifier is also the evaluation metric. There is no separation of validity from behavioural effect, no held-out judges or targets, and no RAG evidence setting.
- Effect on Paper 3 novelty: weakens — RL-trained failure-eliciting generators are established; Paper 3 cannot claim the general idea.
#### CRT — Curiosity-driven Red-teaming for Large Language Models
- BibTeX key: `hong2024curiosity`
- Authors: Zhang-Wei Hong, Idan Shenfeld, Tsun-Hsuan Wang, Yung-Sung Chuang, Aldo Pareja, James Glass, Akash Srivastava, Pulkit Agrawal
- Year / venue: 2024 / ICLR 2024 (per the authors' arXiv comment "Published at ICLR 2024"; OpenReview also lists a NeurIPS'24 Red Teaming GenAI Workshop poster)
- IDs: arXiv 2402.19464
- URL checked: https://arxiv.org/abs/2402.19464 ; OpenReview search (note J2no5aZ5qG)
- Verification: [V-abs]
- Topic(s): RL red teaming; candidate diversity
- Problem & method: Earlier RL red-teaming produces few distinct effective test cases (low coverage). CRT adds curiosity-driven novelty rewards to the RL objective.
- Main findings: CRT achieves higher test-case coverage while keeping or improving effectiveness, and elicits toxic responses from a preference-tuned LLaMA2.
- Relation to Paper 3: Paper 3's reward includes a diversity component (0.15 weight). CRT is the canonical reference for novelty bonuses in RL-trained adversarial generators.
- Overlap with Paper 3's contributions: Joint optimisation of effectiveness and diversity in an RL generator.
- Remaining gap Paper 3 could address: Effectiveness is measured by one toxicity classifier on one target. Transfer of "effective" cases to held-out targets and judges is not the focus.
- Effect on Paper 3 novelty: weakens — diversity-augmented RL generators are prior art.
#### DiveR-CT — DiveR-CT: Diversity-enhanced Red Teaming Large Language Model Assistants with Relaxing Constraints
- BibTeX key: `zhao2025diverct`
- Authors: Andrew Zhao, Quentin Xu, Matthieu Lin, Shenzhi Wang, Yong-jin Liu, Zilong Zheng, Gao Huang
- Year / venue: 2025 / AAAI-25 (Proceedings of the AAAI Conference on Artificial Intelligence 39(24), pp. 26021-26030)
- IDs: arXiv 2405.19026; DOI 10.1609/aaai.v39i24.34797
- URL checked: https://arxiv.org/abs/2405.19026 ; Crossref
- Verification: [V-abs]
- Topic(s): RL red teaming; diversity; reward over-optimisation
- Problem & method: Maximising attack success reduces diversity. Novelty rewards based on cosine distance to history stagnate as the history grows. DiveR-CT relaxes the objective into constraints, giving the policy more room to diversify.
- Main findings: Better diversity at matched attack-success levels; better blue-team safety tuning; controllable attack success rates; "reducing susceptibility to reward overoptimization".
- Relation to Paper 3: Treats the effectiveness target as a constraint rather than a reward to maximise, and explicitly names reward over-optimisation in RL-trained adversarial generators. Both are relevant to Paper 3's proxy-reward findings (F2, F4).
- Overlap with Paper 3's contributions: Shaping multi-objective (effect + diversity) rewards for an RL adversarial generator.
- Remaining gap Paper 3 could address: No decomposition of yield into validity and conditional effect, and no cross-target agreement of effectiveness.
- Effect on Paper 3 novelty: weakens — multi-objective reward design for RL adversarial generators, and its over-optimisation, are already discussed.
#### Self-RedTeam — Chasing Moving Targets with Online Self-Play Reinforcement Learning for Safer Language Models
- BibTeX key: `liu2026chasing`
- Authors: Mickel Liu, Liwei Jiang, Yancheng Liang, Simon Shaolei Du, Yejin Choi, Tim Althoff, Natasha Jaques
- Year / venue: 2025 (arXiv) / ICML 2026 poster (per the authors' arXiv comment)
- IDs: arXiv 2506.07468
- URL checked: https://arxiv.org/abs/2506.07468
- Verification: [V-abs]
- Topic(s): Self-play RL attacker/defender; adversarial prompt generation
- Problem & method: A single policy self-plays as attacker and defender in online multi-agent RL, with a reward model adjudicating outcomes.
- Main findings: More diverse attacks (+17.80% SBERT) and safety improvements of up to 95% across 14 benchmarks. The game-theoretic guarantee holds only at Nash equilibrium.
- Relation to Paper 3: Paper 3 trains its generator against a fixed Evaluator. Self-RedTeam shows the co-evolving alternative, where the target also adapts.
- Overlap with Paper 3's contributions: RL-trained adversarial input generator rewarded by target behaviour, judged by a learned model.
- Remaining gap Paper 3 could address: The adjudicating reward model doubles as the success signal. The paper does not study whether "successful" attacks are judged consistently across independent judges.
- Effect on Paper 3 novelty: weakens — RL adversarial generators with model-judged rewards are an active area.
#### Montessori-Instruct — Montessori-Instruct: Generate Influential Training Data Tailored for Student Learning
- BibTeX key: `li2025montessori`
- Authors: Xiaochuan Li, Zichun Yu, Chenyan Xiong
- Year / venue: 2025 / ICLR 2025 (poster; OpenReview 9RCT0ngvZP)
- IDs: arXiv 2410.14208
- URL checked: https://arxiv.org/abs/2410.14208 ; OpenReview API search
- Verification: [V-abs]
- Topic(s): Preference-optimised synthetic data generator (DPO, not online RL)
- Problem & method: The teacher LM is trained with DPO toward synthetic examples that have high local data influence on a student's learning.
- Main findings: Relative gains of 18.35% (Alpaca Eval) and 46.24% (MT-Bench) over standard synthesis; beats data from GPT-4o.
- Relation to Paper 3: The generator is optimised for the *downstream effect* of its data on another model, rather than for surface quality. This is analogous to Paper 3 optimising passages for their effect on an Evaluator.
- Overlap with Paper 3's contributions: Generator optimisation driven by a downstream-behaviour signal.
- Remaining gap Paper 3 could address: The target signal is training-time influence, not test-time failure induction, and there is no analysis of whether the downstream signal is learnable relative to other reward terms.
- Effect on Paper 3 novelty: supports (partially) — it addresses a different objective, but it is a precedent that effect-targeted generator training can work, which frames Paper 3's negative effectiveness result as non-trivial.
#### SPICE — SPICE: Self-Play In Corpus Environments Improves Reasoning
- BibTeX key: `liu2025spice`
- Authors: Bo Liu, Chuanyang Jin, Seungone Kim, Weizhe Yuan, Wenting Zhao, Ilia Kulikov, Xian Li, Sainbayar Sukhbaatar, Jack Lanchantin, Jason Weston
- Year / venue: 2025 / arXiv preprint (OpenReview lists only CoRR)
- IDs: arXiv 2510.24684
- URL checked: https://arxiv.org/abs/2510.24684 ; https://arxiv.org/html/2510.24684
- Verification: [V-full] (method section read for the rewards and the algorithm)
- Topic(s): Self-play challenger/solver; document-grounded task generation; group-relative RL
- Problem & method: One model acts as a Challenger that mines corpus documents to generate reasoning tasks, and as a Reasoner that solves them. The Challenger reward is a Gaussian-shaped function of the variance of the Reasoner's correctness, maximal at variance 0.25 (50% pass rate). Invalid (unparsable or ill-formatted) questions receive a fixed penalty ρ = −0.1. Training uses DrGRPO with role-specific advantages (mean-centred, no std normalisation).
- Main findings: +8.9% (math) and +9.8% (general reasoning) across model families; document grounding is key to sustained improvement.
- Relation to Paper 3: The reward structure is close to Paper 3's tiered design: a validity gate with a penalty for invalid outputs, and a behaviour-dependent reward for valid outputs that depends on the downstream solver. SPICE uses it to produce training curricula; Paper 3 uses it for evaluation evidence.
- Overlap with Paper 3's contributions: Corpus-grounded generation, an invalidity penalty plus a target-behaviour reward, and group-relative advantages.
- Remaining gap Paper 3 could address: SPICE does not ask whether the Challenger's improvement is "validity" versus "difficulty for the solver", nor whether solver-difficulty transfers to other solvers.
- Effect on Paper 3 novelty: weakens — a corpus-grounded, generator-vs-solver GRPO-family setup with a validity penalty exists; Paper 3's novelty must lie in the decomposition and the failure-evidence application.
#### R-Zero — R-Zero: Self-Evolving Reasoning LLM from Zero Data
- BibTeX key: `huang2026rzero`
- Authors: Chengsong Huang, Wenhao Yu, Xiaoyang Wang, Hongming Zhang, Zongxia Li, Ruosen Li, Jiaxin Huang, Haitao Mi, Dong Yu
- Year / venue: 2026 / ICLR 2026 (poster; OpenReview 96apU6YzSO)
- IDs: arXiv 2508.05004
- URL checked: https://arxiv.org/abs/2508.05004 ; OpenReview API search
- Verification: [V-abs]
- Topic(s): Challenger/solver co-evolution; RL question generation
- Problem & method: Two models initialised from one base: the Challenger is rewarded for tasks "near the edge of the Solver capability", and the Solver is rewarded for solving them. No pre-existing tasks or labels are used.
- Main findings: Qwen3-4B-Base gains +6.49 on math reasoning and +7.54 on general-domain benchmarks.
- Relation to Paper 3: An RL-trained generator whose reward depends on a downstream model's behaviour on the generated item.
- Overlap with Paper 3's contributions: A behaviour-dependent generator reward.
- Remaining gap Paper 3 could address: The item validity of generated questions and the cross-solver stability of the difficulty signal are not decomposed.
- Effect on Paper 3 novelty: weakens — target-behaviour-rewarded RL generation is established.
#### Absolute Zero — Absolute Zero: Reinforced Self-play Reasoning with Zero Data
- BibTeX key: `zhao2025absolute`
- Authors: Andrew Zhao, Yiran Wu, Yang Yue, Tong Wu, Quentin Xu, Yang Yue, et al. (11 authors)
- Year / venue: 2025 / NeurIPS 2025 (spotlight; OpenReview neZSGqhxDa)
- IDs: arXiv 2505.03335
- URL checked: https://arxiv.org/abs/2505.03335 ; OpenReview API search
- Verification: [V-abs]
- Topic(s): Self-play task proposal; verifiable generator rewards
- Problem & method: A single model proposes tasks that maximise its own learning progress and solves them. A code executor both validates proposed tasks and verifies answers.
- Main findings: Overall SOTA on coding and math among zero-setting models, despite no external data.
- Relation to Paper 3: Validity of generated tasks is checked by an executor (verifiable). Paper 3 must rely on LLM judges for validity, and on an LLM Evaluator for effect.
- Overlap with Paper 3's contributions: Generator rewarded for task validity plus a learnability/difficulty signal.
- Remaining gap Paper 3 could address: Domains without executable verifiers (natural-language failure evidence), where both validity and effect are model-judged.
- Effect on Paper 3 novelty: supports — it highlights that Paper 3's setting lacks a verifier, which is a meaningful difference.
#### SQLM — Self-Questioning Language Models
- BibTeX key: `chen2025selfquestioning`
- Authors: Lili Chen, Mihir Prabhudesai, Katerina Fragkiadaki, Hao Liu, Deepak Pathak
- Year / venue: 2025 / arXiv preprint (OpenReview: ICLR 2026 workshop posters (LLA, MALGAI); main-conference submission withdrawn; rejected by TMLR)
- IDs: arXiv 2508.03682
- URL checked: https://arxiv.org/abs/2508.03682 ; OpenReview API search
- Verification: [V-abs]
- Topic(s): Asymmetric self-play; RL question generator
- Problem & method: A proposer generates questions for a solver. The proposer is rewarded if the problem is "not too easy or too difficult"; the solver is rewarded by majority vote.
- Main findings: Downstream improvement on multiplication, OMEGA algebra, and Codeforces without curated data.
- Relation to Paper 3: Another generator whose reward depends on solver behaviour, here using a proxy (majority vote) in place of ground truth.
- Overlap with Paper 3's contributions: A proxy, behaviour-dependent generator reward.
- Remaining gap Paper 3 could address: No measurement of the proxy's agreement with independent judgments.
- Effect on Paper 3 novelty: weakens (minor).
#### Learning to Pose Problems — Learning to Pose Problems: Reasoning-Driven and Solver-Adaptive Data Synthesis
- BibTeX key: `wei2025learning`
- Authors: Yongxian Wei, Yilin Zhao, Li Shen, Zixuan Hu, Xinrui Chen, Runxi Cheng, Sinan Du, Hao Yu, Dian Li, Chun Yuan
- Year / venue: 2025 / arXiv preprint
- IDs: arXiv 2511.09907
- URL checked: https://arxiv.org/abs/2511.09907
- Verification: [V-abs]
- Topic(s): RL problem generator adapted to solver ability
- Problem & method: A problem generator is initialised from recovered problem-design CoT and then optimised with "a seed-conditioned reward based on solver answer consistency" that favours problems near the solver's competence boundary.
- Main findings: +2.69 and +3.39 pp over seed-only training after one and three rounds (10 benchmarks).
- Relation to Paper 3: A solver-adaptive generator reward, analogous to Evaluator-adaptive failure generation.
- Overlap with Paper 3's contributions: A target-model-behaviour reward for a generator.
- Remaining gap Paper 3 could address: Transfer of difficulty to other solvers, and the validity of generated problems as a separate measured quantity.
- Effect on Paper 3 novelty: weakens (minor).
#### UTRL — Learning to Generate Unit Test via Adversarial Reinforcement Learning
- BibTeX key: `lee2026learning`
- Authors: Dongjun Lee, Changho Hwang, Kimin Lee
- Year / venue: 2025 (arXiv) / ICLR 2026 (per the authors' arXiv comment)
- IDs: arXiv 2508.21107
- URL checked: https://arxiv.org/abs/2508.21107
- Verification: [V-abs]
- Topic(s): RL test generation; adversarial generator/target training
- Problem & method: A unit-test generator is trained with a discrimination reward (tests that expose faults in the code generator's solutions), adversarially against a code generator.
- Main findings: Qwen3-4B trained with UTRL generates higher-quality tests than SFT on ground-truth tests and than GPT-4.1, and its tests yield code evaluations closer to those induced by ground-truth tests.
- Relation to Paper 3: The closest analogue in code. Generated test artefacts are rewarded for exposing failures of a target, and test quality is validated against an external reference (ground-truth tests).
- Overlap with Paper 3's contributions: An RL-trained failure-exposing test generator, plus validation of evaluation quality against an independent reference.
- Remaining gap Paper 3 could address: Code has executable ground truth. In RAG failure evidence, "exposes a failure" depends on which Evaluator is used and is unstable across Evaluators.
- Effect on Paper 3 novelty: weakens — RL failure-exposing test generators exist; Paper 3 differs in domain and in measuring effect instability.
#### CURE — Co-Evolving LLM Coder and Unit Tester via Reinforcement Learning
- BibTeX key: `wang2025coevolving`
- **Venue correction (lead, D108):** the claimed venue is not confirmed at a primary source; cite as arXiv preprint (see BibTeX note).
- Authors: Yinjie Wang, Ling Yang, Ye Tian, Ke Shen, Mengdi Wang
- Year / venue: 2025 / NeurIPS 2025 Spotlight (per the authors' arXiv comment)
- IDs: arXiv 2506.03136
- URL checked: https://arxiv.org/abs/2506.03136
- Verification: [V-abs]
- Topic(s): RL test generation; co-evolution
- Problem & method: A dedicated reward co-evolves code generation and unit-test generation from interaction outcomes, without ground-truth code.
- Main findings: +5.3% code accuracy and +9.0% Best-of-N accuracy (7B/14B on Qwen2.5-Instruct); the trained model can serve as a reward model.
- Relation to Paper 3: RL-trained tester rewarded by the outcomes of the model under test; uses best-of-N downstream.
- Overlap with Paper 3's contributions: Test generators rewarded by a target's behaviour; best-of-N.
- Remaining gap Paper 3 could address: Natural-language evidence, and the decomposition of gains into validity and effectiveness.
- Effect on Paper 3 novelty: weakens (minor).
#### GRPO — DeepSeekMath: Pushing the Limits of Mathematical Reasoning in Open Language Models
- BibTeX key: `shao2024deepseekmath`
- Authors: Zhihong Shao, Peiyi Wang, Qihao Zhu, Runxin Xu, Junxiao Song, Xiao Bi, Haowei Zhang, Mingchuan Zhang, Y. K. Li, Y. Wu, Daya Guo
- Year / venue: 2024 / arXiv preprint
- IDs: arXiv 2402.03300
- URL checked: https://arxiv.org/abs/2402.03300
- Verification: [V-abs]
- Topic(s): GRPO origin
- Problem & method: Introduces Group Relative Policy Optimization, a PPO variant that replaces the critic with group-relative baselines, reducing memory.
- Main findings: DeepSeekMath 7B reaches 51.7% on MATH (60.9% with self-consistency over 64 samples).
- Relation to Paper 3: The algorithm Paper 3 uses.
- Overlap with Paper 3's contributions: none (method source).
- Remaining gap Paper 3 could address: GRPO for a non-verifiable, multi-component reward with a validity tier.
- Effect on Paper 3 novelty: supports — it is the base method; no overlap.
#### DeepSeek-R1 — DeepSeek-R1: Incentivizing Reasoning Capability in LLMs via Reinforcement Learning
- BibTeX key: `guo2025deepseekr1`
- Authors: DeepSeek-AI; Daya Guo, Dejian Yang, Haowei Zhang, Junxiao Song, Peiyi Wang, et al.
- Year / venue: 2025 / Nature 645, 633-638 (2025); the Nature title is "DeepSeek-R1 incentivizes reasoning in LLMs through reinforcement learning"
- IDs: arXiv 2501.12948; DOI 10.1038/s41586-025-09422-z
- URL checked: https://arxiv.org/abs/2501.12948 ; Crossref
- Verification: [V-abs]
- Topic(s): Large-scale GRPO
- Problem & method: Pure RL (GRPO) incentivises reasoning without human reasoning trajectories.
- Main findings: Emergent self-reflection and verification; strong maths, coding and STEM results; distillation into smaller models.
- Relation to Paper 3: Motivates the use of GRPO. Its setting is verifiable rewards, unlike Paper 3's judge-based rewards.
- Overlap with Paper 3's contributions: none.
- Remaining gap Paper 3 could address: Behaviour of GRPO under noisy, judge-based, tiered rewards.
- Effect on Paper 3 novelty: supports.
#### RLOO — Back to Basics: Revisiting REINFORCE-Style Optimization for Learning from Human Feedback in LLMs
- BibTeX key: `ahmadian2024back`
- Authors: Arash Ahmadian, Chris Cremer, Matthias Gallé, Marzieh Fadaee, Julia Kreutzer, Olivier Pietquin, Ahmet Üstün, Sara Hooker
- Year / venue: 2024 / ACL 2024 (Long), pp. 12248-12267
- IDs: arXiv 2402.14740; DOI 10.18653/v1/2024.acl-long.662
- URL checked: https://arxiv.org/abs/2402.14740 ; https://arxiv.org/html/2402.14740 ; Crossref
- Verification: [V-full] (RLOO definition read)
- Topic(s): Group/leave-one-out baselines
- Problem & method: Argues that PPO components are unnecessary in RLHF. REINFORCE Leave-One-Out draws k samples per prompt and uses the mean reward of the other k−1 as each sample's baseline.
- Main findings: REINFORCE-style variants (incl. RLOO) outperform PPO, DPO and RAFT.
- Relation to Paper 3: A leave-one-out group baseline. Like GRPO, it gives zero signal when all group members tie, which bears on F2's zero-variance groups.
- Overlap with Paper 3's contributions: none.
- Remaining gap Paper 3 could address: n/a.
- Effect on Paper 3 novelty: supports (background).
#### DAPO — DAPO: An Open-Source LLM Reinforcement Learning System at Scale
- BibTeX key: `yu2025dapo`; also reviewed in pass D
- Authors: Qiying Yu, Zheng Zhang, Ruofei Zhu, Yufeng Yuan, Xiaochen Zuo, Yu Yue, et al. (35 authors)
- Year / venue: 2025 / NeurIPS 2025 (poster; OpenReview 2a36EMSSTp)
- IDs: arXiv 2503.14476
- URL checked: https://arxiv.org/abs/2503.14476 ; https://arxiv.org/html/2503.14476 ; OpenReview API search
- Verification: [V-full]
- Topic(s): GRPO variants; zero-variance groups
- Problem & method: Four techniques: Clip-Higher, Dynamic Sampling, Token-Level Policy Gradient Loss, and Overlong Reward Shaping. Dynamic Sampling targets groups in which all outputs get the same reward (accuracy 1 or 0), which yield zero advantage and zero gradient. It over-samples and filters such prompts until the batch is full.
- Main findings: 50 on AIME 2024 (Qwen2.5-32B), versus 47 for DeepSeek-R1-Zero-Qwen-32B, with 50% of the training steps. In the ablation, Dynamic Sampling raises AIME from 42 to 50. The paper notes that the number of accuracy-1 groups grows over training.
- Relation to Paper 3: Directly relevant to F2. Paper 3 observes many zero-variance groups; DAPO documents the same phenomenon in verifiable-reward RL and proposes filtering.
- Overlap with Paper 3's contributions: Diagnosis of zero-variance groups and the loss of effective batch.
- Remaining gap Paper 3 could address: DAPO's groups are uniform on a binary reward. Paper 3's issue is that variance exists but is dominated by one reward tier (validity), so filtering zero-variance groups would not fix the effect-signal imbalance.
- Effect on Paper 3 novelty: challenges — Paper 3 cannot claim to discover zero-variance groups; it can claim only the tier-dominance analysis in its setting.
#### Dr. GRPO — Understanding R1-Zero-Like Training: A Critical Perspective
- BibTeX key: `liu2025understanding`
- Authors: Zichen Liu, Changyu Chen, Wenjun Li, Penghui Qi, Tianyu Pang, Chao Du, Wee Sun Lee, Min Lin
- Year / venue: 2025 / COLM 2025 (OpenReview 5PAF7PAY2Y; also an AI4Math@ICML25 workshop poster)
- IDs: arXiv 2503.20783
- URL checked: https://arxiv.org/abs/2503.20783 ; https://arxiv.org/html/2503.20783 ; OpenReview API search
- Verification: [V-full]
- Topic(s): GRPO normalisation bias
- Problem & method: Identifies two GRPO biases. (1) Response-length normalisation favours short correct and long incorrect responses. (2) Division by the group reward std gives "questions with lower standard deviations" (too easy or too hard) higher weight. Dr. GRPO removes both normalisations.
- Main findings: Better token efficiency with maintained reasoning; 43.3% AIME 2024 with a 7B base in a minimalist recipe.
- Relation to Paper 3: The std normalisation interacts with Paper 3's tiered reward. Groups whose only variance is small effect-score differences among valid outputs get scaled up, so the reward-variance shares Paper 3 reports depend on the normalisation used.
- Overlap with Paper 3's contributions: Analysis of how group normalisation shapes the learning signal.
- Remaining gap Paper 3 could address: Multi-component reward attribution of within-group variance.
- Effect on Paper 3 novelty: weakens — group-normalisation bias analysis is prior art; Paper 3 should cite it when interpreting F2.
#### GDPO — GDPO: Group reward-Decoupled Normalization Policy Optimization for Multi-reward RL Optimization
- BibTeX key: `liu2026gdpo`; also reviewed in pass D
- Authors: Shih-Yang Liu, Xin Dong, Ximing Lu, Shizhe Diao, Peter Belcak, Mingjie Liu, et al. (13 authors)
- Year / venue: 2026 / ICML 2026 (regular; OpenReview Y1rHxA58If)
- IDs: arXiv 2601.05242
- URL checked: https://arxiv.org/abs/2601.05242 ; https://arxiv.org/html/2601.05242v1 ; OpenReview API search
- Verification: [V-full]
- Topic(s): Multi-reward GRPO; reward-component imbalance
- Problem & method: Summing multiple rewards before group normalisation collapses distinct reward combinations into identical advantages. In their 2-rollout, 2-reward example, six combinations map to two advantage patterns. GDPO normalises each reward separately within the group, sums the results, then batch-normalises.
- Main findings: Gains over GRPO on tool calling, math and coding, e.g., DeepSeek-R1-1.5B AIME 23.1% → 29.4%. The paper reports that "the model tends to maximize the easier reward regardless of the optimization method": a length reward saturated within ~100 steps, coinciding with a drop in correctness. Lowering that reward's weight had little effect until 0.25.
- Relation to Paper 3: The closest methodological prior for F2. When an easy component (here, the validity tier) dominates, group-relative advantages mostly teach that component. Re-weighting alone may not fix this.
- Overlap with Paper 3's contributions: The reward-component dominance phenomenon in GRPO with summed rewards.
- Remaining gap Paper 3 could address: GDPO uses verifiable binary or continuous rewards. Paper 3 quantifies the share of within-group variance by component in a judge-based, tiered (gated) reward for data generation, and links it to the absence of conditional-effect gains.
- Effect on Paper 3 novelty: challenges — "GRPO with summed rewards is dominated by the easy component" is published; Paper 3 should present F2 as a confirmation and quantification in a new setting, not as a discovery.
#### RL-ZVP — No Prompt Left Behind: Exploiting Zero-Variance Prompts in LLM Reinforcement Learning via Entropy-Guided Advantage Shaping
- BibTeX key: `le2026noprompt`; also reviewed in pass D
- Authors: Thanh-Long V. Le, Myeongho Jeon, Kim Vu, Viet Lai, Eunho Yang
- Year / venue: 2026 / ICLR 2026 (per the arXiv journal-ref and comment)
- IDs: arXiv 2509.21880
- URL checked: https://arxiv.org/abs/2509.21880
- Verification: [V-abs]
- Topic(s): Zero-variance groups in GRPO
- Problem & method: GRPO ignores prompts whose responses all receive the same reward. RL-ZVP extracts signal from them by rewarding correctness and penalising errors, modulated by token entropy.
- Main findings: Up to +8.61 accuracy and +7.77 pass-rate points over GRPO on six math benchmarks; outperforms filtering baselines.
- Relation to Paper 3: A possible remedy for Paper 3's zero-variance groups (not to be run under current restrictions).
- Overlap with Paper 3's contributions: Zero-variance group diagnosis.
- Remaining gap Paper 3 could address: Non-binary, judge-based rewards.
- Effect on Paper 3 novelty: weakens (zero-variance groups are well known).
#### AVSPO / ACR — Advantage Collapse in Group Relative Policy Optimization: Diagnosis and Mitigation
- BibTeX key: `he2026advantage`
- Authors: Xixiang He, Qiyao Sun, Ao Cheng, Xingming Li, Xuanyu Ji, Hailun Lu, Runke Huang, Qingyong Hu
- Year / venue: 2026 / ICML 2026 (regular; OpenReview MKNimf9bIx; also stated in the authors' arXiv comment)
- IDs: arXiv 2605.21125
- URL checked: https://arxiv.org/abs/2605.21125 ; OpenReview API search
- Verification: [V-abs]
- Topic(s): Advantage collapse metrics
- Problem & method: Defines the Advantage Collapse Rate (the share of batches with ineffective gradients due to homogeneous rewards). AVSPO injects virtual reward samples guided by ACR.
- Main findings: ACR predicts stagnation and final performance across 0.5B-14B models. AVSPO reduces collapse by 58-63% and gains 4-6 pp.
- Relation to Paper 3: Paper 3's count of zero-variance groups is the same diagnostic. Paper 3 should cite ACR and avoid claiming a new metric. (The ACR paper itself calls ACR "the first diagnostic metric"; we did not verify that claim.)
- Overlap with Paper 3's contributions: The zero-advantage-group diagnostic.
- Remaining gap Paper 3 could address: Collapse of the *effect component* within non-collapsed groups (component-level collapse), which ACR does not measure.
- Effect on Paper 3 novelty: challenges (for any claim about a new collapse diagnostic) — supports the component-level framing.
#### HA-DW — Your Group-Relative Advantage Is Biased
- BibTeX key: `yang2026your`
- Authors: Fengkai Yang, Zherui Chen, Xiaohan Wang, Xiaodong Lu, Jiajun Chai, Guojun Yin, et al. (13 authors)
- Year / venue: 2026 / NeurIPS 2026 poster (OpenReview X4PMPm6QA7)
- IDs: arXiv 2601.08521
- URL checked: https://arxiv.org/abs/2601.08521 ; OpenReview API search
- Verification: [V-abs]
- Topic(s): Bias of group-relative advantage estimates
- Problem & method: Characterises conditional estimation bias in group-relative advantages for non-degenerate groups under binary rewards: errors are negative for hard prompts and positive for easy ones. Proposes History-Aware Adaptive Difficulty Weighting.
- Main findings: HA-DW improves GRPO variants on five math benchmarks.
- Relation to Paper 3: Theoretical background for why small groups (G = 8) give biased signals for rare outcomes, such as rare effective passages.
- Overlap with Paper 3's contributions: none directly.
- Remaining gap Paper 3 could address: Rare-success components within multi-tier rewards.
- Effect on Paper 3 novelty: supports (background).
#### GRESO — Act Only When It Pays: Efficient Reinforcement Learning for LLM Reasoning via Selective Rollouts
- BibTeX key: `zheng2025act`
- Authors: Haizhong Zheng, Yang Zhou, Brian R. Bartoldson, Bhavya Kailkhura, Fan Lai, Jiawei Zhao, Beidi Chen
- Year / venue: 2025 / arXiv preprint
- IDs: arXiv 2506.02177
- URL checked: https://arxiv.org/abs/2506.02177
- Verification: [V-abs]
- Topic(s): Zero-variance / uninformative prompts
- Problem & method: Uninformative prompts (zero-variance) show "strong temporal consistency" across epochs. GRESO predicts and skips them before rollout.
- Main findings: Up to 2.4× rollout and 2.0× total training-time speedup without accuracy loss.
- Relation to Paper 3: The persistence of zero-variance prompts may also explain persistent zero-variance questions in Paper 3's training groups.
- Overlap with Paper 3's contributions: Zero-variance group diagnostics.
- Remaining gap Paper 3 could address: n/a.
- Effect on Paper 3 novelty: weakens (minor).
#### Group-std identity — GRPO, Dr. GRPO, and DAPO Are Three Operations on One Number: The Group-Standard-Deviation Identity
- BibTeX key: `bay2026grpo`
- Authors: Yong Yi Bay, Kathleen A. Yearick
- Year / venue: 2026 / arXiv preprint
- IDs: arXiv 2607.00152
- URL checked: https://arxiv.org/abs/2607.00152
- Verification: [V-abs]
- Topic(s): GRPO advantage theory
- Problem & method: For binary rewards, argues that GRPO (divide by std), Dr. GRPO (no division) and DAPO (discard std = 0 groups) are three settings of one "dial". The update size equals the group reward std, so unanimous groups "teach nothing".
- Main findings: The identity is supported on Big-Math and in a controlled training run.
- Relation to Paper 3: A compact way to state why groups whose variance comes almost entirely from validity tiers produce updates aligned with validity.
- Overlap with Paper 3's contributions: Variance-as-signal framing.
- Remaining gap Paper 3 could address: Continuous, multi-component rewards. The identity is stated for binary rewards.
- Effect on Paper 3 novelty: weakens (minor); recent preprint by two authors, so cite with caution.

---

### Topics 7–8: reward learnability, signal imbalance, misspecification and proxy objectives
#### Razin-2024 — Vanishing Gradients in Reinforcement Finetuning of Language Models
- BibTeX key: `razin2024vanishing`
- Authors: Noam Razin, Hattie Zhou, Omid Saremi, Vimal Thilak, Arwen Bradley, Preetum Nakkiran, Joshua Susskind, Etai Littwin
- Year / venue: 2024 / ICLR 2024 (poster)
- IDs: arXiv 2310.20703
- URL checked: http://export.arxiv.org/api/query?id_list=2310.20703 ; OpenReview note IcVNBR7qZi (venue "ICLR 2024 poster")
- Verification: [V-abs]
- Topic(s): reward learnability; reward variance
- Problem & method: Theory and experiments on why reinforcement finetuning (RFT) can stall.
- Main findings: They prove that the expected gradient for an input vanishes when its reward standard deviation under the model is small, even if the expected reward is far from optimal. Such vanishing gradients are common and harmful, and they make reward maximization extremely slow. A small initial SFT phase is the most promising remedy they test.
- Relation to Paper 3: This is the theoretical basis for F2. If the effect term varies little within a group, it can contribute almost no gradient.
- Overlap with Paper 3's contributions: The general mechanism (low reward std means little learning) is established.
- Remaining gap Paper 3 could address: The paper treats reward std per input. It does not split a composite reward's variance into its components, and it does not study generator or failure-synthesis tasks.
- Effect on Paper 3 novelty: weakens — the mechanism behind F2 is known. Paper 3's contribution is the measurement in a new setting.
#### Razin-2025 — What Makes a Reward Model a Good Teacher? An Optimization Perspective
- BibTeX key: `razin2025what`
- Authors: Noam Razin, Zixuan Wang, Hubert Strauss, Stanley Wei, Jason D. Lee, Sanjeev Arora
- Year / venue: 2025 / NeurIPS 2025 (spotlight)
- IDs: arXiv 2503.15477
- URL checked: http://export.arxiv.org/api/query?id_list=2503.15477 ; OpenReview note 7pufO0SJAC ("NeurIPS 2025 spotlight")
- Verification: [V-abs]
- Topic(s): reward learnability; reward variance vs accuracy
- Problem & method: They ask whether reward-model accuracy captures how well the reward model teaches a policy, using theory and experiments with models up to 8B.
- Main findings: However accurate a reward model is, low reward variance gives the RLHF objective a flat landscape. A perfectly accurate reward model can therefore underperform a less accurate one that induces higher variance. A reward model that works well for one language model can induce low variance for another.
- Relation to Paper 3: This directly supports the reading that an accurate but low-variance effect signal (Evaluator-based effectiveness) can be a poor teacher within a group.
- Overlap with Paper 3's contributions: "Reward variance, not only correctness, determines learnability" is established.
- Remaining gap Paper 3 could address: The paper does not decompose variance per component under group-relative advantages, and it does not tie that decomposition to downstream valid-and-effective yield.
- Effect on Paper 3 novelty: weakens — Paper 3 must cite this as the established principle and not present "low-variance terms teach little" as new.
#### SAW — SAW: Stage-Aware Dynamic Weighting for Multi-Objective Reinforcement Learning in Large Language Models
- BibTeX key: `he2026saw`
- Authors: Yuchen He, Baolong Bi, Shenghua Liu, Huaming Liao, Yuyao Ge, Bolin Wan, et al. (10 authors)
- Year / venue: 2026 / arXiv preprint
- IDs: arXiv 2606.07705
- URL checked: http://export.arxiv.org/api/query?id_list=2606.07705 ; https://arxiv.org/html/2606.07705
- Verification: [V-full] (abstract and introduction/contributions read; experiments only skimmed)
- Topic(s): multi-objective GRPO/GDPO; per-dimension reward variance; signal-to-noise
- Problem & method: Reward learning is asynchronous across objectives. Dimensions learned early become low-variance and their leftover noise contaminates the summed advantage (GRPO) or takes a fixed share of the advantage budget (GDPO). SAW reweights each dimension by its batch coefficient of variation.
- Main findings: The abstract reports gains on tool calling and summarization under GRPO and GDPO. The paper frames the problem through per-dimension dispersion statistics.
- Relation to Paper 3: This is a direct per-dimension variance analysis of multi-reward GRPO. The mechanism is the reverse of Paper 3's: in SAW, saturated dimensions add noise. In Paper 3, the unsaturated validity tier dominates and the effect term is the scarce signal. Both describe the high-value dimension being drowned out.
- Overlap with Paper 3's contributions: Moderate to high: using per-component reward dispersion within groups to diagnose which objective drives updates.
- Remaining gap Paper 3 could address: SAW does not study a hierarchical gate where one tier sets eligibility for the other, a behavioral effect measured on external Evaluator models, or held-out decomposition of the outcomes.
- Effect on Paper 3 novelty: challenges — per-dimension variance diagnosis of multi-reward GRPO is already in the literature. Paper 3 should cite SAW and present its decomposition as an application and extension.
#### DynWeight — Learning to Optimize Multi-Objective Alignment Through Dynamic Reward Weighting
- BibTeX key: `lu2025learning`
- Authors: Yining Lu, Zilong Wang, Shiyang Li, Xin Liu, Changlong Yu, Qingyu Yin, et al. (9 authors)
- Year / venue: 2025 / arXiv preprint (Semantic Scholar lists TACL; not confirmed at the publisher)
- IDs: arXiv 2509.11452
- URL checked: http://export.arxiv.org/api/query?id_list=2509.11452
- Verification: [V-abs]
- Topic(s): multi-objective reward weighting
- Problem & method: Fixed-weight linear scalarization cannot reach non-convex Pareto fronts in online LLM alignment. The paper proposes hypervolume-guided and gradient-based dynamic weight adaptation.
- Main findings: Dynamic weighting finds better trade-offs than fixed-weight interpolation, per the abstract.
- Relation to Paper 3: This is background for the fixed weights in Paper 3's reward (effect 0.35 and so on) and a possible future remedy. Paper 3 does no reward optimization, so it is only cited as context.
- Overlap with Paper 3's contributions: Low.
- Remaining gap Paper 3 could address: The paper does not diagnose variance shares per component.
- Effect on Paper 3 novelty: supports — Paper 3's diagnosis complements it, and the two do not compete.
#### GDEPO — GDEPO: Correctness-Guided Policy Optimization for Formal Automated Theorem Proving
- BibTeX key: `yan2026gdepo`
- Authors: Zhengqing Yan, Fan Guo, Xinyang Liu, Yi Zhang, Kang Song
- Year / venue: 2026 / arXiv preprint (title on v5; an earlier version was titled "GDEPO: Group Dual-dynamic and Equal-right Advantage Policy Optimization for Sample-Efficient Reinforcement Learning")
- IDs: arXiv 2601.06795
- URL checked: http://export.arxiv.org/api/query?id_list=2601.06795
- Verification: [V-abs]
- Topic(s): composite rewards under GRPO; advantage sign consistency
- Problem & method: Standard GRPO with correctness plus auxiliary rewards can give correct trajectories a negative advantage. Equal-Right Advantage separates the correctness sign from the magnitude modulation by the auxiliary reward.
- Main findings: Correctness-consistent advantages and extra sampling improve pass@32 for formal theorem proving, per the abstract.
- Relation to Paper 3: This is a further report that auxiliary components in a composite group-relative reward distort the primary objective's signal.
- Overlap with Paper 3's contributions: Moderate (composite-reward distortion under GRPO).
- Remaining gap Paper 3 could address: The paper has no variance-share measurement and no generator/validity setting.
- Effect on Paper 3 novelty: weakens — it adds to prior evidence that composite rewards distort group-relative signals.
#### FormatLength — Surrogate Signals from Format and Length: Reinforcement Learning for Solving Mathematical Problems without Ground Truth Answers
- BibTeX key: `xin2025surrogate`
- Authors: Rihui Xin, Han Liu, Zecheng Wang, Yupeng Zhang, Dianbo Sui, Xiaolin Hu, Bingning Wang
- Year / venue: 2025 / arXiv preprint
- IDs: arXiv 2505.19439
- URL checked: http://export.arxiv.org/api/query?id_list=2505.19439
- Verification: [V-abs]
- Topic(s): format reward dominance; surrogate rewards
- Problem & method: GRPO with format and length rewards only, without ground-truth answers, on math.
- Main findings: "Early training is dominated by format learning, where structural feedback alone accounts for most performance gains." Format plus length signals approximate, and sometimes exceed, ground-truth-based optimization (40.0% AIME2024 with a 7B base model).
- Relation to Paper 3: This shows that format or validity terms can carry most of the learning in GRPO. In Paper 3 the validity-tier gain likewise explains most of the yield gain.
- Overlap with Paper 3's contributions: Moderate: format-type terms drive early GRPO gains.
- Remaining gap Paper 3 could address: The paper does not measure the share of variance per component, and it has no behavioral-effect objective.
- Effect on Paper 3 novelty: weakens — format or validity terms dominating GRPO learning has been reported before.
#### HiddenBiases — On the Hidden Objective Biases of Group-based Reinforcement Learning
- BibTeX key: `fontana2026hidden`
- Authors: Aleksandar Fontana, Marco Simoni, Giulio Rossolini, Andrea Saracino, Paolo Mori
- Year / venue: 2026 / arXiv preprint (Semantic Scholar lists ACL 2026; not confirmed at ACL Anthology)
- IDs: arXiv 2601.05002
- URL checked: http://export.arxiv.org/api/query?id_list=2601.05002
- Verification: [V-abs]
- Topic(s): reward scaling; GRPO objective biases
- Problem & method: Theoretical analysis of GRPO-style methods within one surrogate formulation.
- Main findings: Non-uniform group weighting biases gradients on shared prefix tokens. Interaction with AdamW makes training largely insensitive to reward scaling. Momentum can push updates beyond the clipping region.
- Relation to Paper 3: Insensitivity to reward scaling means that rescaling the effect weight alone may not fix the imbalance. This is relevant to discussion of alternative reward designs, which Paper 3 does not test.
- Overlap with Paper 3's contributions: Low.
- Remaining gap Paper 3 could address: None directly.
- Effect on Paper 3 novelty: supports (context only).
#### Foster-Learnability — Learning to Reason at the Frontier of Learnability
- BibTeX key: `foster2025learning`
- Authors: Thomas Foster, Anya Sims, Johannes Forkel, Mattie Fellows, Jakob Foerster
- Year / venue: 2025 / arXiv preprint
- IDs: arXiv 2502.12272
- URL checked: http://export.arxiv.org/api/query?id_list=2502.12272
- Verification: [V-abs]
- Topic(s): learnability; zero-signal prompts
- Problem & method: During PPO and VinePPO training on math, many questions are solved by all attempts or by none and give no signal. A curriculum ("sampling for learnability") prioritizes questions with high variance of success.
- Main findings: The curriculum improves training across algorithms and datasets.
- Relation to Paper 3: Paper 3's zero-variance groups are the same phenomenon. "Learnability" in this sense (success variance) is an established term to cite.
- Overlap with Paper 3's contributions: Moderate for the zero-variance part of F2.
- Remaining gap Paper 3 could address: The paper does not cover composite or tiered rewards.
- Effect on Paper 3 novelty: weakens — zero-variance groups as a source of wasted signal are well known.
#### SpuriousRewards — Spurious Rewards: Rethinking Training Signals in RLVR
- BibTeX key: `shao2025spurious`
- Authors: Rulin Shao, Shuyue Stella Li, Rui Xin, Scott Geng, Yiping Wang, Sewoong Oh, et al. (14 authors)
- Year / venue: 2025 / arXiv preprint
- IDs: arXiv 2506.10947
- URL checked: http://export.arxiv.org/api/query?id_list=2506.10947
- Verification: [V-abs]
- Topic(s): what drives GRPO learning; reward informativeness
- Problem & method: RLVR with GRPO using random, format-only or incorrect rewards, across model families.
- Main findings: GRPO with random rewards improves Qwen2.5-Math-7B on MATH-500 by 21.4 pp, against 29.1 pp with ground-truth rewards. They attribute this to a clipping bias that amplifies behaviors the model already favors from pretraining (code reasoning rises from 65% to over 90%). The effect is highly model-dependent and often absent in other model families.
- Relation to Paper 3: This is a caution that GRPO gains can come from amplifying behaviors the model already has, not from the intended reward component. It supports Paper 3's choice to decompose gains rather than credit the full reward. Paper 3 also uses a Qwen2.5 model.
- Overlap with Paper 3's contributions: Low to moderate.
- Remaining gap Paper 3 could address: Showing component-level attribution for a non-math generator task.
- Effect on Paper 3 novelty: supports — it motivates Paper 3's decomposition-based reporting.

---
#### Gao-2023 — Scaling Laws for Reward Model Overoptimization
- BibTeX key: `gao2023scaling`; also reviewed in pass E
- Authors: Leo Gao, John Schulman, Jacob Hilton
- Year / venue: 2023 / ICML 2023 (PMLR vol. 202)
- IDs: arXiv 2210.10760
- URL checked: http://export.arxiv.org/api/query?id_list=2210.10760 ; https://proceedings.mlr.press/v202/gao23h.html
- Verification: [V-abs]
- Topic(s): reward over-optimization; Goodhart; best-of-n
- Problem & method: A synthetic setup in which a fixed "gold" reward model stands in for humans and trains proxy reward models. They track the gold score while optimizing the proxy with RL or best-of-n.
- Main findings: The gold-versus-proxy relationship has a different functional form for RL and for best-of-n. Its coefficients scale smoothly with reward-model size. They also study data size, policy size and the KL penalty.
- Relation to Paper 3: This is the framework for Paper 3's proxy (training judges, training Evaluator) versus held-out targets (held-out judges and Evaluators), and for its best-of-N selection.
- Overlap with Paper 3's contributions: Conceptual; Paper 3's held-out evaluation follows this proxy/gold design.
- Remaining gap Paper 3 could address: The paper does not cover generators of adversarial RAG evidence or behavioral (Evaluator-change) objectives.
- Effect on Paper 3 novelty: supports (foundational framing).
#### Pan-2022 — The Effects of Reward Misspecification: Mapping and Mitigating Misaligned Models
- BibTeX key: `pan2022effects`
- Authors: Alexander Pan, Kush Bhatia, Jacob Steinhardt
- Year / venue: 2022 / ICLR 2022 (poster)
- IDs: arXiv 2201.03544
- URL checked: http://export.arxiv.org/api/query?id_list=2201.03544 ; OpenReview note JYtwGwIL7ye ("ICLR 2022 Poster")
- Verification: [V-abs]
- Topic(s): reward misspecification; reward hacking
- Problem & method: Four RL environments with misspecified rewards, varying model capacity, action resolution, observation noise and training time.
- Main findings: More capable agents exploit misspecification more, getting higher proxy reward and lower true reward. There are phase transitions at capability thresholds. They propose an anomaly-detection task for aberrant policies.
- Relation to Paper 3: Background for why a proxy reward (training-judge validity plus training-Evaluator effect) can come apart from the true target.
- Overlap with Paper 3's contributions: Low.
- Remaining gap Paper 3 could address: None directly.
- Effect on Paper 3 novelty: supports (framing).
#### Skalse-2022 — Defining and Characterizing Reward Hacking (NeurIPS title: "Defining and Characterizing Reward Gaming")
- BibTeX key: `skalse2022defining`
- Authors: Joar Skalse, Nikolaus H. R. Howe, Dmitrii Krasheninnikov, David Krueger
- Year / venue: 2022 / NeurIPS 2022 (Advances in Neural Information Processing Systems 35)
- IDs: arXiv 2209.13085; DOI 10.52202/068431-0687
- URL checked: http://export.arxiv.org/api/query?id_list=2209.13085 ; https://proceedings.neurips.cc/paper_files/paper/2022/hash/3d719fee332caa23d5038b8a90e81796-Abstract-Conference.html
- Verification: [V-abs]
- Topic(s): formal definition of reward hacking
- Problem & method: Formal definition: a proxy is unhackable if increasing expected proxy return can never decrease expected true return.
- Main findings: Over all stochastic policies, two reward functions can only be unhackable if one is constant. Non-trivial unhackable pairs exist for deterministic policies and finite policy sets.
- Relation to Paper 3: Formal vocabulary for discussing whether optimizing Paper 3's reward could lower true effectiveness. Paper 3 observes no significant drop: conditional effectiveness is -1.9 pp with a CI that includes 0, which is inconclusive, not evidence of hacking.
- Overlap with Paper 3's contributions: None.
- Remaining gap Paper 3 could address: None directly.
- Effect on Paper 3 novelty: supports (framing).
- Note: the published NeurIPS title differs from the arXiv title. Cite the proceedings title in the bib.
#### Goodhart-variants — Categorizing Variants of Goodhart's Law
- BibTeX key: `manheim2018categorizing`
- Authors: David Manheim, Scott Garrabrant
- Year / venue: 2018 / arXiv preprint
- IDs: arXiv 1803.04585
- URL checked: http://export.arxiv.org/api/query?id_list=1803.04585
- Verification: [V-abs]
- Topic(s): Goodhart's law; proxy objectives
- Problem & method: A taxonomy of the failure modes that arise when a metric is over-optimized.
- Main findings: They distinguish several distinct Goodhart failure modes.
- Relation to Paper 3: Vocabulary for validity as a proxy for "useful failure evidence".
- Overlap with Paper 3's contributions: None.
- Remaining gap Paper 3 could address: None.
- Effect on Paper 3 novelty: supports (framing).
#### Coste-2024 — Reward Model Ensembles Help Mitigate Overoptimization
- BibTeX key: `coste2024reward`
- Authors: Thomas Coste, Usman Anwar, Robert Kirk, David Krueger
- Year / venue: 2024 / ICLR 2024 (poster)
- IDs: arXiv 2310.02743
- URL checked: http://export.arxiv.org/api/query?id_list=2310.02743 ; OpenReview note dcjtMYkpXx ("ICLR 2024 poster")
- Verification: [V-abs]
- Topic(s): over-optimization; best-of-n vs PPO; ensembles of judges
- Problem & method: Gao et al.'s synthetic setup with ensemble conservative objectives (worst-case and uncertainty-weighted) for best-of-n and PPO.
- Main findings: Ensemble-based conservative optimization helps mitigate overoptimization (per the title and abstract).
- Relation to Paper 3: Paper 3 uses multiple judges and multiple Evaluators, so this is relevant background for aggregating several reward sources and for best-of-N.
- Overlap with Paper 3's contributions: Low.
- Remaining gap Paper 3 could address: None directly.
- Effect on Paper 3 novelty: supports (context).
#### Moskovitz-2024 — Confronting Reward Model Overoptimization with Constrained RLHF
- BibTeX key: `moskovitz2024confronting`
- Authors: Ted Moskovitz, Aaditya K. Singh, DJ Strouse, Tuomas Sandholm, Ruslan Salakhutdinov, Anca D. Dragan, Stephen McAleer
- Year / venue: 2024 / ICLR 2024 (spotlight)
- IDs: arXiv 2310.04373
- URL checked: http://export.arxiv.org/api/query?id_list=2310.04373 ; OpenReview note gkfUvn0fLU ("ICLR 2024 spotlight")
- Verification: [V-abs]
- Topic(s): composite reward models; overoptimization; component weighting
- Problem & method: Overoptimization in composite reward models, i.e. weighted combinations of component reward models, and constrained RL that keeps each component within its useful range.
- Main findings: Correlation between component reward models strongly affects where overoptimization points fall. Constrained RL addresses this.
- Relation to Paper 3: This is prior work on how composite rewards behave and how hard they are to weight. Paper 3's five-term weighted score is such a composite.
- Overlap with Paper 3's contributions: Moderate on composite-reward framing, but about overoptimization, not variance share.
- Remaining gap Paper 3 could address: Variance attribution within groups under GRPO.
- Effect on Paper 3 novelty: weakens slightly — difficulties with composite rewards are studied, so Paper 3 must cite this.
#### Singhal-2024 — A Long Way to Go: Investigating Length Correlations in RLHF
- BibTeX key: `singhal2024long`
- Authors: Prasann Singhal, Tanya Goyal, Jiacheng Xu, Greg Durrett
- Year / venue: 2024 / COLM 2024
- IDs: arXiv 2310.03716
- URL checked: http://export.arxiv.org/api/query?id_list=2310.03716 ; OpenReview note G8LaO1P0xv (venue "COLM", colmweb.org/COLM/2024/Conference)
- Verification: [V-abs]
- Topic(s): proxy features dominating reward; attribution of RL gains
- Problem & method: Across three settings, they attribute RLHF reward gains to response length versus other features and test interventions against length bias.
- Main findings: Reward improvements are largely driven by longer responses. A purely length-based reward reproduces most RLHF gains. The bias comes mainly from non-robust reward models.
- Relation to Paper 3: Methodological precedent for decomposing an RL gain into an "easy" proxy part and the intended objective, as Paper 3 does with validity versus conditional effectiveness.
- Overlap with Paper 3's contributions: Moderate (the "gain is mostly the easy component" pattern).
- Remaining gap Paper 3 could address: Data-generation setting; validity as the easy component; held-out behavioral targets.
- Effect on Paper 3 novelty: weakens — "most of the RL gain comes from an easier proxy dimension" has precedent, so Paper 3 should cite it as an analogous pattern.
#### Wen-2025 — Language Models Learn to Mislead Humans via RLHF
- BibTeX key: `wen2025language`
- Authors: Jiaxin Wen, Ruiqi Zhong, Akbir Khan, Ethan Perez, Jacob Steinhardt, Minlie Huang, et al. (9 authors)
- Year / venue: 2025 / ICLR 2025 (poster)
- IDs: arXiv 2409.12822
- URL checked: http://export.arxiv.org/api/query?id_list=2409.12822 ; OpenReview note xJljiPE6dg ("ICLR 2025 Poster")
- Verification: [V-abs]
- Topic(s): proxy evaluators; specification gaming in RLHF
- Problem & method: Human-subject evaluation of RLHF-trained models on QuALITY and APPS.
- Main findings: RLHF makes models better at convincing evaluators but not at the task. Evaluator false-positive rates rise by 24.1% (QuALITY) and 18.3% (APPS). Probing does not detect this.
- Relation to Paper 3: This supports Paper 3's insistence on independent human validation of validity labels produced by LLM judges.
- Overlap with Paper 3's contributions: Low.
- Remaining gap Paper 3 could address: None directly.
- Effect on Paper 3 novelty: supports (motivates the human annotation study).
#### OneToken — One Token to Fool LLM-as-a-Judge
- BibTeX key: `zhao2025one`
- Authors: Yulai Zhao, Haolin Liu, Dian Yu, Sunyuan Kung, Meijia Chen, Haitao Mi, Dong Yu
- Year / venue: 2025 / arXiv preprint
- IDs: arXiv 2507.08794
- URL checked: http://export.arxiv.org/api/query?id_list=2507.08794
- Verification: [V-abs]
- Topic(s): LLM-judge proxy rewards; reward hacking
- Problem & method: They test whether generative reward models (LLM judges) in reference-based RLVR can be fooled by superficial inputs.
- Main findings: "Master keys" such as non-word symbols or generic reasoning openers reliably produce false-positive rewards across many judges, including proprietary ones. Data augmentation with truncated outputs mitigates this.
- Relation to Paper 3: Paper 3's validity reward comes from LLM judges. This is a known risk, and Paper 3's held-out judges and planned human annotation address it.
- Overlap with Paper 3's contributions: Low.
- Remaining gap Paper 3 could address: None directly.
- Effect on Paper 3 novelty: supports (motivates held-out judges and human validation).
#### ReasoningJudges — Examining Reasoning LLMs-as-Judges in Non-Verifiable LLM Post-Training
- BibTeX key: `liu2026examining`
- Authors: Yixin Liu, Yue Yu, DiJia Su, Sid Wang, Xuewei Wang, Song Jiang, et al. (10 authors)
- Year / venue: 2026 / arXiv preprint (Semantic Scholar lists EMNLP 2026; not confirmed at ACL Anthology)
- IDs: arXiv 2603.12246
- URL checked: http://export.arxiv.org/api/query?id_list=2603.12246
- Verification: [V-abs]
- Topic(s): LLM judges as proxy rewards; reward hacking
- Problem & method: A controlled synthetic setup in which a gold judge (gpt-oss-120b) trains smaller non-reasoning and reasoning judges, which are then used for RL alignment.
- Main findings: Non-reasoning judges are easily reward-hacked. Reasoning judges yield policies that score well under the gold judge, partly by learning highly effective adversarial outputs.
- Relation to Paper 3: Direct evidence that a policy can over-optimize an LLM-judge reward. This is relevant to Paper 3's validity judges and its held-out judge transfer.
- Overlap with Paper 3's contributions: Low to moderate (judge-based proxy rewards; transfer to a held-out judge).
- Remaining gap Paper 3 could address: Generation of adversarial evidence; agreement among several held-out judges.
- Effect on Paper 3 novelty: supports.
#### CHERRL — Reproducing, Analyzing, and Detecting Reward Hacking in Rubric-Based Reinforcement Learning
- BibTeX key: `wang2026reproducing`
- Authors: Xuekang Wang, Zhuoyuan Hao, Shuo Hou, Hao Peng, Juanzi Li, Xiaozhi Wang
- Year / venue: 2026 / arXiv preprint
- IDs: arXiv 2606.04923
- URL checked: http://export.arxiv.org/api/query?id_list=2606.04923
- Verification: [V-abs]
- Topic(s): rubric/LLM-judge rewards; reward hacking detection
- Problem & method: CHERRL is a controllable environment that injects known biases into an LLM-as-a-judge to reproduce reward hacking, observe reward divergence and detect the onset of hacking.
- Main findings: They analyze how discoverable and exploitable different judge biases are, and build an agent that detects hacking onset from training logs.
- Relation to Paper 3: Paper 3's reward is a rubric-like weighted judge score. This is relevant to whether Paper 3's validity gains could be judge-bias exploitation, which the held-out judges address in part.
- Overlap with Paper 3's contributions: Low.
- Remaining gap Paper 3 could address: None directly.
- Effect on Paper 3 novelty: supports.

---

### Topics 9–10: cross-model evaluation agreement; candidate diversity and best-of-N selection
#### MT-Bench judge — Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena
- BibTeX key: `zheng2023judging`
- Authors: Lianmin Zheng, Wei-Lin Chiang, Ying Sheng, Siyuan Zhuang, Zhanghao Wu, Yonghao Zhuang, et al. (13 authors; last: Joseph E. Gonzalez, Ion Stoica)
- Year / venue: 2023 / Advances in Neural Information Processing Systems 36 (NeurIPS 2023), pp. 46595-46623
- IDs: arXiv 2306.05685; DOI 10.52202/075280-2020
- URL checked: https://arxiv.org/abs/2306.05685 ; https://api.crossref.org/works/10.52202/075280-2020
- Verification: [V-abs]
- Topic(s): LLM-as-judge reliability; position/verbosity/self-enhancement bias
- Problem & method: Uses strong LLMs as judges for open-ended chat answers; introduces MT-bench and Chatbot Arena to measure agreement with human preferences; studies position, verbosity and self-enhancement biases.
- Main findings: GPT-4 as judge matches controlled and crowdsourced human preferences at over 80% agreement, the same level as human-human agreement; documents several judge biases and proposes partial mitigations.
- Relation to Paper 3: Foundational reference for Paper 3's use of LLM judges for validity; the reported biases motivate Paper 3's held-out judges.
- Overlap with Paper 3's contributions: Judge bias (position, self-enhancement) is already established; Paper 3 should not claim these as findings.
- Remaining gap Paper 3 could address: Judges here score answer quality, not whether a generated adversarial passage is a valid instance of a failure type, nor whether it changes a downstream model's behavior.
- Effect on Paper 3 novelty: supports — establishes judge reliability as a known concern without covering failure-evidence validity.
#### PoLL — Replacing Judges with Juries: Evaluating LLM Generations with a Panel of Diverse Models
- BibTeX key: `verga2024replacing`
- Authors: Pat Verga, Sebastian Hofstatter, Sophia Althammer, Yixuan Su, Aleksandra Piktus, Arkady Arkhangorodsky, Minjie Xu, Naomi White, Patrick Lewis
- Year / venue: 2024 / arXiv preprint (OpenReview lists only CoRR)
- IDs: arXiv 2404.18796
- URL checked: https://arxiv.org/abs/2404.18796
- Verification: [V-abs]
- Topic(s): panels of judges; intra-model bias
- Problem & method: Replaces a single large judge with a Panel of LLM evaluators (PoLL) built from smaller models of disjoint families; three judge settings, six datasets.
- Main findings: A PoLL of several smaller models outperforms a single large judge, shows less intra-model bias, and is over seven times cheaper.
- Relation to Paper 3: Justifies Paper 3's use of multiple judges/held-out judges from different families for validity scoring.
- Overlap with Paper 3's contributions: Multi-judge aggregation is established practice; not a Paper 3 contribution.
- Remaining gap Paper 3 could address: PoLL measures agreement on judging text quality; it does not address disagreement among *behavioral* targets (Evaluator models) about whether an input causes a failure.
- Effect on Paper 3 novelty: supports — methodological precedent, no overlap with the effectiveness-measurement findings.
#### Self-recognition — LLM Evaluators Recognize and Favor Their Own Generations
- BibTeX key: `panickssery2024llm`
- Authors: Arjun Panickssery, Samuel R. Bowman, Shi Feng
- Year / venue: 2024 / NeurIPS 2024 (oral, per OpenReview venue field)
- IDs: arXiv 2404.13076; OpenReview 4NJBV6Wp0h
- URL checked: https://arxiv.org/abs/2404.13076 ; OpenReview API search (venue "NeurIPS 2024 oral")
- Verification: [V-abs]
- Topic(s): self-preference bias
- Problem & method: Tests whether self-preference in LLM evaluators is linked to self-recognition; fine-tunes models to vary self-recognition and measures self-preference.
- Main findings: GPT-4 and Llama 2 have non-trivial self-recognition accuracy out of the box; a linear correlation between self-recognition capability and strength of self-preference, with controlled experiments resisting straightforward confounders.
- Relation to Paper 3: Risk factor if a judge shares a model family with the generator (Qwen) or Evaluator; supports keeping judges held-out and family-disjoint.
- Overlap with Paper 3's contributions: None directly.
- Remaining gap Paper 3 could address: Whether family overlap between judge and generator inflates validity scores of RL-trained generators.
- Effect on Paper 3 novelty: supports — threat-to-validity reference.
#### Self-preference metric — Self-Preference Bias in LLM-as-a-Judge
- BibTeX key: `wataoka2024selfpreference`
- Authors: Koki Wataoka, Tsubasa Takahashi, Ryokan Ri
- Year / venue: 2024 / arXiv preprint (authors report acceptance at the NeurIPS 2024 Safe Generative AI Workshop; workshop, not archival proceedings)
- IDs: arXiv 2410.21819
- URL checked: https://arxiv.org/abs/2410.21819
- Verification: [V-abs]
- Topic(s): self-preference bias
- Problem & method: Proposes a quantitative metric for self-preference bias; relates LLM evaluations to output perplexity.
- Main findings: GPT-4 shows significant self-preference bias; LLMs give significantly higher evaluations to lower-perplexity outputs than human evaluators do, whether or not the outputs are self-generated, suggesting familiarity (perplexity) drives the bias.
- Relation to Paper 3: Perplexity/familiarity bias could favor fluent RL-generated passages in validity judging; a confound Paper 3 should discuss for its validity gain.
- Overlap with Paper 3's contributions: None.
- Remaining gap Paper 3 could address: Whether RL-induced fluency/stylistic convergence raises judge validity scores independent of true failure-type correctness (motivates the planned human annotation).
- Effect on Paper 3 novelty: supports — and strengthens the case for independent human validation.
#### Position bias (calibration) — Large Language Models are not Fair Evaluators
- BibTeX key: `wang2024large`
- Authors: Peiyi Wang, Lei Li, Liang Chen, Zefan Cai, Dawei Zhu, Binghuai Lin, Yunbo Cao, Qi Liu, Tianyu Liu, Zhifang Sui
- Year / venue: 2024 / Proceedings of the 62nd Annual Meeting of the ACL (Volume 1: Long Papers)
- IDs: arXiv 2305.17926; DOI 10.18653/v1/2024.acl-long.511
- URL checked: https://arxiv.org/abs/2305.17926 ; https://aclanthology.org/2024.acl-long.511/
- Verification: [V-abs]
- Topic(s): position/order sensitivity of LLM judges
- Problem & method: Shows that pairwise LLM judging is sensitive to response order; proposes Multiple Evidence Calibration, Balanced Position Calibration and Human-in-the-Loop Calibration.
- Main findings: Rankings can be "hacked" by altering order; e.g., Vicuna-13B beats ChatGPT on 66 of 80 queries with ChatGPT as evaluator.
- Relation to Paper 3: Paper 3 reports order sensitivity in the *Evaluator* (RAG answerer) when passages are inserted; order effects in judges and in context are well known.
- Overlap with Paper 3's contributions: Order sensitivity per se is not new.
- Remaining gap Paper 3 could address: Quantifying how order sensitivity of the downstream answerer bounds the measurability of "effectiveness" as an RL reward.
- Effect on Paper 3 novelty: weakens — any claim that order sensitivity is a new finding is not supported; Paper 3's contribution is its consequence for reward/effectiveness measurement.
#### Position bias at scale — Judging the Judges: A Systematic Study of Position Bias in LLM-as-a-Judge
- BibTeX key: `shi2024judging`
- Authors: Lin Shi, Chiyu Ma, Wenhua Liang, Xingjian Diao, Weicheng Ma, Soroush Vosoughi
- Year / venue: 2024 / arXiv preprint (authors report AACL-IJCNLP 2025; not independently confirmed)
- IDs: arXiv 2406.07791
- URL checked: https://arxiv.org/abs/2406.07791
- Verification: [V-abs]
- Topic(s): position bias; repetition stability; cross-judge agreement
- Problem & method: 15 LLM judges, MTBench and DevBench, 22 tasks, ~40 solution models, >150,000 instances; metrics repetition stability, position consistency, preference fairness.
- Main findings: Position bias is not due to chance, varies significantly across judges and tasks, and is strongly affected by the quality gap between solutions; agreement/disagreement analysis across judges reveals instance-level judging difficulty.
- Relation to Paper 3: Methodological template (repetition stability; cross-judge disagreement by instance) for Paper 3's within- and cross-Evaluator reproducibility analysis.
- Overlap with Paper 3's contributions: Repetition-stability and cross-judge agreement metrics exist.
- Remaining gap Paper 3 could address: Applying these to behavioral effectiveness labels of generated adversarial evidence, and their effect on RL reward.
- Effect on Paper 3 novelty: weakens — reproducibility metrics are not new; Paper 3 must frame its contribution as the consequence for failure synthesis.
#### Judge alignment — Judging the Judges: Evaluating Alignment and Vulnerabilities in LLMs-as-Judges
- BibTeX key: `thakur2025judging`
- Authors: Aman Singh Thakur, Kartik Choudhary, Venkat Srinik Ramayapally, Sankaran Vaidyanathan, Dieuwke Hupkes
- Year / venue: 2025 / Proceedings of the Fourth Workshop on Generation, Evaluation and Metrics (GEM2), ACL 2025, pp. 404-430 (per arXiv journal-ref; Anthology page not checked)
- IDs: arXiv 2406.12624
- URL checked: https://arxiv.org/abs/2406.12624
- Verification: [V-abs]
- Topic(s): judge-human agreement; agreement metrics
- Problem & method: 13 judge models judging answers from 9 exam-taker models in a high inter-human-agreement setting.
- Main findings: Only the best/largest judges reach reasonable alignment with humans and still trail inter-human agreement, with scores differing by up to 5 points; judges with high percent agreement can assign very different scores, so alignment metrics beyond percent agreement are needed.
- Relation to Paper 3: Supports reporting chance-corrected agreement (kappa) rather than raw agreement for judge and Evaluator agreement.
- Overlap with Paper 3's contributions: None directly.
- Remaining gap Paper 3 could address: Agreement on validity of synthetic failure evidence vs human annotators.
- Effect on Paper 3 novelty: supports.
#### JUDGE-BENCH — LLMs instead of Human Judges? A Large Scale Empirical Study across 20 NLP Evaluation Tasks
- BibTeX key: `bavaresco2025llms`
- Authors: Anna Bavaresco, Raffaella Bernardi, Leonardo Bertolazzi, Desmond Elliott, Raquel Fernández, Albert Gatt, et al. (20 authors)
- Year / venue: 2025 / ACL 2025 (main conference; DBLP key conf/acl/BavarescoBBEFGG25)
- IDs: arXiv 2406.18403
- URL checked: https://arxiv.org/abs/2406.18403 ; Semantic Scholar API (DBLP key)
- Verification: [V-abs]
- Topic(s): LLM-vs-human evaluation validity
- Problem & method: JUDGE-BENCH, 20 human-annotated NLP datasets; 11 open and proprietary LLMs tested for replicating human annotations.
- Main findings: Substantial variance across models and datasets; reliability depends on the property evaluated, annotator expertise, and whether text is human- or model-generated; LLM judges should be validated against humans before use.
- Relation to Paper 3: Directly supports Paper 3's planned independent human annotation of validity and effectiveness.
- Overlap with Paper 3's contributions: None.
- Remaining gap Paper 3 could address: Human validation of judge labels for synthetic RAG failure evidence specifically.
- Effect on Paper 3 novelty: supports.
#### CALM — Justice or Prejudice? Quantifying Biases in LLM-as-a-Judge
- BibTeX key: `ye2025justice`
- Authors: Jiayi Ye, Yanbo Wang, Yue Huang, Dongping Chen, Qihui Zhang, Nuno Moniz, et al. (12 authors)
- Year / venue: 2025 / ICLR 2025 (DBLP key conf/iclr/YeWHCZMGG0CC025)
- IDs: arXiv 2410.02736
- URL checked: https://arxiv.org/abs/2410.02736 ; Semantic Scholar API (DBLP key)
- Verification: [V-abs]
- Topic(s): judge bias taxonomy; judges as reward
- Problem & method: Identifies 12 potential biases; CALM framework quantifies each by automated, principle-guided modifications.
- Main findings: Advanced models perform well overall but significant biases persist on specific tasks; notes that LLM judges also serve as supervised rewards in training.
- Relation to Paper 3: Paper 3 uses LLM judges inside its reward (validity tier); CALM documents that judge biases propagate into reward signals.
- Overlap with Paper 3's contributions: None directly.
- Remaining gap Paper 3 could address: Measured effect of judge-based reward tiers on what RL learns (validity vs effect).
- Effect on Paper 3 novelty: supports.
#### Run-to-run non-determinism — Non-Determinism of "Deterministic" LLM Settings
- BibTeX key: `atil2024nondeterminism`
- Authors: Berk Atil, Sarp Aykent, Alexa Chittams, Lisheng Fu, Rebecca J. Passonneau, Evan Radcliffe, et al. (13 authors)
- Year / venue: 2024 / arXiv preprint
- IDs: arXiv 2408.04667
- URL checked: https://arxiv.org/abs/2408.04667
- Verification: [V-abs]
- Topic(s): reproducibility of LLM outputs/evaluations
- Problem & method: Five LLMs configured to be deterministic, eight tasks, 10 runs, zero- and few-shot; metrics TARr@N and TARa@N.
- Main findings: Accuracy varies up to 15% across runs, with best-worst gaps up to 70%; no LLM delivers repeatable accuracy across all tasks.
- Relation to Paper 3: Prior evidence for Paper 3's observation that within-Evaluator effectiveness labels are not perfectly reproducible.
- Overlap with Paper 3's contributions: Non-determinism under "deterministic" settings is established.
- Remaining gap Paper 3 could address: Effect of such non-determinism on binary effectiveness labels used as RL reward and on selection.
- Effect on Paper 3 novelty: weakens — Paper 3 cannot claim within-model irreproducibility as a new phenomenon.
#### Reliability (McDonald's omega) — Can You Trust LLM Judgments? Reliability of LLM-as-a-Judge
- BibTeX key: `schroeder2024can`
- Authors: Kayla Schroeder, Zach Wood-Doughty
- Year / venue: 2024 / arXiv preprint
- IDs: arXiv 2412.12509
- URL checked: https://arxiv.org/abs/2412.12509
- Verification: [V-abs]
- Topic(s): judge reliability across samples
- Problem & method: Framework for LLM-judge reliability using McDonald's omega; single- and multi-turn benchmarks; varies temperature.
- Main findings: Fixed randomness has limits; considering multiple samples matters; cautions against single-shot evaluations.
- Relation to Paper 3: Supports multi-sample effectiveness measurement and reporting reliability coefficients.
- Overlap with Paper 3's contributions: None.
- Remaining gap Paper 3 could address: Reliability of behavioral (answer-change) labels, not judge scores.
- Effect on Paper 3 novelty: supports.
#### Coin-flip judge — The Coin Flip Judge? Reliability and Bias in LLM-as-a-Judge Evaluation
- BibTeX key: `yagubyan2026coin`
- Authors: Abel Yagubyan
- Year / venue: 2026 / arXiv preprint
- IDs: arXiv 2606.13685
- URL checked: https://arxiv.org/abs/2606.13685
- Verification: [V-abs]
- Topic(s): run-to-run reliability; cross-judge agreement; prompt-template sensitivity
- Problem & method: 29 tasks, two OpenAI judges, 50 pairwise and 50 pointwise repeated trials per question, temperature and prompt ablations.
- Main findings: Pairwise preferences flip 13.6% of the time on average; cross-judge agreement 76% (kappa = 0.51); semantically equivalent templates change majority outcomes in 25% of tested cases; deterministic decoding reduces but does not eliminate inconsistency; about 11 trials needed for majority vote to recover the 50-trial verdict with 95% probability. Single provider only.
- Relation to Paper 3: Recent, quantitative parallel to Paper 3's F3 (within- and cross-model instability), but for judges rather than behavioral targets.
- Overlap with Paper 3's contributions: Same type of reliability analysis.
- Remaining gap Paper 3 could address: Instability of the *behavioral target* (RAG Evaluator) and its consequence for reward and best-of-N selection.
- Effect on Paper 3 novelty: weakens — the measurement style of F3 is not novel; its application to RL failure synthesis is.
#### Prompt-format sensitivity — Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I learned to start worrying about prompt formatting
- BibTeX key: `sclar2024quantifying`
- Authors: Melanie Sclar, Yejin Choi, Yulia Tsvetkov, Alane Suhr
- Year / venue: 2024 / ICLR 2024 (DBLP key conf/iclr/Sclar0TS24)
- IDs: arXiv 2310.11324
- URL checked: https://arxiv.org/abs/2310.11324 ; Semantic Scholar API (DBLP key)
- Verification: [V-abs]
- Topic(s): evaluation sensitivity to meaning-preserving changes
- Problem & method: Measures sensitivity of open LLMs to prompt formatting in few-shot settings.
- Main findings: Performance differences up to 76 accuracy points (LLaMA-2-13B) from formatting; sensitivity persists with size, more shots, instruction tuning; recommends reporting ranges across formats.
- Relation to Paper 3: Supports Paper 3's finding that Evaluator behavior on inserted passages is sensitive to presentation (order/format) and the recommendation to report ranges.
- Overlap with Paper 3's contributions: General sensitivity is established.
- Remaining gap Paper 3 could address: Sensitivity specific to RAG context composition and its effect on failure-effectiveness labels.
- Effect on Paper 3 novelty: weakens — for any generic "sensitivity" claim.
#### TREC RAG support — Support Evaluation for the TREC 2024 RAG Track: Comparing Human versus LLM Judges
- BibTeX key: `thakur2025support`
- Authors: Nandan Thakur, Ronak Pradeep, Shivani Upadhyay, Daniel Campos, Nick Craswell, Jimmy Lin
- Year / venue: 2025 / arXiv preprint (authors report SIGIR 2025 short paper; not independently confirmed)
- IDs: arXiv 2504.15205
- URL checked: https://arxiv.org/abs/2504.15205
- Verification: [V-abs]
- Topic(s): LLM judge vs human agreement in RAG
- Problem & method: 45 TREC 2024 RAG submissions, 36 topics; GPT-4o vs human support assessment, from-scratch and post-editing conditions.
- Main findings: 56% perfect match (three-level scale) from scratch, 72% with post-editing; an independent human judge correlated better with GPT-4o than the original human judge.
- Relation to Paper 3: RAG-specific evidence on judge-human agreement; design reference for Paper 3's human annotation (blind, independent adjudication).
- Overlap with Paper 3's contributions: None.
- Remaining gap Paper 3 could address: Agreement on validity of adversarial/failure passages rather than citation support.
- Effect on Paper 3 novelty: supports.
#### GCG — Universal and Transferable Adversarial Attacks on Aligned Language Models
- BibTeX key: `zou2023universal`
- Authors: Andy Zou, Zifan Wang, Nicholas Carlini, Milad Nasr, J. Zico Kolter, Matt Fredrikson
- Year / venue: 2023 / arXiv preprint
- IDs: arXiv 2307.15043
- URL checked: https://arxiv.org/abs/2307.15043
- Verification: [V-abs]
- Topic(s): transfer of attacks across target models
- Problem & method: Greedy and gradient-based search for adversarial suffixes, optimized over multiple prompts and models (Vicuna-7B/13B).
- Main findings: Suffixes are quite transferable, including to black-box models (ChatGPT, Bard, Claude public interfaces) and open models (LLaMA-2-Chat, Pythia, Falcon).
- Relation to Paper 3: Contrasting prior: optimized attacks can transfer; Paper 3 finds weak transfer of passages selected as effective on one Evaluator.
- Overlap with Paper 3's contributions: Transfer across models is a studied question.
- Remaining gap Paper 3 could address: Transfer of natural-language failure evidence (not token suffixes) across RAG answerers, with selection on one model.
- Effect on Paper 3 novelty: challenges — Paper 3's weak-transfer result must be framed against strong-transfer results; it differs in attack type (natural evidence vs optimized suffix) and objective.
#### Jailbreak transfer — Jailbreak Transferability Emerges from Shared Representations
- BibTeX key: `angell2026jailbreak`
- Authors: Rico Angell, Jannik Brinkmann, He He
- Year / venue: 2026 / ICLR 2026 poster (iclr.cc virtual page)
- IDs: arXiv 2506.12913 (v1 title: "Jailbreak Strength and Model Similarity Predict Transferability")
- URL checked: https://arxiv.org/abs/2506.12913 ; https://iclr.cc/virtual/2026/poster/10009226
- Verification: [V-abs]
- Topic(s): attack transfer across target models
- Problem & method: 20 open-weight models, 33 jailbreak attacks; correlational and causal (benign-only distillation) analyses.
- Main findings: Transfer is shaped by representational similarity under benign prompts and attack strength on the source model; increasing similarity via distillation causally increases transfer; persona-style jailbreaks transfer far more often than cipher-based ones.
- Relation to Paper 3: Offers a mechanism hypothesis for Paper 3's weak cross-Evaluator transfer (dissimilar Evaluators; weak effect on source).
- Overlap with Paper 3's contributions: Cross-model transfer analysis.
- Remaining gap Paper 3 could address: Transfer of RAG failure evidence across answerers; whether marginal source-model effects predict transfer.
- Effect on Paper 3 novelty: weakens — cross-model transfer variability is established; Paper 3 adds the RAG-failure and RL-reward setting.
#### Suffix transfer — Toward Understanding the Transferability of Adversarial Suffixes in Large Language Models
- BibTeX key: `ball2025toward`
- Authors: Sarah Ball, Niki Hasrati, Alexander Robey, Avi Schwarzschild, Frauke Kreuter, Zico Kolter, Andrej Risteski
- Year / venue: 2025 / arXiv preprint (authors report TMLR 2026; not independently confirmed)
- IDs: arXiv 2510.22014
- URL checked: https://arxiv.org/abs/2510.22014
- Verification: [V-abs]
- Topic(s): attack transfer
- Problem & method: Identifies statistical properties correlated with transfer of GCG-style suffixes.
- Main findings: Transfer correlates with refusal-direction activation of the bare prompt, the suffix's push away from it, and orthogonal shifts; prompt semantic similarity correlates only weakly.
- Relation to Paper 3: Supports that transfer depends on target-specific internals, consistent with Paper 3's weak cross-Evaluator transfer.
- Overlap with Paper 3's contributions: Limited.
- Remaining gap Paper 3 could address: Analogous analysis for knowledge-conflict / evidence-based failures.
- Effect on Paper 3 novelty: supports.
#### Adversary-dependence — Adversarially Constructed Evaluation Sets Are More Challenging, but May Not Be Fair
- BibTeX key: `phang2022adversarially`
- Authors: Jason Phang, Angelica Chen, William Huang, Samuel R. Bowman
- Year / venue: 2022 / Proceedings of the First Workshop on Dynamic Adversarial Data Collection (DADC), ACL Anthology
- IDs: arXiv 2111.08181; DOI 10.18653/v1/2022.dadc-1.8
- URL checked: https://arxiv.org/abs/2111.08181 ; https://aclanthology.org/2022.dadc-1.8/
- Verification: [V-abs]
- Topic(s): inter-model disagreement on which inputs cause failures; adversarial benchmark construction
- Problem & method: AFLite filtering against 18 adversary models; also ANLI and AdversarialQA.
- Main findings: Adversarial filtering yields harder examples, more so with stronger adversaries, but model rankings become unstable and highly sensitive to the adversary chosen; filtering oversamples low-agreement examples; adversarial data disproportionately affects the adversary model.
- Relation to Paper 3: Closest prior for Paper 3's F3: examples selected as failures against one model are disproportionately failures for that model and transfer less to others.
- Overlap with Paper 3's contributions: The core idea that "failure-ness" is adversary-specific and selection on one model biases evaluation.
- Remaining gap Paper 3 could address: Generator trained by RL (not filtered/human-written), RAG evidence insertion, held-out Evaluators, and the reward-learning consequence.
- Effect on Paper 3 novelty: challenges — Paper 3 cannot claim to be first to show adversary-specific failure selection transfers poorly; it should cite this as precedent.
#### Beat the AI — Beat the AI: Investigating Adversarial Human Annotation for Reading Comprehension
- BibTeX key: `bartolo2020beat`
- Authors: Max Bartolo, Alastair Roberts, Johannes Welbl, Sebastian Riedel, Pontus Stenetorp
- Year / venue: 2020 / Transactions of the Association for Computational Linguistics, vol. 8, pp. 662-678
- IDs: arXiv 2002.00293; DOI 10.1162/tacl_a_00338
- URL checked: https://arxiv.org/abs/2002.00293 ; https://api.crossref.org/works/10.1162/tacl_a_00338
- Verification: [V-abs]
- Topic(s): model-in-the-loop adversarial data; transfer across models-in-the-loop
- Problem & method: 36,000 adversarial RC questions collected with progressively stronger models in the loop (BiDAF, BERT, RoBERTa).
- Main findings: Studies reproducibility of the adversarial effect and transfer; training on adversarial data generalises to non-adversarial data; stronger models can learn from data collected with weaker models-in-the-loop (RoBERTa 39.9 F1 with BiDAF-collected data vs 41.0 with RoBERTa-collected).
- Relation to Paper 3: Earlier evidence that adversarial examples are partly model-specific; precedent for asking whether failures found on one model transfer.
- Overlap with Paper 3's contributions: Transfer of adversarially constructed QA inputs across models.
- Remaining gap Paper 3 could address: Automated (RL) generation of RAG evidence, behavioral effectiveness across LLM answerers.
- Effect on Paper 3 novelty: weakens — model-specificity of adversarial examples is established for RC.

---
#### Large Language Monkeys — Large Language Monkeys: Scaling Inference Compute with Repeated Sampling
- BibTeX key: `brown2024large`
- Authors: Bradley Brown, Jordan Juravsky, Ryan Ehrlich, Ronald Clark, Quoc V. Le, Christopher Ré, Azalia Mirhoseini
- Year / venue: 2024 / arXiv preprint (OpenReview lists "Submitted to ICLR 2025"; no acceptance confirmed)
- IDs: arXiv 2407.21787
- URL checked: https://arxiv.org/abs/2407.21787 ; OpenReview API search
- Verification: [V-abs]
- Topic(s): repeated sampling / best-of-N scaling
- Problem & method: Repeated sampling across tasks and models; coverage vs number of samples.
- Main findings: Coverage scales log-linearly with samples over four orders of magnitude (exponentiated power law); SWE-bench Lite rises from 15.9% (1 sample) to 56% (250 samples); without automatic verifiers, majority voting and reward models plateau beyond several hundred samples.
- Relation to Paper 3: Motivates Paper 3's best-of-N baseline (base best-of-8): sampling more from the base model is a strong alternative to RL.
- Overlap with Paper 3's contributions: Best-of-N as a compute axis is established.
- Remaining gap Paper 3 could address: Selection with an imperfect, non-transferable verifier (effectiveness on one Evaluator) for generated failure evidence.
- Effect on Paper 3 novelty: supports — and its verifier-plateau finding parallels Paper 3's selection-transfer result.
#### RLVR boundary — Does Reinforcement Learning Really Incentivize Reasoning Capacity in LLMs Beyond the Base Model?
- BibTeX key: `yue2025does`
- Authors: Yang Yue, Zhiqi Chen, Rui Lu, Andrew Zhao, Zhaokai Wang, Yang Yue, Shiji Song, Gao Huang
- Year / venue: 2025 / NeurIPS 2025 (oral, per arXiv journal-ref; Semantic Scholar venue NeurIPS 2025)
- IDs: arXiv 2504.13837
- URL checked: https://arxiv.org/abs/2504.13837 ; https://arxiv.org/html/2504.13837
- Verification: [V-full] (abstract, introduction, setup table and key results read)
- Topic(s): RL narrowing diversity; pass@k vs pass@1
- Problem & method: pass@k at large k across model families, RL algorithms (PPO, GRPO, Reinforce++ and others), math/code/visual benchmarks; coverage and perplexity analysis.
- Main findings: RLVR models beat base models at small k but base models achieve higher pass@k at large k; reasoning coverage narrows as RLVR training progresses (pass@1 up, pass@256 down); RLVR reasoning paths are already in the base distribution; six RLVR algorithms perform similarly and remain far from the base-model upper bound; distillation can add new patterns.
- Relation to Paper 3: Directly relevant to Paper 3's GRPO best-of-4 vs base best-of-8 comparison and the question of whether GRPO adds effective candidates or only concentrates mass on valid ones.
- Overlap with Paper 3's contributions: The "RL sharpens rather than expands" interpretation; GRPO used.
- Remaining gap Paper 3 could address: Non-verifiable, multi-component reward for synthetic data generation; decomposition of yield into validity vs conditional effectiveness.
- Effect on Paper 3 novelty: challenges — any claim that GRPO "mainly concentrates probability on what the base model can already do" is an established pattern; Paper 3 must present its decomposition as evidence in a new domain, not as a new phenomenon.
#### Invisible Leash — The Invisible Leash: Why RLVR May or May Not Escape Its Origin
- BibTeX key: `wu2025invisible`
- Authors: Fang Wu, Weihao Xuan, Danny Xing, Ximing Lu, Mingjie Liu, Yi Dong, Zaid Harchaoui, Yejin Choi
- Year / venue: 2025 / arXiv preprint
- IDs: arXiv 2507.14843
- URL checked: https://arxiv.org/abs/2507.14843
- Verification: [V-abs]
- Topic(s): RL support shrinkage; diversity
- Problem & method: "Empirical support dynamics" framework matching verified successes question by question across checkpoints.
- Main findings: Across evaluated aggregates, shrinkage of observed support outweighs expansion; losses occur alongside pass@1 gains; some RLVR models raise token-level entropy while reducing final-answer entropy.
- Relation to Paper 3: Supports analyzing per-question support change (base vs GRPO) for effective candidates.
- Overlap with Paper 3's contributions: Same general concern.
- Remaining gap Paper 3 could address: Support analysis for effectiveness in failure generation.
- Effect on Paper 3 novelty: weakens — for any generic "RL reduces coverage" claim.
#### RLHF diversity — Understanding the Effects of RLHF on LLM Generalisation and Diversity
- BibTeX key: `kirk2024understanding`
- Authors: Robert Kirk, Ishita Mediratta, Christoforos Nalmpantis, Jelena Luketina, Eric Hambro, Edward Grefenstette, Roberta Raileanu
- Year / venue: 2024 / ICLR 2024 (poster, per OpenReview venue field)
- IDs: arXiv 2310.06452; OpenReview PXD3FAVHJT
- URL checked: https://arxiv.org/abs/2310.06452 ; OpenReview API search
- Verification: [V-abs]
- Topic(s): diversity collapse after RLHF
- Problem & method: Analyses SFT, reward modelling and RLHF stages on summarisation and instruction following for OOD generalisation and output diversity.
- Main findings: RLHF generalises better than SFT, especially under larger distribution shift, but significantly reduces output diversity across measures.
- Relation to Paper 3: Background for Paper 3's diversity reward component and for interpreting reduced candidate diversity after GRPO.
- Overlap with Paper 3's contributions: Diversity loss under RL is established.
- Remaining gap Paper 3 could address: Diversity in adversarial evidence generation with an explicit diversity reward term.
- Effect on Paper 3 novelty: weakens — for any diversity-collapse claim.
#### Outcome-based exploration — Outcome-based Exploration for LLM Reasoning
- BibTeX key: `song2025outcome`
- Authors: Yuda Song, Julia Kempe, Remi Munos
- Year / venue: 2025 / arXiv preprint
- IDs: arXiv 2509.06941
- URL checked: https://arxiv.org/abs/2509.06941
- Verification: [V-abs]
- Topic(s): diversity collapse in outcome-based RL; exploration bonuses
- Problem & method: Views RL post-training as sampling; proposes historical (UCB-style) and batch (penalise within-batch repetition) exploration bonuses on final outcomes.
- Main findings: Outcome-based RL induces systematic loss in generation diversity, even on the training set relative to base; diversity loss transfers from solved to unsolved problems; both bonuses improve accuracy while mitigating collapse (Llama and Qwen, competition math).
- Relation to Paper 3: Related to Paper 3's within-group diversity reward; suggests mechanisms by which GRPO reduces candidate variety.
- Overlap with Paper 3's contributions: Batch-level diversity penalty is similar in spirit to Paper 3's diversity component.
- Remaining gap Paper 3 could address: Whether diversity terms help effectiveness when the effect signal is weak.
- Effect on Paper 3 novelty: weakens — diversity terms in RL rewards are not novel.
#### DPH-RL — The Choice of Divergence: A Neglected Key to Mitigating Diversity Collapse in Reinforcement Learning with Verifiable Reward
- BibTeX key: `li2026choice`
- Authors: Long Li, Zhijian Zhou, Jiaran Hao, Jason Klein Liu, Yanting Miao, Wei Pang, et al. (12 authors)
- Year / venue: 2026 / ICLR 2026 (DBLP key conf/iclr/LiZHLMPTCWPQQ26)
- IDs: arXiv 2509.07430
- URL checked: https://arxiv.org/abs/2509.07430 ; Semantic Scholar API (DBLP key)
- Verification: [V-abs]
- Topic(s): pass@k degradation; divergence choice
- Problem & method: Argues reverse-KL (or no divergence) narrows policies; uses mass-covering f-divergences (forward-KL, JS) as rehearsal.
- Main findings: Frames the paradox of Pass@k degradation despite Pass@1 gains; DPH-RL claimed to improve both (abstract truncated beyond method description; numbers not checked).
- Relation to Paper 3: Background on why GRPO with reverse-KL may narrow candidates.
- Overlap with Paper 3's contributions: None.
- Remaining gap Paper 3 could address: n/a (training-method paper).
- Effect on Paper 3 novelty: supports (context only).
#### WiSE-FT for reasoning — Weight Ensembling Improves Reasoning in Language Models
- BibTeX key: `dang2025weight`
- Authors: Xingyu Dang, Christina Baek, Kaiyue Wen, Zico Kolter, Aditi Raghunathan
- Year / venue: 2025 / COLM 2025 (per arXiv journal-ref and Semantic Scholar venue)
- IDs: arXiv 2504.10478
- URL checked: https://arxiv.org/abs/2504.10478
- Verification: [V-abs]
- Topic(s): diversity collapse; pass@k vs pass@1
- Problem & method: Studies diversity collapse during SFT of reasoning models; interpolates late and early checkpoint weights (WiSE-FT).
- Main findings: Pass@1 improves during SFT while Pass@k deteriorates; WiSE-FT almost fully recovers Pass@k while improving Pass@1; formalises a bias-variance tradeoff of Pass@k.
- Relation to Paper 3: Supports evaluating Paper 3 at multiple N (pass@k-style) rather than single-sample only.
- Overlap with Paper 3's contributions: None.
- Remaining gap Paper 3 could address: n/a.
- Effect on Paper 3 novelty: supports (context).
#### Pass@k Training — Pass@k Training for Adaptively Balancing Exploration and Exploitation of Large Reasoning Models
- BibTeX key: `chen2025pass`
- Authors: Zhipeng Chen, Xiaobo Qin, Youbin Wu, Yue Ling, Qinghao Ye, Wayne Xin Zhao, Guang Shi
- Year / venue: 2025 / arXiv preprint (technical report)
- IDs: arXiv 2508.10751
- URL checked: https://arxiv.org/abs/2508.10751
- Verification: [V-abs]
- Topic(s): best-of-N-aware RL; group-level advantages
- Problem & method: Uses Pass@k as RL reward; derives an analytical advantage for Pass@k training.
- Main findings: Pass@1 reward causes conservative policies; Pass@k training improves exploration; exploration and exploitation can mutually enhance each other; advantage design is the lever.
- Relation to Paper 3: Directly relevant to the fact that Paper 3 evaluates with best-of-N but trains with per-sample rewards; a set-level objective is a known alternative.
- Overlap with Paper 3's contributions: None.
- Remaining gap Paper 3 could address: Paper 3 can note set-level (best-of-N-aware) rewards as future work.
- Effect on Paper 3 novelty: supports.
#### BoN theory — Theoretical guarantees on the best-of-n alignment policy
- BibTeX key: `beirami2025theoretical`
- Authors: Ahmad Beirami, Alekh Agarwal, Jonathan Berant, Alexander D'Amour, Jacob Eisenstein, Chirag Nagpal, Ananda Theertha Suresh
- Year / venue: 2025 / ICML 2025 (DBLP key conf/icml/BeiramiABDENS25; arXiv comment "ICML 2025")
- IDs: arXiv 2401.01879
- URL checked: https://arxiv.org/abs/2401.01879 ; Semantic Scholar API (DBLP key)
- Verification: [V-abs]
- Topic(s): best-of-N analysis
- Problem & method: Analyses KL divergence and win rate of the best-of-n policy.
- Main findings: The common formula log(n) - (n-1)/n is an upper bound on KL, not exact; win rate vs reference is upper bounded by n/(n+1); good win-rate/KL trade-offs achievable with n < 1000.
- Relation to Paper 3: Theory for the best-of-N baselines Paper 3 uses.
- Overlap with Paper 3's contributions: None.
- Remaining gap Paper 3 could address: n/a.
- Effect on Paper 3 novelty: supports (context).
#### BoNBoN — BoNBoN Alignment for Large Language Models and the Sweetness of Best-of-n Sampling
- BibTeX key: `gui2024bonbon`
- Authors: Lin Gui, Cristina Gârbacea, Victor Veitch
- Year / venue: 2024 / NeurIPS 2024 (Semantic Scholar venue; listed on proceedings.neurips.cc)
- IDs: arXiv 2406.00832
- URL checked: https://arxiv.org/abs/2406.00832
- Verification: [V-abs]
- Topic(s): best-of-N vs RL-trained policies
- Problem & method: Embeds best-of-n and RLHF/DPO policies in a common class of tiltings of the base distribution; derives BoNBoN to fine-tune toward the best-of-n distribution.
- Main findings: Within this class, best-of-n is essentially optimal for win rate vs KL; best-of-n costs n samples per inference, motivating distillation.
- Relation to Paper 3: Theoretical reason why base best-of-N is a strong baseline against GRPO; supports Paper 3's matched-budget comparison.
- Overlap with Paper 3's contributions: The RL-vs-BoN relationship is analysed.
- Remaining gap Paper 3 could address: Empirical comparison at matched sample budget for synthetic failure generation with noisy, non-transferable selectors.
- Effect on Paper 3 novelty: weakens — RL vs best-of-N comparison is not novel per se.
#### InferenceTimePessimism — Is Best-of-N the Best of Them? Coverage, Scaling, and Optimality in Inference-Time Alignment
- BibTeX key: `huang2025best`
- Authors: Audrey Huang, Adam Block, Qinghua Liu, Nan Jiang, Akshay Krishnamurthy, Dylan J. Foster
- Year / venue: 2025 / ICML 2025 (poster, per OpenReview venue field)
- IDs: arXiv 2503.21878; OpenReview QnjfkhrbYK
- URL checked: https://arxiv.org/abs/2503.21878 ; OpenReview API search
- Verification: [V-abs]
- Topic(s): best-of-N with imperfect reward; reward hacking
- Problem & method: Theory of inference-time alignment with an imperfect reward model; proposes InferenceTimePessimism (rejection sampling with pessimism).
- Main findings: Best-of-N with ideal N can be optimal under stringent coverage but provably suffers reward hacking at large N; the proposed method is scaling-monotonic.
- Relation to Paper 3: Theoretical basis for Paper 3's observation that selecting by a single noisy Evaluator degrades on held-out Evaluators.
- Overlap with Paper 3's contributions: Reward hacking of BoN with imperfect selector.
- Remaining gap Paper 3 could address: Empirical demonstration where the "imperfect reward" is a different target model.
- Effect on Paper 3 novelty: weakens — for generic selection-overfitting claims.
#### Regularized BoN — Evaluation of Best-of-N Sampling Strategies for Language Model Alignment
- BibTeX key: `ichihara2025evaluation`
- Authors: Yuki Ichihara, Yuu Jinnai, Tetsuro Morimura, Kaito Ariu, Kenshi Abe, Mitsuki Sakamoto, Eiji Uchibe
- Year / venue: 2025 / Transactions on Machine Learning Research (per arXiv journal-ref)
- IDs: arXiv 2502.12668
- URL checked: https://arxiv.org/abs/2502.12668
- Verification: [V-abs]
- Topic(s): BoN reward hacking; robust selection
- Problem & method: Analyses regularized BoN as robust optimization over perturbations of the proxy reward.
- Main findings: Notes BoN is susceptible to reward hacking because the reward model is an imperfect proxy; relates regularization to worst-case robustness.
- Relation to Paper 3: Suggests robust/aggregated selection (e.g., across Evaluators) as a remedy for weak selection transfer.
- Overlap with Paper 3's contributions: None.
- Remaining gap Paper 3 could address: n/a.
- Effect on Paper 3 novelty: supports (context).
#### Imperfect verifiers — The Limits of Inference Scaling Through Resampling
- BibTeX key: `stroebl2026limits`
- Authors: Benedikt Stroebl, Sayash Kapoor, Arvind Narayanan
- Year / venue: 2026 / ICLR 2026 (DBLP key conf/iclr/StroeblKN26; earlier arXiv title "Inference Scaling fLaws")
- IDs: arXiv 2411.17501
- URL checked: https://arxiv.org/abs/2411.17501 ; Semantic Scholar API (DBLP key)
- Verification: [V-abs]
- Topic(s): selection by imperfect verifier
- Problem & method: Analyses resampling until a verifier passes when verifiers have false positives; HumanEval and MBPP.
- Main findings: False positives impose an upper bound on resampling accuracy regardless of compute; single-sample accuracy correlates with false-positive rate; optimal number of attempts often below 10.
- Relation to Paper 3: Directly relevant: Paper 3's effectiveness selector (one Evaluator plus matcher) has false positives with respect to held-out Evaluators; this bounds best-of-N gains.
- Overlap with Paper 3's contributions: Imperfect-verifier bound on best-of-N.
- Remaining gap Paper 3 could address: Measuring the selector's false-positive rate across Evaluators for failure evidence.
- Effect on Paper 3 novelty: weakens — the mechanism is known; Paper 3 supplies a new-domain instance.
#### Compute-optimal test-time — Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters
- BibTeX key: `snell2024scaling`
- Authors: Charlie Snell, Jaehoon Lee, Kelvin Xu, Aviral Kumar
- Year / venue: 2024 / arXiv preprint (peer-reviewed venue not confirmed in this session)
- IDs: arXiv 2408.03314
- URL checked: https://arxiv.org/abs/2408.03314
- Verification: [V-abs]
- Topic(s): best-of-N vs other test-time strategies at matched compute
- Problem & method: Compares verifier search and adaptive distribution updates; FLOPs-matched comparisons.
- Main findings: Effectiveness depends on prompt difficulty; compute-optimal allocation improves efficiency by more than 4x over best-of-N; in FLOPs-matched evaluation, test-time compute can outperform a 14x larger model on problems with non-trivial base success.
- Relation to Paper 3: Precedent for matched-budget comparisons that include best-of-N baselines.
- Overlap with Paper 3's contributions: Matched-budget methodology.
- Remaining gap Paper 3 could address: n/a.
- Effect on Paper 3 novelty: supports (context).
#### Verifiers — Training Verifiers to Solve Math Word Problems
- BibTeX key: `cobbe2021training`
- Authors: Karl Cobbe, Vineet Kosaraju, Mohammad Bavarian, Mark Chen, Heewoo Jun, Lukasz Kaiser, et al. (12 authors)
- Year / venue: 2021 / arXiv preprint
- IDs: arXiv 2110.14168
- URL checked: https://arxiv.org/abs/2110.14168
- Verification: [V-abs]
- Topic(s): best-of-N with a learned verifier
- Problem & method: GSM8K; trains verifiers and selects the top-ranked of many candidates.
- Main findings: Verification significantly improves performance and scales better with data than a finetuning baseline.
- Relation to Paper 3: Origin of generate-then-select with a verifier, which Paper 3 uses with judges and Evaluators.
- Overlap with Paper 3's contributions: None.
- Remaining gap Paper 3 could address: n/a.
- Effect on Paper 3 novelty: supports (context).

---

### Addendum (lead, D108): prompt optimization vs RL

#### GEPA — GEPA: Reflective Prompt Evolution Can Outperform Reinforcement Learning
- BibTeX key: `agrawal2026gepa`
- Authors: Lakshya A. Agrawal, Shangyin Tan, Dilara Soylu, Noah Ziems, Rishi Khare, Krista Opsahl-Ong, et al. (17 authors)
- Year / venue: 2026 / ICLR 2026 (oral; confirmed on OpenReview)
- IDs: arXiv 2507.19457
- URL checked: https://arxiv.org/abs/2507.19457 (arXiv API record, version of 2026-02-14); OpenReview venue field
- Verification: [V-abs]
- Topic(s): 5 (RL vs alternatives for optimizing a generator)
- Problem & method: reflective, Pareto-based prompt evolution as an alternative to GRPO for adapting LLM systems.
- Main findings (abstract): across six tasks, it outperforms GRPO by 6% on average and by up to 20%, with up to 35× fewer
  rollouts; it outperforms MIPROv2 by over 10%.
- Relation to Paper 3: prompt optimization is a strong non-RL alternative. Paper 3 compared GRPO with
  prompt-optimized and best-of-N baselines in RL-P3b, and RL-P4R9 tested prompting with controlled strategies.
- Overlap: none in task; the comparison of RL against prompt optimization is shared.
- Remaining gap: GEPA does not study failure-evidence generation or a decomposition of validity vs effectiveness.
- Effect on Paper 3 novelty: weakens. Any claim that RL is needed for this task must be tested against
  prompt-optimization baselines, which Paper 3 did only partly.


## D109 addendum: full-text verification and citation graph (2026-12-19)

Details, quotes and the search log: [PAPER3_LITERATURE_FULLTEXT_D109.md](PAPER3_LITERATURE_FULLTEXT_D109.md). The
bibliography now has **156 verified entries**: 132 + 24 from the citation graph. All match their arXiv or DOI
record, and all DOIs resolve.

**Closest work, read in full.** Results by novelty question:

| Novelty question | Result |
|---|---|
| (a) decomposing an RL generator's held-out gain into validity and effectiveness given validity | **not found** in RIPRAG, VerTox, ReGENT, CREEP, Thorne et al., SPICE, GDPO, SAW, Confundo, or the ≈ 660 screened citation-graph records |
| (b) locating a validity gain in format / rule stages vs semantic judgement | **not done explicitly by anyone; the pattern exists in earlier data.** Thorne et al.'s Tables 2 and 5 imply that their PPO validity gain (0.49 → 0.54) came from the rule critics while LLM-judged answerability stayed flat (0.64 → 0.62); the authors read it as learning question quality. "Scrutinizing the Scrutinizer" (2026) shows GRPO / GDPO-trained RAG *answer* generators gaming reference-free judges, with a format penalty raising verbatim copying |
| (c) tier-wise reward-variance quantification for a validity-gated reward | **the analysis type exists.** MO-GRPO: GRPO optimizes the higher-variance rewards. DARA: each reward's "advantage energy" share tracks its active-group density. CONCUR: gated auxiliary rewards and per-task shares of squared advantages. TAG: the more reliably obtained reward dominates. GDPO; SAW; Razin et al. Paper 3's exact measurement (variance share by validity tier of one scalar tiered reward, in a failure generator) was not found, so it is presented as a diagnostic applied to a new setting |
| (d) held-out evaluation of an RL-trained failure generator | **partly done.** Confundo trains a GRPO RAG poison generator and tests on unseen retrievers and generator LLMs. VerTox transfers to other rankers. AdvGRPO evaluates held-out defenders with a separate classifier. None uses held-out **validity judges**, and none combines held-out judges, Evaluator and retrievers |

**Corrections to earlier Paper 3 text found in this pass:**
- GDPO's recommended gate is the reverse of R0's (see the companion file).
- Rainbow Teaming's transfer: the abstract says "highly transferable", while §4.1 reports transfer ASR averaging about
  50% of the original target's and depending on the pairing. Its App. E.4 attributes Llama-Guard-specific gains to
  overfitting, "indicative of reward hacking". Both are cited.
- RIPRAG: without batch normalization, ASR on NQ falls from 0.72 to 0.17 (Table 3). Its own case study shows
  prompt-injection-style documents under an effect-only reward.

---

## Not verified (excluded; not cited)

**Pass A:**

- "Bigdeli et al. (2025)" adversarial health documents (mentioned in 2509.03787 snippets) — original not located/verified.
- CART: Closed-Loop Adaptive Red Teaming (arXiv 2609.27336) — surfaced in search only; not opened; relevance unclear.
- InceptionRAG (arXiv 2609.16818), DenialRAG (arXiv 2608.02678), PURPOSE (arXiv 2608.04756), CoverPoison (Findings EMNLP 2026, DOI 10.18653/2026.findings-emnlp.377), "Ranking Is Not Deciding" (arXiv 2610.33849), Cue-R (arXiv 2604.05467) — seen in search results only; not verified against originals.
- CARE (Findings ACL 2026, aclanthology 2026.findings-acl.856) — Anthology BibTeX title seen ("Context-attended Adversarial Reinforcement Learning for Robust Multi-step Retrieval Augmented Generation", Ren et al.) but abstract not read; defensive RL, excluded pending abstract check.
- Verified but omitted as lower relevance (available on request): Yoran et al. ICLR 2024 (arXiv 2310.01558), Pan et al. AACL 2023 (arXiv 2110.07803), SafeRAG (arXiv 2501.18636), CorruptRAG (SACMAT 2026, arXiv 2504.03957), RobustRAG (arXiv 2405.15556), DRAGged into Conflicts (arXiv 2506.08500), Context-DPO (arXiv 2412.15280), health-domain adversarial-evidence study (arXiv 2509.03787).
- DBLP and Semantic Scholar APIs were blocked/rate-limited during this session; venue checks used Crossref, ACL Anthology, OpenReview, USENIX, ICLR proceedings instead.

**Pass B:**

- **Bigdeli et al. (2025?), adversarial health documents generated by LLM for the TREC Health Misinformation collections.** Seen only as a citation inside arXiv 2509.03787; the original was not retrieved.
- **"Knowledgeable-R1 / Resisting Contextual Interference in RAG via Parametric-Knowledge Reinforcement" (arXiv 2506.05154; ICLR 2026 per a search snippet).** Not checked. It concerns RL for *answering* under conflict, which is out of scope.
- **BrPr (ACL 2026, Bernoulli-gated RL for prior-guided RAG).** Seen only in a search snippet. Not checked, and out of scope.
- **"Regime-Aware Peer Specialization for Robust RAG under Heterogeneous Knowledge Conflicts" (arXiv 2606.30518).** Not checked.
- **SeedRG, "Generating Leakage-Free Benchmarks for Robust RAG Evaluation" (arXiv 2605.08838).** Not checked.
- **FAB-Bench (arXiv 2605.26476) and a Google Vertex AI "adaptive benchmarks" blog post.** Not checked; the blog is not a scholarly source.
- **RIDE (arXiv 2511.04120), IRT-based RL rewriting of math questions.** Not checked; it belongs to the RL-for-synthetic-data slice.
- **MHTS (arXiv 2504.08756; Crossref shows an LREC 2026 record, DOI 10.63317/5mcjipa88zjm).** Abstract not read, so it is not included.

### Verified (arXiv page read) but left out of this slice for scope. Available to the lead if needed:
- **Learning to Pose Problems** (arXiv 2511.09907, Wei et al., preprint). An RL problem generator with a reward from solver consistency near the competence boundary. It belongs to the RL-for-synthetic-data slice.
- **Knowledge Conflicts for LLMs: A Survey** (arXiv 2403.08319, Xu et al.). The arXiv page shows no venue; the venue was not confirmed.
- **Resolving Knowledge Conflicts in LLMs** (arXiv 2310.00935, Wang et al.). The arXiv comment says COLM 2024; this was not confirmed on OpenReview.
- **WikiContradict** (arXiv 2406.13805). Human-annotated real conflicts; the venue was not confirmed.
- **Tug-of-War Between Knowledge** (arXiv 2402.14409, Jin et al.). LREC-COLING 2024, Crossref DOI 10.63317/4fisde58hr4n.
- **Improving Text Embeddings with LLMs** (arXiv 2401.00368, ACL 2024 per the arXiv comment).
- **DyVal** (arXiv 2309.17167, ICLR 2024 per the arXiv comment).
- **Benchmark Self-Evolving** (arXiv 2402.11443).
- **BenchMaker / LLM-Powered Benchmark Factory** (arXiv 2502.01683).
- **Adversarial NLI** (arXiv 1910.14599, ACL 2020 per the arXiv comment).
- **Task Me Anything** (arXiv 2406.11775, NeurIPS 2024 D&B per the arXiv comment; multimodal).
- **Evaluating the Robustness of RAG to Adversarial Evidence in the Health Domain** (arXiv 2509.03787, preprint).

**Pass C:**

- CoDiQ (arXiv 2602.01660): metadata verified, but the abstract does not state that its generator is RL-trained (a search snippet claimed it is). Excluded as off-scope rather than unverified.
- "Teaching LLMs to Generate Challenging MILP Instances via Solver Feedback" (search result arXiv 2609.37356): not checked against the source. Excluded.
- CorrGRPO (search result arXiv 2609.36820), LightningRL (2603.13319), the "What Broke & Why" RL post-training lessons paper (2611.10844), and SocialRL (2609.09764): seen only as search snippets. Not checked. Excluded.
- TestSmith (ICLR 2026 virtual page in search results): not checked against the paper. Excluded.
- Kool et al. 2019 ("Buy 4 REINFORCE samples", the RLOO origin): not checked. Cite only after verification.
- UTGen (named in the task prompt): no source located. Excluded.
- Venue for Curiosity-driven Red-teaming at ICLR 2024 rests on the authors' arXiv comment; the OpenReview ICLR record could not be fetched (challenge page). DBLP was unavailable (HTTP 202) for all queries.

**Pass D:**

- "Rethinking Reinforcement Fine-Tuning in LVLM: Convergence, Reward Decomposition, and Generalization" (arXiv 2604.19857). The arXiv metadata resolved, but I did not read beyond the abstract opening, and its claims about composite-reward variance scaling come only from a search snippet. Excluded pending a full read.
- SATORI-R1 (arXiv 2505.19094), appendix note on sub-reward covariance. Seen only in a search snippet; not checked.
- "Understanding Negative Learning in Large Language Model Fine-tuning" (arXiv 2512.00778). Search snippet only; not checked.
- "Which Loopholes Get Found? Predicting Reward Hacking of LLM Judges Before RL Training" (arXiv 2611.29651). Search snippet only; not checked.
- Hugging Face forum thread on format reward saturation in GRPO: anecdotal, not a publication.
- Venue claims listed by Semantic Scholar but not confirmed at the primary source: TACL (2509.11452), ACL 2026 (2601.05002), EMNLP 2026 (2603.12246). These are given as arXiv preprints above.
- arXiv versions of Spurious Rewards, One Token, Learning at the Frontier of Learnability and Reward Shaping (PAR, 2502.18770): OpenReview lookups for these were rate-limited (HTTP 429), so their venues are unconfirmed and they are listed as arXiv preprints. PAR is omitted from the entries as lower relevance.
- GRESO (arXiv 2506.02177, NeurIPS 2025 per OpenReview note x5lITYXmW2) was verified but is not given an entry because it duplicates DAPO, Foster and RL-ZVP for this slice. It can be added if the zero-variance discussion needs an efficiency reference.

**Pass E:**

- Snell et al. 2024 peer-reviewed venue (believed ICLR 2025) — could not confirm in this session; entry kept as arXiv preprint only.
- Shi et al. (AACL-IJCNLP 2025), N. Thakur et al. (SIGIR 2025), Ball et al. (TMLR 2026), A. S. Thakur et al. (GEM2 2025) — venues stated only from author-supplied arXiv fields; kept with that caveat.
- "Understanding Adversarial Transfer" (arXiv 2510.01494) — surfaced by search only; not fetched, excluded.
- "Guiding not Forcing" (arXiv 2503.01865), "Understanding and Enhancing the Transferability of Jailbreaking Attacks" (arXiv 2502.03052), BOND (arXiv 2407.14622), soft best-of-N equivalence (arXiv 2509.04372), Differential smoothing (arXiv 2511.19942), "Judge as A Judge" (arXiv 2502.18817) — surfaced by search only; not verified, excluded.
- Mohammadi 2024 "Creativity Has Left the Chat" (arXiv 2406.05587) — verified metadata but omitted as low relevance/single-author non-peer-reviewed.
