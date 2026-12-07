#!/usr/bin/env bash
# Shared helpers for the AWS scripts (Papers 2 and 3). Source from a script; do not run directly.
#   --env <file>        paper settings (required), e.g. papers/p3-adaptive-failure-synthesis/infra/aws.env
#   --approved <phase>  required to execute any mutating AWS call; must equal PHASE in the env file
#   --execute           leave dry-run mode (default: dry-run, mutating calls are only printed)
set -euo pipefail

ENV_FILE=""; APPROVED=""; EXECUTE=0; EXTRA_ARGS=()
parse_common_args() {
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --env) ENV_FILE="$2"; shift 2 ;;
      --approved) APPROVED="$2"; shift 2 ;;
      --execute) EXECUTE=1; shift ;;
      *) EXTRA_ARGS+=("$1"); shift ;;
    esac
  done
  [[ -n "$ENV_FILE" && -f "$ENV_FILE" ]] || { echo "usage: $0 --env <paper>/infra/aws.env [--execute --approved <PHASE>]" >&2; exit 2; }
  set -a; source "$ENV_FILE"
  local_env="$(dirname "$ENV_FILE")/aws.local.env"
  [[ -f "$local_env" ]] && source "$local_env"
  set +a
  if [[ $EXECUTE -eq 1 ]]; then
    [[ -n "$APPROVED" && "$APPROVED" == "$PHASE" ]] || { echo "refusing to execute: pass --approved $PHASE (explicit approval for this phase)" >&2; exit 3; }
  fi
  AWSFLAGS=(--region "$AWS_REGION")
  [[ -n "${AWS_PROFILE:-}" ]] && AWSFLAGS+=(--profile "$AWS_PROFILE")
  return 0
}

# Read-only AWS call: always executed (describe / get / list only).
ro() {
  case "$2" in describe-*|get-*|list-*|head-*) ;; *) echo "ro(): refusing non-read-only operation $1 $2" >&2; exit 4 ;; esac
  aws "$@" "${AWSFLAGS[@]}"
}

# Mutating AWS call: printed in dry-run, executed only with --execute --approved <PHASE>.
mut() {
  if [[ $EXECUTE -eq 1 ]]; then
    echo "+ aws $*" >&2
    aws "$@" "${AWSFLAGS[@]}"
  else
    echo "DRY-RUN: aws $*"
  fi
}

account_id() {
  if [[ $EXECUTE -eq 1 ]]; then ro sts get-caller-identity --query Account --output text; else echo "<account>"; fi
}

tag_spec() {  # resource type -> tag specification string
  echo "ResourceType=$1,Tags=[{Key=Project,Value=$PROJECT},{Key=Phase,Value=$PHASE},{Key=AutoStop,Value=true}]"
}
