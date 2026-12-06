# Paper 2.1 — AWS infrastructure (GPU work runs on AWS only)

Status: **proposal; nothing launched, no quota requested.** Every launch, quota request and
paid resource needs the author's explicit approval. Scripts are written only after this design is
approved (AWS CLI + shell, no Terraform / Kubernetes / ECS / distributed training).

## 1. Policy

- All GPU workloads run on EC2: capability screening, GRPO smoke tests, rollout generation, SFT
  and GRPO training, inference of trained models, GPU evaluation, ablations and baselines.
- The author's local RTX 3090 machines are **not used, accessed or modified**. The local
  `CHAT_BASE_URL` endpoint in `.env` is not used by Paper 2.1.
- CPU work (fundamentals, development, tests, statistics) runs locally.

## 2. Proposed configuration

| Item | Proposal | To verify before deployment |
|---|---|---|
| Region | us-east-1 | g6e offered in at least two AZs (`describe-instance-type-offerings`) |
| Instance | **g6e.xlarge**: 1× NVIDIA L40S 48 GB, 4 vCPU, 32 GiB RAM | specs and local NVMe size (`describe-instance-types`) |
| Fallback | **g6e.2xlarge**: same GPU, 8 vCPU, 64 GiB RAM | use if vLLM + training data loading is CPU- or RAM-bound on 4 vCPU / 32 GiB |
| Price (third-party trackers, Dec 2026) | g6e.xlarge ≈ **$1.861/h** on-demand, spot observed ≈ $0.87/h · g6e.2xlarge ≈ **$2.242/h** on-demand, spot observed $0.82–2.05/h | official AWS price list; spot history (`describe-spot-price-history`) |
| GPU features | Ada Lovelace (sm_89): BF16 supported, 48 GB enough for 1.5B–7B LoRA GRPO with a colocated vLLM | driver / CUDA version in the AMI vs. pinned PyTorch, vLLM, TRL |
| AMI | AWS Deep Learning AMI, GPU PyTorch, Ubuntu 22.04 (OSS NVIDIA driver) | current AMI ID from the SSM public parameter; AMI ID recorded per run |
| Storage | 150 GB gp3 root (encrypted); instance-store NVMe (if present) as scratch for model cache | size enough for 3 base models + caches + checkpoints |
| Artifacts | S3 bucket `ragfailbench-p21-<account>-use1`: versioning on, SSE-S3, block public access, lifecycle: expire non-current versions after 30 days | — |
| Access | **SSM Session Manager only**: no inbound security-group rules, no SSH keys, IMDSv2 required | SSM agent present in the AMI |
| IAM | instance role: `AmazonSSMManagedInstanceCore`, CloudWatch agent, read/write to the one bucket, read of two SSM parameters (gateway URL / key) | least privilege |
| Monitoring | CloudWatch agent (CPU, memory, disk, `nvidia_smi` GPU utilisation and memory); TensorBoard logs synced to S3, viewed through SSM port forwarding | — |
| Secrets | Bedrock gateway URL and key (for data generation and the evaluation judge) in SSM Parameter Store SecureString; never in AMIs, user data or git | — |

**Quotas (likely blocker):** EC2 counts vCPUs per family. "Running On-Demand G and VT instances"
needs ≥ 4 (g6e.xlarge) or ≥ 8 (fallback); spot uses the separate "All G and VT Spot Instance
Requests" quota. New accounts often have 0. Proposed request, only after approval: 8 vCPU
on-demand and 8 vCPU spot in us-east-1. Approval can take hours to days.

## 3. Cost controls

1. **Budget alerts**: AWS Budgets monthly cost budget for the project tag, alerts by e-mail at
   50%, 80%, 100% actual and 100% forecast. Optional budget action: stop tagged EC2 instances at
   100%.
2. **Maximum training duration**: every job runs through `run_job.sh`, which wraps the command
   in `timeout <MAX_HOURS>`, then syncs checkpoints and logs to S3, then shuts the instance down,
   whatever the exit status. At boot, user data also schedules `shutdown -h +<MAX_MINUTES>` as a
   dead-man switch.
3. **Automatic shutdown**: `InstanceInitiatedShutdownBehavior=stop` for on-demand (keeps the
   EBS volume); spot instances use one-time requests with interruption behaviour `stop` where
   supported, else `terminate` with resume from S3. CloudWatch alarm: GPU utilisation < 5% and
   CPU < 10% for 30 minutes → EC2 stop action.
4. **Checkpoint persistence**: LoRA adapter, optimizer and trainer state saved every N steps and
   synced to S3; resume tested in P2; spot interruption notice (2 min) triggers a final sync.
5. **Resource cleanup**: all resources tagged `Project=ragfailbench-p21`, `Owner`, `Phase`,
   `RunId`. `cleanup.sh` lists everything with the tag and deletes only after confirmation
   (instances, volumes, snapshots, alarms); `status.sh` lists running resources.
6. **GPU utilisation and cost reporting**: each run records instance type, AMI, wall time,
   GPU-hours, mean / peak GPU utilisation and memory, price assumption and estimated cost into its
   run metadata; totals go into the ledger below. Month-to-date cost from Cost Explorer filtered
   by the project tag (requires activating it as a cost allocation tag).

