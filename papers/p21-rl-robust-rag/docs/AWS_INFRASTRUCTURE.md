# Paper 2 (formerly Paper 2.1) — AWS infrastructure (GPU work runs on AWS only)

Status (2026-12-06): **read-only preflight run; nothing launched; no quota requested.** Every
launch, quota request and paid resource needs the author's explicit approval. Infrastructure
scripts beyond the preflight are written only after approval (AWS CLI + shell, no Terraform /
Kubernetes / ECS / distributed training).

## 1. Policy

- All GPU workloads run on EC2: capability screening, GRPO smoke tests, rollout generation, SFT
  and GRPO training, inference of trained models, GPU evaluation, ablations and baselines.
- The author's local RTX 3090 machines are **not used, accessed or modified**. The local
  `CHAT_BASE_URL` endpoint in the repo `.env` is not used by Paper 2.1.
- CPU work (fundamentals, development, tests, statistics) runs locally.

## 2. Authentication strategy

| Item | Setting |
|---|---|
| Role | existing IAM role **`ResearchAdmin`** (AdministratorAccess, 12 h max session, no permissions boundary) in the author's personal research account (ID ends in 6513) |
| CLI profile | **`research-admin`**: `role_arn = …:role/ResearchAdmin`, `source_profile = research-user`, `duration_seconds = 43200`, region us-east-1. The CLI calls AssumeRole automatically and caches the temporary credentials. |
| Source identity | IAM user `research-user` (existing long-term keys in `~/.aws/credentials`; not created or changed by this project) |
| Verified | `aws sts get-caller-identity --profile research-admin` → `assumed-role/ResearchAdmin/research-admin`; `research-user` is in the same account |
| Not done, by policy | no new roles or users, no access keys created, no IAM policy or trust changes, no MFA changes |
| Configurable | profile, region and expected role in [`infra/aws.env`](../infra/aws.env); account ID pinning in `infra/aws.local.env` (git-ignored); command-line overrides `make preflight AWS_PROFILE=… AWS_REGION=…` |
| Secrets in logs / git | the preflight never reads or prints credentials, masks account IDs (`********6513`), and writes its raw output to `infra/preflight-out/` (git-ignored) |

Notes for the author:
- The same account also holds the `quotashift-x1-*` roles of another project, so the account is
  not used only for this research. Tags (`Project=ragfailbench-p21`) and the budget filter on
  that tag keep costs attributable.
- `ResearchAdmin` is reached without MFA from long-term keys. That is acceptable for read-only
  preflight; before launching resources, consider `mfa_serial` on the `research-admin` profile
  (your decision; nothing was changed).
- If authentication fails, `make preflight` stops and prints the recovery steps: check
  `aws sts get-caller-identity --profile research-user`; re-enter the *existing* keys with
  `aws configure --profile research-user` if needed; test the role with
  `aws sts assume-role --role-arn arn:aws:iam::<ACCOUNT_ID>:role/ResearchAdmin --role-session-name p21-preflight --duration-seconds 43200 --profile research-user`.

## 3. Preflight (`make preflight`, read-only)

Implemented in [`infra/preflight.py`](../infra/preflight.py). Every AWS call passes through one
function that refuses anything except `get-*`, `list-*` and `describe-*` operations.

| Check | API |
|---|---|
| Identity, role, optional account pin | `sts get-caller-identity` |
| On-Demand G/VT vCPU quota (`L-DB2E81BA`), Spot G/VT quota (`L-3819A6DF`), AWS defaults, pending requests | `service-quotas get-service-quota`, `get-aws-default-service-quota`, `list-requested-service-quota-change-history-by-quota` |
| Current GPU usage and remaining quota | `ec2 describe-instances` (G/VT, pending/running), `describe-spot-instance-requests` |
| g6e.xlarge / g6e.2xlarge offerings and specs | `ec2 describe-instance-type-offerings`, `describe-instance-types` |
| Deep Learning AMIs | `ssm get-parameters-by-path` (public DLAMI parameters), `ssm get-parameters`, `ec2 describe-images` |
| On-demand and spot prices | `pricing get-products` (AWS Price List API), `ec2 describe-spot-price-history` |
| Cost estimate | computed from the prices and the GPU-hour ranges in `aws.env` |

If a quota is short it writes `infra/preflight-out/quota_request.md` with the exact
`request-service-quota-increase` commands, **without running them**.

### Results, 2026-12-06 16:01 UTC

