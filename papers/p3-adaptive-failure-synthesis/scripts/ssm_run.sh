#!/bin/bash
# usage: ssm_run.sh <instance-id> <timeout-seconds> '<bash command>'  (runs as root, sources /opt/rfb/env.sh)
# Paper 3 helper (RL-P3b / RL-P4): base64-ships one bash command through SSM Run Command and prints its output.
ID=$1; TO=$2; CMD=$3
B64=$(printf 'set -a; [ -f /opt/rfb/env.sh ] && . /opt/rfb/env.sh; set +a\n%s\n' "$CMD" | base64 | tr -d '\n')
P=$(python3 -c "import json,sys;print(json.dumps({'commands':['echo '+sys.argv[1]+' | base64 -d > /tmp/ssm_cmd.sh','bash /tmp/ssm_cmd.sh'],'executionTimeout':[sys.argv[2]]}))" "$B64" "$TO")
CID=$(aws ssm send-command --profile research-admin --region us-east-1 --instance-ids "$ID" --document-name AWS-RunShellScript \
  --parameters "$P" --timeout-seconds 60 --query Command.CommandId --output text) || exit 1
for i in $(seq 1 $((TO/3+20))); do
  st=$(aws ssm get-command-invocation --profile research-admin --region us-east-1 --command-id "$CID" --instance-id "$ID" --query Status --output text 2>/dev/null)
  case "$st" in Success|Failed|Cancelled|TimedOut) break;; esac; sleep 3
done
echo "[status: $st]"
aws ssm get-command-invocation --profile research-admin --region us-east-1 --command-id "$CID" --instance-id "$ID" --query '[StandardOutputContent,StandardErrorContent]' --output text
