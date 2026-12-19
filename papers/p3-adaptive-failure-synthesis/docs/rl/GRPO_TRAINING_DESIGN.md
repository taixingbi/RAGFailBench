# Paper 3 / RL-P0 — GRPO training design and GPU memory feasibility

All numbers here are **estimates**. RL-P2 profiling replaces them with measurements.

## 1. Base model

| Option | For | Against | Recommendation |
|---|---|---|---|
| **Qwen2.5-7B-Instruct** | brief's choice; Apache-2.0; Paper 1's generator until 2026-10-25; mature TRL / vLLM support; no thinking mode to manage | older than Qwen3; same family as P2's B00 generator (`qwen3-32b`), which was weakest on QA generation, so the headroom is plausible | **primary** |
| Qwen3-8B (non-thinking) | GEPA's GRPO baseline, so results are directly comparable to the closest prior work | thinking / non-thinking switching; reasoning tokens raise generation cost | alternative (D040) |
| Qwen2.5-1.5B-Instruct | Apache-2.0, fast | weak | **debug / pipeline tests only** |
| Qwen2.5-3B-Instruct | — | Qwen Research licence (not Apache) | avoid |

The checkpoint is frozen by Hugging Face revision hash, recorded in the run config. Base weights
are never modified; only LoRA adapters are trained.

## 2. GRPO loop (TRL `GRPOTrainer`, no critic)

1. **Prompt:** source passage (≤ 600 tokens), question, reference answer, supporting sentence,
   target operator, operator instructions (B00 or B01 prompt).
2. **Generation:** vLLM colocate samples G completions per prompt (temperature 1.0, top-p 1.0).
3. **Reward** (`REWARD_DESIGN.md`): an asynchronous reward function, in this order:
   - deterministic checks;
   - batched Bedrock judge calls, only for completions that pass the deterministic checks;
   - retrieval scoring (local);
   - evaluator call (Bedrock);
   - group-level diversity.

   Verifier outages are masked.
4. **Update:** group-relative advantages, then the clipped policy loss (+ KL to the base policy
   if β > 0). With LoRA, the reference model is the base with adapters disabled, so it needs no
   extra memory.

No separate critic or value model: GRPO's group baseline replaces it, and nothing in this task
justifies adding one.

## 3. GPU memory estimate (Qwen2.5-7B)

Model facts: 7.61B parameters, 28 layers, hidden 3,584, MLP 18,944, vocabulary 152,064.

| Item | bf16 LoRA + vLLM colocate (g6e, L40S 45.8 GB usable) | QLoRA 4-bit, HF generate (g5 / g6, 22.9 GB usable) |
|---|---|---|
| Policy weights | 15.2 GB | ~5.5 GB (NF4 + bf16 embeddings / head) |
| LoRA r = 16, all linear layers (≈ 40M params) + AdamW states + fp32 master | ~0.6 GB | ~0.6 GB |
| Activations, gradient checkpointing, micro-batch 4 × ~1.2k tokens | 2–4 GB | 2–4 GB |
| Log-probs over completion tokens (384 × 152k × 4 B × micro-batch 4) | ~0.9 GB | ~0.9 GB |
| vLLM engine (bf16 weights 15.2 GB + KV cache 2–4 GB) | ~18 GB (`vllm_gpu_memory_utilization` ≈ 0.40) | does not fit next to training |
| CUDA context, allocator fragmentation | 1.5–2.5 GB | 1.5–2.5 GB |
| **Total** | **≈ 38–42 GB** (fits, ~4–8 GB headroom) | **≈ 11–14 GB** (fits; generation slow) |

Implications:
- A 24 GB GPU cannot hold bf16 weights for both training and vLLM. It must use QLoRA with
  Hugging Face generation (slow, memory-bandwidth-bound decoding of a dequantised model) or
  two GPUs.
- The L40S fits the faster configuration on one GPU.

## 4. Throughput estimate per GRPO step

Assumed: 8 prompts × G 8 = 64 completions, about 300 generated tokens each, about 1.2k tokens
per sequence.

| Phase | g6e.xlarge (L40S, bf16 + vLLM) | g5.xlarge (A10G, QLoRA + HF generate) | g6.xlarge (L4, QLoRA + HF generate) |
|---|---|---|---|
| Generation (19k tokens) | 8–15 s (vLLM batched) | 40–80 s | 80–160 s (300 GB/s bandwidth) |
| Reward (Bedrock, ~130 calls, 32 in flight) | 4–8 s | 4–8 s | 4–8 s |
| Policy forward / backward (+ reference log-probs if β > 0) | 50–80 s | 150–250 s | 200–350 s |
| Weight sync to vLLM | 2–5 s | — | — |
| **Step** | **≈ 65–110 s** | **≈ 200–340 s** | **≈ 290–520 s** |
| $ per step (on demand) | $0.034–0.057 | $0.056–0.095 | $0.065–0.116 |

The cheapest instance per hour (g6) is the most expensive per step: decoding is bound by memory
bandwidth (L4 300 GB/s, A10G 600 GB/s, L40S 864 GB/s) and QLoRA adds dequantisation. RL-P2
measures g6e first, and optionally g5 for one hour, to confirm.

## 5. Proposed configuration (pilot → main)

| Setting | Pilot (RL-P2) | Main (RL-P3) |
|---|---|---|
| Model | Qwen2.5-1.5B (debug), then 7B | 7B |
| LoRA | r 16, α 32, dropout 0.05, all linear projections | same (r 32 if underfitting) |
| Group size G | 4 | 8 |
| Prompts per step | 8 | 8 (gradient accumulation to an effective 16 if stable) |
| Max prompt / completion tokens | 1,024 / 384 | same |
| Learning rate | 1e-5, cosine, warm-up 10 steps | 5e-6 – 2e-5 (dev) |
| KL β | 0.02 (set explicitly; TRL's default differs across versions) | 0.02; ablation β = 0 |
| Clip ε | 0.2 | 0.2 |
| Loss type | the pinned TRL version's GRPO / DAPO-style option, chosen and logged | same |
| Steps | 50 (1.5B) + 30 (7B) | 300–500 (≈ 2 epochs over ~1,500 training prompts × 3 operators) |
| Checkpoints | every 10 steps (resume test) | every 25 steps → S3 (adapter + optimizer + trainer state + RNG) |
| Dev evaluation | every 25 steps, 60 items | every 50 steps, 150 items, training and held-out judge subsample |
| Seeds | 1 | 3 per trained arm |

## 6. SFT (B04) and best-of-N (B05)

- **B04 SFT:** validated samples come from best-of-N on the **training** split (verified by the
  training evaluators). LoRA SFT runs 1–2 epochs (TRL `SFTTrainer`), with the same LoRA config;
  about 1–2 GPU-h.
- **B05 best-of-N:** the base model with the B01 prompt generates N ∈ {4, 8, 16} samples; the
  training verifier picks the best valid one. Compute is reported as N × generation + verification.

## 7. Software stack (pinned in RL-P1, installed only on AWS)

- Packages: `transformers`, `trl`, `peft`, `vllm`, `accelerate`, `bitsandbytes` (QLoRA path
  only), `datasets`, `rank_bm25`, `sentence-transformers`.
- Image: Deep Learning AMI (PyTorch, Ubuntu 24.04 line, as in Paper 2's preflight).
- Versions are chosen together, because TRL's supported vLLM range changes.
- A new `rl-train` extra keeps them out of CI.