| Item | Result |
|---|---|
| Identity | `arn:aws:sts::********6513:assumed-role/ResearchAdmin/research-admin`: role matches; account pin not yet configured |
| Running On-Demand G and VT instances (L-DB2E81BA) | **4 vCPU** (AWS default 0), 0 used, 4 free, no pending requests |
| All G and VT Spot Instance Requests (L-3819A6DF) | **0 vCPU** (default 0) |
| Running GPU instances / open spot requests | none / none |
| g6e.xlarge | 4 vCPU, 32 GiB, 1× NVIDIA L40S (44.7 GiB reported = 48 GB), 250 GB local NVMe, AZs us-east-1a–d, **fits the current quota** |
| g6e.2xlarge | 8 vCPU, 64 GiB, 1× L40S, 450 GB local NVMe, AZs us-east-1a–d, **needs 8 vCPU of quota** |
| On-demand price (Price List API) | g6e.xlarge **$1.8610/h**; g6e.2xlarge **$2.2421/h** (third-party figures from P0 confirmed) |
| Spot price (now) | g6e.xlarge $1.59–1.80/h (median $1.71, **8% below on-demand**); g6e.2xlarge $2.16/h (**4% below**) |
| Newest DLAMIs (OSS NVIDIA driver, PyTorch) | PyTorch 2.14 / Ubuntu 26.04 (`ami-0bbbc42928d33e71c`, 2026-11-29), 2.13 / 26.04, 2.12 / 24.04 (`ami-07529b450b39e7ce2`), 2.11 / 24.04; all deprecate in 2028 |

Verdict:
- **g6e.xlarge on-demand can be launched today** without any quota change.
- The g6e.2xlarge fallback needs the on-demand quota raised to 8 vCPU.
- **Spot is not worth pursuing now**: the quota is 0 and current spot prices are only 4–8% below
  on-demand, too little to justify interruption handling.
- AMI choice is deferred to P2. Pick the newest DLAMI whose PyTorch version is supported by the
  pinned vLLM and TRL versions; Ubuntu 24.04 (PyTorch 2.11/2.12) is the conservative choice if
  26.04 support is uncertain.

### Prepared quota request (NOT submitted)

```bash
# Running On-Demand G and VT instances: 4 -> 8 vCPU (allows the g6e.2xlarge fallback)
aws service-quotas request-service-quota-increase --service-code ec2 \
    --quota-code L-DB2E81BA --desired-value 8 --profile research-admin --region us-east-1

# All G and VT Spot Instance Requests: 0 -> 8 vCPU (optional; spot saves only 4-8% today)
aws service-quotas request-service-quota-increase --service-code ec2 \
    --quota-code L-3819A6DF --desired-value 8 --profile research-admin --region us-east-1
```

Recommendation: submit only the on-demand request, and only if the fallback instance is wanted
before P2 measures whether 4 vCPU / 32 GiB is enough. Skip the spot request unless spot prices
fall.

## 4. Proposed configuration

| Item | Proposal |
|---|---|
| Region | us-east-1 (g6e offered in 4 AZs) |
| Instance | **g6e.xlarge** on-demand; fallback **g6e.2xlarge** if vLLM plus data loading is CPU- or RAM-bound |
| AMI | AWS Deep Learning AMI, OSS NVIDIA driver, PyTorch, Ubuntu 24.04 or 26.04 (chosen in P2); AMI ID recorded per run |
| Storage | 150 GB gp3 root (encrypted); local NVMe (250 GB) as scratch for model and pip caches |
| Artifacts | S3 bucket `ragfailbench-p21-<account>-use1`: versioning on, SSE-S3, public access blocked, non-current versions expire after 30 days |
| Access | **SSM Session Manager only**: no inbound security-group rules, no SSH keys, IMDSv2 required |
| Instance role | `AmazonSSMManagedInstanceCore`, CloudWatch agent, read/write to the one bucket, read of two SSM parameters (Bedrock gateway URL / key). This is a new *instance* role with narrow permissions, needed to launch anything; it requires approval and is distinct from the admin role. |
| Monitoring | CloudWatch agent (CPU, memory, disk, `nvidia_smi` GPU utilisation and memory); TensorBoard logs synced to S3 and viewed through SSM port forwarding |
| Secrets | Bedrock gateway URL and key in SSM Parameter Store SecureString; never in AMIs, user data, logs or git |

## 5. Cost controls

1. **Budget alerts**: AWS Budgets monthly cost budget filtered by `Project=ragfailbench-p21`,
   e-mail alerts at 50% / 80% / 100% actual and 100% forecast; optional budget action that stops
   tagged instances at 100%.
2. **Maximum training duration**: every job runs through `run_job.sh`: `timeout <MAX_HOURS>`,
   then sync checkpoints and logs to S3, then shut down, whatever the exit status. User data also
   schedules `shutdown -h +<MAX_MINUTES>` at boot as a dead-man switch.
3. **Automatic shutdown**: `InstanceInitiatedShutdownBehavior=stop` (keeps the EBS volume).
   CloudWatch alarm: GPU utilisation < 5% and CPU < 10% for 30 minutes → EC2 stop action.
4. **Checkpoint persistence**: LoRA adapter, optimizer and trainer state saved every N steps and
   synced to S3; resume tested in P2.
5. **Resource cleanup**: all resources tagged `Project`, `Owner`, `Phase`, `RunId`;
   `cleanup.sh` lists everything with the project tag and deletes only after confirmation;
   `status.sh` lists running resources.
6. **GPU utilisation and cost reporting**: every run records instance type, AMI, wall time,
   GPU-hours, mean / peak GPU utilisation and memory, and estimated cost; totals go into the
   ledger below. Month-to-date cost comes from Cost Explorer filtered by the project tag (needs
   the tag activated as a cost allocation tag).