## 4. Planned scripts (`infra/`, written after approval)

| Script | Purpose | Creates resources? |
|---|---|---|
| `config.env` | region, instance types, bucket, tags, MAX_HOURS | no |
| `preflight.sh` | read-only checks: caller identity, quotas, offerings per AZ, current AMI ID, spot price history | no |
| `setup_account.sh` | bucket, IAM role / instance profile, SSM parameters, budget, alarms | **yes** (approval) |
| `launch.sh` | on-demand or spot launch with tags, IMDSv2, encrypted gp3, user data (dead-man switch, CloudWatch agent) | **yes** (approval) |
| `bootstrap.sh` | on the instance: clone repo at a commit, create venv, install pinned GPU stack, verify `nvidia-smi` and BF16 | no |
| `run_job.sh` | timeout + S3 sync + shutdown wrapper | no |
| `stop.sh` / `cleanup.sh` / `status.sh` | stop, tagged teardown with confirmation, inventory | stop / delete (confirmation) |

Software stack (pinned in P2, recorded in `training/requirements-gpu.lock`): PyTorch (CUDA 12.x
build matching the AMI driver), transformers, TRL (GRPOTrainer), PEFT, accelerate, datasets,
vLLM (rollouts and evaluation serving), TensorBoard.

Evaluation of trained models runs on the instance: vLLM serves base + LoRA adapter on
localhost, and the unchanged `ragfailbench evaluate` calls it, with the judge on the Bedrock
gateway (needs the P3 separate-judge-endpoint change).

## 5. Cost estimate, P2–P5 (AWS only)

Assumptions, to be replaced by P2 measurements: about 25 s per GRPO step (8 prompts × 4
generations, ≈ 2.6k-token prompts) on one L40S; 500–700 steps per full GRPO run; SFT ≈ 1–2 h per
run; evaluation ≈ 30–45 min per model for dev + test-ID + frozen benchmark with vLLM.

| Phase | GPU work | GPU-hours |
|---|---|---|
| P2 | environment bring-up and version pinning (4–6), GRPO smoke + mechanics verification (3–6), memory / throughput profiling (2–3) | 9–15 |
| P3 | capability screening on dev for 1.5B (and 3B / 7B fallback candidates) (3–5), rollout sanity on RAG prompts (2–3) | 5–8 |
| P4 | reward variants R0–R4 short GRPO runs (≈ 10), fixed-strategy and dev evaluations (3–5), reruns after fixes (4–10) | 15–25 |
| P5 | B01/B02 inference (2–3), B03 SFT × 3 seeds (3–6), B04 + B05 GRPO × 3 seeds (18–30), reward-sensitivity ablation 2 variants × 3 seeds (18–30), evaluation of ≈ 14 models (7–10) | 48–79 |
| **Subtotal** | | **77–127** |
| + 15% idle / setup overhead | | **≈ 90–145** |

| Cost item | Low | High | Notes |
|---|---|---|---|
| EC2 g6e.xlarge on-demand at $1.861/h | $167 | $270 | all on fallback g6e.2xlarge instead: $202–325 |
| Spot for P4–P5 training (≈ 60% of hours at ≈ $0.9/h) | −$50 | −$85 | optional saving; needs spot quota and tested resume |
| EBS gp3 150 GB at ≈ $0.08/GB-month, 3–4 months | $36 | $48 | billed while stopped; delete at the end |
| S3 (≈ 50 GB, versioned) | $3 | $8 | |
| CloudWatch (agent metrics, alarms, logs) | $5 | $15 | |
| Bedrock: P3 data generation (QA generator + validation judge) | $30 | $60 | same gateway as Paper 2.0 |
| Bedrock: judge for dev agreement (P4) and final evaluations (P5, ≈ 14 models × ≈ 20k items) | $70 | $150 | judge called only for non-abstained answers; verify current Bedrock token prices |
| **Total, on-demand** | **≈ $310** | **≈ $550** | |
| **Total, with spot for training** | **≈ $260** | **≈ $465** | |

Compared with the P0 estimate ($150–300): P2 and P3 GPU work moved from the local 3090 to AWS,
and judge calls are now counted at full P5 evaluation scale.

Proposed budget: **$600 project cap**, monthly AWS Budgets alerts at $150 / $250 / $350, and a
per-phase ceiling approved before each phase (P2: $40, P3: $80 including Bedrock).

## 6. Cost ledger (filled in as phases run)

| Date | Phase | Run | Instance | GPU-h | Est. cost | Notes |
|---|---|---|---|---|---|---|
| — | — | — | — | 0 | $0 | nothing launched |

## 7. Pre-deployment checklist (each step needs approval)

1. Read-only `preflight.sh`: identity, quotas, g6e offerings per AZ, AMI ID, spot price history.
2. Quota requests (if needed): 8 vCPU on-demand G/VT, 8 vCPU spot G/VT.
3. `setup_account.sh`: bucket, role, parameters, budget and alarms; verify alerts arrive.
4. First launch for P2 with MAX_HOURS = 4; verify SSM access, GPU, BF16, auto-shutdown, S3 sync,
   then terminate or stop and record the ledger entry.
