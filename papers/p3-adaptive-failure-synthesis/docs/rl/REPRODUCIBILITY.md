# Paper 3 (RL direction) — Reproducibility

## What is pinned

| Item | Pin | Where recorded |
|---|---|---|
| Code | git commit (the launch script uploads `git archive HEAD`; uncommitted changes are never deployed) | S3 key `code/<sha>.tar.gz`, run config |
| Base model | Hugging Face commit (`model.revision`, 40-character SHA) | `configs/rl/*.yaml`, `configs/rl/common.yaml` |
| Retriever models | Hugging Face commits | `configs/rl/common.yaml` |
| GPU software stack | exact versions | `training/requirements-rl-train.txt` |
| AMI | `ami-0bbbc42928d33e71c` (name and date recorded) | `infra/aws.env` |
| Bedrock invocation | `bedrock-runtime` commit `29c0ab6` | `pyproject.toml` (`bedrock` extra), requirements |
| Bedrock model IDs, prices | IDs per call in the raw logs; price snapshot | `configs/bedrock_prices_us-east-1_2026-12-06.json` |
| Data | sha256 of every input and output file | `data/rl/manifest.json`, `data/p2/manifest.json` |
| Seeds | `seed` in run configs (2026, 2027, 2028 for confirmatory runs) | configs |
| Prompts | `llm_ops_v1` / `llm_ops_v2` constants; optimised B01 prompts saved as JSON | code, run outputs |

## Known sources of non-reproducibility (recorded, not hidden)

- **Bedrock outputs are not deterministic at temperature 0** (P1 finding). Judge verdicts change
  on 1–5% of items between identical requests. Verdicts are cached per run, and the cache file
  is part of the run outputs, so a run's rewards can be audited exactly.
- **vLLM sampling** is seeded, but GPU kernels can differ across driver / hardware versions.
- **Version-less Bedrock model IDs** (`deepseek.v3.2`) may change behind the ID; dates are logged.

## Re-running offline parts ($0)

```bash
make setup && make test                     # 283 tests incl. reward invariants and AWS dry-run safety
cd papers/p3-adaptive-failure-synthesis
../../.venv/bin/python scripts/rl_data.py build          # rebuilds data/rl/ (compare manifest sha256)
../../.venv/bin/python scripts/rl_reliability.py         # reports/rl_p1/reliability.json
# optional local-model study (CPU; separate venv with sentence-transformers==6.3.0 and `-e ../..`):
<venv>/bin/python scripts/rl_reliability.py --local-models
python ../../infra/aws/preflight_gpu.py --env infra/aws.env   # read-only AWS checks
bash ../../infra/aws/setup_account.sh --env infra/aws.env     # dry-run: prints what would be created
```

## Re-running paid parts

These need the author's approval each time; see [RUNBOOK_RL_P2.md](RUNBOOK_RL_P2.md).
Every run writes:
- `config.json`;
- `cost_ledger.jsonl`;
- `rollouts.jsonl` (every completion with reward components and verification);
- `verdict_cache.jsonl`;
- checkpoints and TensorBoard logs.

All of it is synced to `s3://<bucket>/p3rl/runs/<run_id>/`.