## 6. Planned scripts (`infra/`)

| Script | Purpose | Creates resources? | Status |
|---|---|---|---|
| `aws.env` | profile, region, expected role, instance types, quota codes, cost model | no | ✅ |
| `preflight.py` (`make preflight`) | read-only checks and cost estimate | no | ✅ |
| `setup_account.sh` | bucket, instance role / profile, SSM parameters, budget, alarms | **yes** (approval) | not written |
| `launch.sh` | on-demand launch with tags, IMDSv2, encrypted gp3, user data (dead-man switch, CloudWatch agent) | **yes** (approval) | not written |
| `bootstrap.sh` | on the instance: clone the repo at a commit, create the venv, install the pinned GPU stack, verify `nvidia-smi` and BF16 | no | not written |
| `run_job.sh` | timeout + S3 sync + shutdown wrapper | no | not written |
| `stop.sh` / `cleanup.sh` / `status.sh` | stop, tagged teardown with confirmation, inventory | stop / delete (confirmation) | not written |

Software stack, pinned in P2 in `training/requirements-gpu.lock`: PyTorch (matching the AMI's
CUDA), transformers, TRL (GRPOTrainer), PEFT, accelerate, datasets, vLLM (rollouts and serving),
TensorBoard. Trained models are evaluated on the instance: vLLM serves base model + LoRA on
localhost, and the unchanged `ragfailbench evaluate` calls it, with the judge on the Bedrock
gateway (requires the P3 separate-judge-endpoint change).

## 7. Cost estimate, P2–P5 (AWS only; prices verified 2026-12-06)

GPU-hours by phase. Assumptions, to be replaced by P2 measurements: about 25 s per GRPO step
(8 prompts × 4 generations, ≈ 2.6k-token prompts) on one L40S, 500–700 steps per full GRPO run,
SFT ≈ 1–2 h per run, and evaluation ≈ 30–45 min per model with vLLM.

| Phase | GPU work | GPU-hours |
|---|---|---|
| P2 | environment bring-up and version pinning (4–6), GRPO smoke + mechanics verification (3–6), memory / throughput profiling (2–3) | 9–15 |
| P3 | capability screening on dev for 1.5B (and 3B / 7B fallback candidates) (3–5), rollout sanity on RAG prompts (2–3) | 5–8 |
| P4 | reward variants R0–R4 short GRPO runs (≈ 10), fixed-strategy and dev evaluations (3–5), reruns after fixes (4–10) | 15–25 |
| P5 | B01/B02 inference (2–3), B03 SFT × 3 seeds (3–6), B04 + B05 GRPO × 3 seeds (18–30), reward-sensitivity ablation 2 variants × 3 seeds (18–30), evaluation of ≈ 14 models (7–10) | 48–79 |
| **Total incl. 15% idle / setup overhead** | | **≈ 90–145** |

| Cost item | Low | High | Notes |
|---|---|---|---|
| EC2 g6e.xlarge on-demand at $1.861/h | $167 | $270 | all on g6e.2xlarge ($2.242/h): $202–325 |
| EBS gp3 150 GB at ≈ $0.08/GB-month, 3–4 months | $36 | $48 | billed while stopped; delete at the end |
| S3 and CloudWatch | $8 | $23 | |
| Bedrock: P3 data generation (QA generator + validation judge) | $30 | $60 | same gateway as Paper 2.0 |
| Bedrock: judge for dev agreement (P4) and final evaluations (P5, ≈ 14 models × ≈ 20k items) | $70 | $150 | judge called only for non-abstained answers; check current Bedrock token prices before P5 |
| **Total (g6e.xlarge, on-demand)** | **≈ $311** | **≈ $551** | `make preflight` computes the same figures |
| Total if everything runs on g6e.2xlarge | ≈ $346 | ≈ $606 | |

Spot instances are not assumed: at today's prices they would save about $8–13 over the whole
project (preflight: $303–538 with 60% of hours on spot).

Proposed budget: **$600 project cap**; monthly AWS Budgets alerts at $150 / $250 / $350; a
per-phase ceiling approved before each phase (P2: $40; P3: $80 including Bedrock).

## 8. Cost ledger (filled in as phases run)

| Date | Phase | Run | Instance | GPU-h | Est. cost | Notes |
|---|---|---|---|---|---|---|
| 2026-12-06 | — | preflight | — | 0 | $0 | read-only API calls only |

## 9. Pre-deployment checklist (each step needs approval)

1. ✅ Read-only `make preflight`: identity, quotas, offerings, AMIs, prices.
2. ⏸ Quota request: on-demand G/VT 4 → 8 vCPU (only if the fallback is wanted); spot not recommended now.
3. ⏸ Optional: set `EXPECTED_ACCOUNT_ID` in `infra/aws.local.env` so preflight pins the account.
4. ⏸ `setup_account.sh`: bucket, instance role, parameters, budget and alarms; verify that alerts arrive.
5. ⏸ First launch for P2 with MAX_HOURS = 4; verify SSM access, GPU, BF16, auto-shutdown and S3
   sync, then stop or terminate and record the ledger entry.
