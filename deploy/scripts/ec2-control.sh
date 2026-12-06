#!/usr/bin/env bash
# On-demand EC2 demo controller (Plan 034).
# Default server state is STOPPED; no EventBridge schedule is used.
#
# Usage:
#   ./deploy/scripts/ec2-control.sh up
#   ./deploy/scripts/ec2-control.sh down
#   ./deploy/scripts/ec2-control.sh status
#   ./deploy/scripts/ec2-control.sh list-schedules
#   ./deploy/scripts/ec2-control.sh delete-schedules [--confirm]
#
# Environment:
#   EC2_INSTANCE_ID  Target EC2 instance ID (default: i-0b31c8e42d0c63c74)
#   AWS_REGION       AWS region (default: ap-southeast-1)

set -euo pipefail

INSTANCE_ID="${EC2_INSTANCE_ID:-i-0b31c8e42d0c63c74}"
REGION="${AWS_REGION:-ap-southeast-1}"
LEGACY_SCHEDULES=("thesis-demo-start-12pm" "thesis-demo-stop-18pm")

require_aws() {
  if ! command -v aws >/dev/null 2>&1; then
    echo "ERROR: aws CLI not found in PATH." >&2
    exit 1
  fi
}

cmd="${1:-help}"
shift || true

case "$cmd" in
  up)
    require_aws
    echo "Starting EC2 instance ${INSTANCE_ID} in ${REGION}..."
    aws ec2 start-instances --region "$REGION" --instance-ids "$INSTANCE_ID" --output table
    echo "Waiting for instance to enter 'running' state..."
    aws ec2 wait instance-running --region "$REGION" --instance-ids "$INSTANCE_ID"
    ip="$(aws ec2 describe-instances --region "$REGION" --instance-ids "$INSTANCE_ID" \
      --query 'Reservations[0].Instances[0].PublicIpAddress' --output text)"
    echo "Instance ${INSTANCE_ID} is RUNNING. Public IP: ${ip}"
    echo "Remember to run 'make server-down' when finished to stay under the \$20 cap."
    ;;
  down)
    require_aws
    echo "Stopping EC2 instance ${INSTANCE_ID} in ${REGION}..."
    aws ec2 stop-instances --region "$REGION" --instance-ids "$INSTANCE_ID" --output table
    echo "Waiting for instance to enter 'stopped' state..."
    aws ec2 wait instance-stopped --region "$REGION" --instance-ids "$INSTANCE_ID"
    echo "Instance ${INSTANCE_ID} is STOPPED."
    ;;
  status)
    require_aws
    aws ec2 describe-instances --region "$REGION" --instance-ids "$INSTANCE_ID" \
      --query 'Reservations[0].Instances[0].{Id:InstanceId,Type:InstanceType,State:State.Name,PublicIP:PublicIpAddress}' \
      --output table
    ;;
  list-schedules)
    require_aws
    echo "Listing EventBridge Scheduler schedules in ${REGION} (prefix: thesis-demo)..."
    aws scheduler list-schedules --region "$REGION" --name-prefix "thesis-demo" --output table
    ;;
  delete-schedules)
    require_aws
    confirm="${1:-}"
    if [[ "$confirm" != "--confirm" ]]; then
      echo "DRY-RUN: would delete legacy EventBridge schedules in ${REGION}:"
      for name in "${LEGACY_SCHEDULES[@]}"; do
        echo "  - ${name}"
      done
      echo "Re-run with '--confirm' after user approval to actually delete them."
      exit 0
    fi
    for name in "${LEGACY_SCHEDULES[@]}"; do
      echo "Deleting schedule ${name}..."
      aws scheduler delete-schedule --region "$REGION" --name "$name" || \
        echo "  (already deleted or not found: ${name})"
    done
    ;;
  help|-h|--help)
    sed -n '2,15p' "$0"
    ;;
  *)
    echo "Unknown command: ${cmd}. Run with --help." >&2
    exit 1
    ;;
esac
