# Paper 3 / RL-P2 — GPU pilot runbook (do not execute before approval)

The phase cap is **$30 incremental** (ledger phase `RL-P2`), on top of the $1.41 already spent.
Every command below is dry-run unless `--execute --approved RL-P2` is given.

## 0. Before approval (free)

```bash
cd papers/p3-adaptive-failure-synthesis
python ../../infra/aws/preflight_gpu.py --env infra/aws.env          # quota, price, AMI, nothing running
bash ../../infra/aws/setup_account.sh --env infra/aws.env              # review the printed policy / commands
bash ../../infra/aws/launch.sh --env infra/aws.env --config configs/rl/pilot_debug_1p5b.yaml --max-hours 2
```

The author also:
- puts `NOTIFY_EMAIL=<address>` in `infra/aws.local.env` (git-ignored);
- activates the `user:Project` cost-allocation tag in Billing.

## 1. After approval: one-time resources

```bash
bash ../../infra/aws/setup_account.sh --env infra/aws.env --execute --approved RL-P2
python ../../infra/aws/preflight_gpu.py --env infra/aws.env          # role / profile / bucket now exist
```

The private `bedrock-runtime` package cannot be fetched from GitHub on EC2, which has no
credentials. `launch.sh` builds the pinned wheel (commit `29c0ab6`) locally with the author's git
credentials and uploads it next to the code bundle; the instance installs it from S3.

## 2. Debug run (Qwen2.5-1.5B, ≤ 2 h)

```bash
bash ../../infra/aws/launch.sh --env infra/aws.env --config configs/rl/pilot_debug_1p5b.yaml --max-hours 2 \
     --execute --approved RL-P2
aws ssm start-session --target <instance-id> --profile research-admin --region us-east-1   # watch /var/log/rfb-job.log
```

Checks:
- the job starts and the reward log fills (`rollouts.jsonl`);
- statuses include valid / invalid / format_invalid;
- the masked share is 0;
- checkpoints appear in S3 every 10 steps;
- the instance terminates itself at the end.

## 3. 7B profiling + pilot (≤ 3 h)

1. **Memory profile:** G ∈ {4, 8} × completion ∈ {256, 384}, 3 steps each; record
   `torch.cuda.max_memory_allocated` and step time.
2. **`pilot_7b.yaml`:** 30 steps.
3. **Kill / resume:** at step 15, stop the process, rerun with `--resume`, check that the step
   counter and LR schedule continue.
4. **Semantic-leak test:** run the 3 cases in `data/rl/adversarial_semantic_leaks.json` through
   the judges; expect rejection.
5. **Sanity generation:** B00 on dev with `generate_eval.py` (N = 1).

## 4. Stop conditions (automatic)

- phase spend + next 5 minutes ≥ $29 (GPU-hours guard + Bedrock ledger);
- `max_hours` reached;
- mask rate > 5% (skip step) or > 20% over 50 steps (stop); masked vs. kept SMD > 0.25;
- the dead-man switch (`shutdown -h +MAX`) and the idle alarm (CPU < 5% for 30 min).

## 5. Teardown and report

```bash
bash ../../infra/aws/teardown.sh --env infra/aws.env --execute --approved RL-P2
python ../../infra/aws/preflight_gpu.py --env infra/aws.env       # project_instances must be []
aws s3 sync s3://<bucket>/p3rl/runs/ runs/                        # pull results
```

**Pilot report:**
- peak memory and step time vs. the estimate;
- reward curve, and validity rate by status;
- held-out-judge invalidity on dev;
- resume result;
- actual cost from the ledger and, after about 24 h, Cost Explorer;
- issues.
