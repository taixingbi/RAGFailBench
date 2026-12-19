# Paper 3 / RL-P0 — AWS architecture

Based on Paper 2's reviewed design (`papers/p21-rl-robust-rag/docs/AWS_INFRASTRUCTURE.md`).
Nothing here has been created. All resource creation needs approval; existing IAM roles and
credentials are not modified.

## 1. Read-only checks (2026-12-06, `research-admin` profile, us-east-1)

| Check | Result |
|---|---|
| Identity | assumed role `ResearchAdmin` (account ID masked) |
| On-demand G/VT vCPU quota (`L-DB2E81BA`) | **4** (one xlarge instance at a time) |
| Spot G/VT quota (`L-3819A6DF`) | **0**, so on-demand only |
| Existing instances | one `c7g.medium` (CPU, Graviton) running, tagged `Project=p3-temporal-variability`: another project; uses no GPU quota; left untouched |

GPU instances (Price List API, Linux, shared tenancy; spot = lowest current AZ price, for
reference only):

| Instance | vCPU | RAM | GPU | GPU memory | Local NVMe | On demand $/h | Spot now $/h | AZs | Fits quota |
|---|---|---|---|---|---|---|---|---|---|
| g4dn.xlarge | 4 | 16 GiB | T4 | 16 GB | 125 GB | 0.526 | 0.201 | a b c d f | yes; too small and slow for 7B GRPO |
| g6.xlarge | 4 | 16 GiB | L4 | 22.9 GB | 250 GB | 0.805 | 0.659 | a b c d f | yes |
| g5.xlarge | 4 | 16 GiB | A10G | 22.9 GB | 250 GB | 1.006 | 0.778 | a b c d f | yes |
| **g6e.xlarge** | 4 | 32 GiB | **L40S** | **45.8 GB** | 250 GB | **1.861** | 1.592 | a b c d | **yes** |
| g5.2xlarge / g6.2xlarge / g6e.2xlarge | 8 | 32 / 32 / 64 GiB | — | as above | 450 GB | 1.212 / 0.978 / 2.242 | — | — | no (needs 8 vCPU) |

S3 Standard costs $0.023 / GB-month (first 50 TB).

## 2. Recommendation

**g6e.xlarge** (L40S 48 GB):
- it is the only single-GPU type within the current quota that fits bf16 LoRA + vLLM colocate
  for a 7B model;
- the estimated cost per GRPO step is the lowest of the three, despite the highest hourly price
  ([GRPO_TRAINING_DESIGN.md](GRPO_TRAINING_DESIGN.md) §4);
- its 32 GiB of RAM is comfortable for loading 7B weights (the g5 / g6 xlarge have 16 GiB).

**Fallback:** g5.xlarge with QLoRA. It is about 2× more expensive per step by estimate, but
useful if g6e capacity is unavailable in all 4 AZs.

**No quota request is needed.** Spot would save about 15%, but the quota is 0 and the job would
need interruption handling; not proposed.

## 3. Components

| Component | Design |
|---|---|
| Compute | 1 × g6e.xlarge on demand, DLAMI (PyTorch, Ubuntu 24.04), 200 GB gp3 root (encrypted); models and pip caches on local NVMe |
| Access | SSM Session Manager only; no inbound rules, no SSH keys; IMDSv2 required |
| Instance role (**new**, approval) | `AmazonSSMManagedInstanceCore`; S3 read / write on one bucket prefix; `bedrock:InvokeModel` on the listed judge / evaluator / embedding model ARNs only; CloudWatch Logs / metrics put |
| Storage | S3 bucket `ragfailbench-p3-rl-<account>-use1` (**new**, approval): versioning, SSE-S3, public access blocked, lifecycle expiry of non-current versions after 30 days; prefixes `data/`, `runs/<run_id>/{checkpoints,logs,rollouts}` |
| Verification | Bedrock through the pinned `bedrock-runtime` package (`converse()`), called from the instance using the instance role; budget guard ledger synced to S3 |
| Monitoring | CloudWatch agent (GPU utilisation / memory via `nvidia-smi`), training logs to S3 every checkpoint |
| Tags | `Project=ragfailbench-p3-rl`, `Owner`, `RunId`, `AutoStop=true` |

## 4. Budget monitoring, checkpoint recovery, automatic shutdown, cleanup

1. **Budget:**
   - an AWS Budgets cost budget filtered by the project tag (**new**, approval), with alerts at
     50 / 80 / 100% of the approved phase cap;
   - in-application, the existing `BudgetGuard` covers Bedrock spend;
   - a GPU-hours guard in the job wrapper: `elapsed_hours × price` is checked every 5 minutes
     against the phase cap.
2. **Dead-man switch:**
   - user data schedules `shutdown -h +MAX_MINUTES` at boot;
   - the job wrapper runs under `timeout`;
   - `InstanceInitiatedShutdownBehavior=terminate` for pilot runs (all state is in S3);
   - CloudWatch alarm: GPU utilisation < 5% for 30 minutes → stop.
3. **Checkpoints:**
   - LoRA adapter, optimizer, scheduler, trainer state and RNG every N steps → S3;
   - `resume_from_checkpoint` tested in RL-P2 by killing the job mid-run.
4. **Cleanup** (`teardown.sh`, idempotent):
   - terminate tagged instances, delete orphan EBS volumes;
   - verify no running resources with the project tag remain;
   - keep the S3 bucket until the author approves deletion;
   - print a final cost-ledger summary.
5. **Launch guard:** `launch.sh` refuses to run without an explicit `--approved <phase>` flag
   and a phase cap, and logs the request.

## 5. Bedrock-based vs. local verification in the reward

| Option | Throughput impact | Cost | Reliability | Use |
|---|---|---|---|---|
| **Bedrock judges** (deepseek + gpt-oss) | +4–8 s / step (async, 32 in flight; P2 latency p50 0.9–1.0 s, p95 2.7 s) | ≈ $0.00045 per verified completion → ≈ $0.02–0.03 / step; ≈ $8–15 per 500-step run | calibrated in P2 (gross errors 100%; subtle QA issues weak) | **training semantic gate** |
| Local NLI / QA cross-encoder (e.g. DeBERTa-v3-large MNLI, ~0.4B) on the GPU | +1–3 s / step; ~1–2 GB GPU memory | $0 marginal | not calibrated; weaker on paraphrase | candidate cheap pre-filter; calibrate on the P2 calibration set in RL-P1 (offline, CPU) |
| Local 7–8B judge on the same GPU | +15–40 s / step; does not fit next to vLLM + training on 48 GB | GPU time ≈ $0.01–0.02 / step | uncalibrated; family overlap risk | not recommended |
| Retrieval scoring (BM25 + e5-small) | local, < 1 s / step | $0 | deterministic | training effect E |
| Evaluator (gemma-3-4b on Bedrock) | +2–4 s / step | ≈ $0.00005 / call | — | training effect E |

**Recommendation:**
- Bedrock judges for the semantic gate, which keeps calibrated verifiers and frees GPU memory;
- local retrieval scoring;
- a local NLI pre-filter only if it proves reliable offline.

Estimated Bedrock reward spend is about 15–25% of a run's total cost
([COST_ESTIMATE.md](COST_ESTIMATE.md)).
