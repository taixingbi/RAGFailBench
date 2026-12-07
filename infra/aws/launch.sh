#!/usr/bin/env bash
# Launch ONE on-demand GPU instance for an approved phase, with a dead-man switch and an idle alarm.
#   infra/aws/launch.sh --env <paper>/infra/aws.env --config <run config> [--max-hours N]             # dry-run
#   infra/aws/launch.sh --env ... --config ... --execute --approved RL-P2                             # launches
HERE="$(cd "$(dirname "$0")" && pwd)"; source "$HERE/lib.sh"; parse_common_args "$@"
CONFIG=""; HOURS="$MAX_HOURS"; MODE="job"; WORKTREE=0; AZ=""
set -- "${EXTRA_ARGS[@]+"${EXTRA_ARGS[@]}"}"
while [[ $# -gt 0 ]]; do case "$1" in --config) CONFIG="$2"; shift 2;; --max-hours) HOURS="$2"; shift 2;; --mode) MODE="$2"; shift 2;; --working-tree) WORKTREE=1; shift;; --az) AZ="$2"; shift 2;; *) echo "unknown $1" >&2; exit 2;; esac; done
[[ -n "$CONFIG" ]] || { echo "--config required" >&2; exit 2; }
[[ "$MODE" == "job" || "$MODE" == "setup" ]] || { echo "--mode must be job or setup" >&2; exit 2; }
python3 - "$HOURS" "$MAX_HOURS" <<'PY' || { echo "--max-hours must be in (0, MAX_HOURS]" >&2; exit 2; }
import sys; h, m = float(sys.argv[1]), float(sys.argv[2]); sys.exit(0 if 0 < h <= m else 1)
PY
ACCOUNT="$(account_id)"; BUCKET_NAME="${BUCKET/<account>/$ACCOUNT}"; RUN_ID="$(basename "$CONFIG" .yaml)-$(date -u +%Y%m%dT%H%M%SZ)"
MAX_MINUTES="$(python3 -c "print(int(float('$HOURS')*60))")"

# Refuse if an instance of this project is already pending / running (one GPU at a time; quota 4 vCPU).
if [[ $EXECUTE -eq 1 ]]; then
  N="$(ro ec2 describe-instances --filters "Name=tag:Project,Values=$PROJECT" "Name=instance-state-name,Values=pending,running,stopping,stopped" --query 'length(Reservations[].Instances[])' --output text)"
  [[ "$N" == "0" ]] || { echo "refusing: $N instance(s) of $PROJECT exist; run teardown.sh first" >&2; exit 5; }
fi

# Code bundle: only BUNDLE_PATHS. Default = committed HEAD; --working-tree = current files (tracked + untracked,
# not ignored), identified by HEAD + content hash so the deployed code stays traceable.
ROOT_DIR="$(cd "$HERE/../.." && pwd)"; TMP="$(mktemp -d)"; read -r -a PATHS <<< "$BUNDLE_PATHS"
if [[ $WORKTREE -eq 1 ]]; then
  (cd "$ROOT_DIR" && git ls-files -co --exclude-standard -- "${PATHS[@]}" | LC_ALL=C sort > "$TMP/files.txt" \
     && tar czf "$TMP/code.tar.gz" -T "$TMP/files.txt")
  SHA="$(git -C "$ROOT_DIR" rev-parse --short HEAD)-wt$(cd "$ROOT_DIR" && xargs cat < "$TMP/files.txt" | shasum | cut -c1-8)"
else
  SHA="$(git -C "$ROOT_DIR" rev-parse --short HEAD)"
  # A HEAD bundle can only hold committed paths. Missing ones: warn in dry-run, refuse to launch.
  KEEP=(); MISSING=()
  for p in "${PATHS[@]}"; do
    if git -C "$ROOT_DIR" cat-file -e "HEAD:$p" 2>/dev/null; then KEEP+=("$p"); else MISSING+=("$p"); fi
  done
  if [[ ${#MISSING[@]} -gt 0 ]]; then
    echo "# WARNING: not in HEAD (commit them or use --working-tree): ${MISSING[*]}" >&2
    [[ $EXECUTE -eq 1 ]] && { echo "refusing: the HEAD bundle would miss BUNDLE_PATHS entries" >&2; exit 6; }
  fi
  git -C "$ROOT_DIR" archive --format=tar.gz -o "$TMP/code.tar.gz" HEAD -- "${KEEP[@]}"
fi
echo "# code bundle $SHA: $(du -h "$TMP/code.tar.gz" | cut -f1)"
mut s3 cp "$TMP/code.tar.gz" "s3://$BUCKET_NAME/$S3_PREFIX/code/$SHA.tar.gz"
# Private dependency: build the pinned bedrock-runtime wheel here (local git credentials) and ship it.
BR_PIN="bedrock-runtime @ git+https://github.com/taixingbi/bedrock-runtime.git@29c0ab65d566313bda2d90e58c4f49285a778174"
if [[ $EXECUTE -eq 1 ]]; then
  uvx --from pip pip wheel --quiet --no-deps --wheel-dir "$TMP/wheels" "$BR_PIN"
else
  echo "DRY-RUN: uvx --from pip pip wheel --no-deps --wheel-dir $TMP/wheels '$BR_PIN'"
fi
mut s3 cp "$TMP/wheels/" "s3://$BUCKET_NAME/$S3_PREFIX/code/wheels/$SHA/" --recursive
mut s3 cp "$HERE/../../papers/p3-adaptive-failure-synthesis/data/cost_ledger.jsonl" "s3://$BUCKET_NAME/$S3_PREFIX/ledger/cost_ledger.jsonl"

sed -e "s|@MAX_MINUTES@|$MAX_MINUTES|g" -e "s|@BUCKET@|$BUCKET_NAME|g" -e "s|@PREFIX@|$S3_PREFIX|g" \
    -e "s|@CODE_SHA@|$SHA|g" -e "s|@CONFIG@|$CONFIG|g" -e "s|@RUN_ID@|$RUN_ID|g" -e "s|@REGION@|$AWS_REGION|g" -e "s|@RUN_MODE@|$MODE|g" \
    "$HERE/user_data.sh.tmpl" > "$TMP/user_data.sh"
echo "# user data: $TMP/user_data.sh (dead-man switch: shutdown after $MAX_MINUTES min)"

SG_ID="<sg-${PROJECT}-noinbound>"
[[ $EXECUTE -eq 1 ]] && SG_ID="$(ro ec2 describe-security-groups --filters "Name=group-name,Values=${PROJECT}-noinbound" --query 'SecurityGroups[0].GroupId' --output text)"
SUBNET_ARGS=()
if [[ -n "$AZ" ]]; then          # default-VPC subnet in the requested AZ (capacity can differ per AZ)
  SUBNET="<subnet-$AZ>"
  [[ $EXECUTE -eq 1 ]] && SUBNET="$(ro ec2 describe-subnets --filters "Name=availability-zone,Values=$AZ" "Name=default-for-az,Values=true" --query 'Subnets[0].SubnetId' --output text)"
  SUBNET_ARGS=(--subnet-id "$SUBNET")
fi
INSTANCE_ID="$(mut ec2 run-instances --image-id "$AMI_ID" "${SUBNET_ARGS[@]+"${SUBNET_ARGS[@]}"}" --instance-type "$INSTANCE_TYPE" --count 1 \
    --iam-instance-profile "Name=$INSTANCE_PROFILE" --security-group-ids "$SG_ID" \
    --metadata-options "HttpTokens=required,HttpEndpoint=enabled" \
    --instance-initiated-shutdown-behavior terminate \
    --block-device-mappings "DeviceName=/dev/sda1,Ebs={VolumeSize=$ROOT_VOLUME_GB,VolumeType=gp3,Encrypted=true,DeleteOnTermination=true}" \
    --tag-specifications "$(tag_spec instance)" "$(tag_spec volume)" \
    --user-data "file://$TMP/user_data.sh" --query 'Instances[0].InstanceId' --output text)"
if [[ $EXECUTE -eq 1 ]]; then echo "launched $INSTANCE_ID ($RUN_ID)"; else echo "$INSTANCE_ID"; INSTANCE_ID="<instance-id>"; fi

# Idle alarm: CPU < 5 % for IDLE_ALARM_MINUTES -> terminate (all state is in S3).
mut cloudwatch put-metric-alarm --alarm-name "${PROJECT}-idle-$INSTANCE_ID" --namespace AWS/EC2 --metric-name CPUUtilization \
    --dimensions "Name=InstanceId,Value=$INSTANCE_ID" --statistic Average --period 300 \
    --evaluation-periods "$((IDLE_ALARM_MINUTES / 5))" --threshold 5 --comparison-operator LessThanThreshold \
    --alarm-actions "arn:aws:automate:$AWS_REGION:ec2:terminate" --treat-missing-data notBreaching
echo "# connect: aws ssm start-session --target $INSTANCE_ID ${AWSFLAGS[*]}"
