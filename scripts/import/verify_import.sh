#!/bin/bash
# verify_import.sh - Verify a Mattermost import completed successfully

set -e

SERVER_URL=""
OUTPUT_FILE="verification_report.txt"

while [[ $# -gt 0 ]]; do
    case $1 in
        --server)
            SERVER_URL="$2"
            shift 2
            ;;
        --output)
            OUTPUT_FILE="$2"
            shift 2
            ;;
        *)
            echo "Unknown argument: $1"
            exit 1
            ;;
    esac
done

if [[ -z "$SERVER_URL" ]]; then
    echo "Usage: $0 --server <url> [--output <report-file>]"
    exit 1
fi

mmctl auth login "$SERVER_URL" --name migration --username admin@example.com

{
  echo "Verification Report"
  echo "Generated: $(date)"
  echo ""
  echo "Teams: $(mmctl team list --all --json | jq 'length')"
  echo "Channels: $(mmctl channel list --all-teams --json | jq 'length')"
  echo "Users: $(mmctl user list --all --json | jq 'length')"
} > "$OUTPUT_FILE"

echo "Verification report written to $OUTPUT_FILE"
