#!/usr/bin/env bash
# On-instance job wrapper: ledger in, periodic checkpoint sync, timeout, final sync, shutdown (always).
#   run_job.sh <run_id> <config path relative to the paper folder> <s3 base uri> <max minutes>
set -uo pipefail
RUN_ID="$1"; CONFIG="$2"; S3="$3"; MAX_MIN="$4"
cd papers/p3-adaptive-failure-synthesis
PY=../../.venv-rl/bin/python
OUT="$($PY -c "import yaml,sys; print(yaml.safe_load(open(sys.argv[1]))['io']['output_dir'])" "$CONFIG")"
mkdir -p "$OUT"
finish() { aws s3 sync "$OUT" "$S3/runs/$RUN_ID/" --only-show-errors || true
           aws s3 cp "$OUT/cost_ledger.jsonl" "$S3/ledger/$RUN_ID.jsonl" --only-show-errors || true
           shutdown -h now; }
trap finish EXIT
# prior spend counts toward the caps: the central ledger becomes the run ledger's starting point
aws s3 cp "$S3/ledger/cost_ledger.jsonl" "$OUT/cost_ledger.jsonl" --only-show-errors
( while sleep 600; do aws s3 sync "$OUT" "$S3/runs/$RUN_ID/" --only-show-errors; done ) &
SYNC_PID=$!
timeout --signal=TERM --kill-after=120 "$(( (MAX_MIN - 10) * 60 ))" "$PY" -m training.grpo_train --config "$CONFIG" --resume
echo "training exit status $?"
kill "$SYNC_PID" 2>/dev/null || true
