#!/bin/bash
# upload_import.sh - Upload a Mattermost import archive to the server

set -e

SERVER_URL=""
IMPORT_FILE=""
TOKEN=""

while [[ $# -gt 0 ]]; do
    case $1 in
        --server)
            SERVER_URL="$2"
            shift 2
            ;;
        --import-file)
            IMPORT_FILE="$2"
            shift 2
            ;;
        --token)
            TOKEN="$2"
            shift 2
            ;;
        *)
            echo "Unknown argument: $1"
            exit 1
            ;;
    esac
done

if [[ -z "$SERVER_URL" || -z "$IMPORT_FILE" ]]; then
    echo "Usage: $0 --server <url> --import-file <zip> [--token <token>]"
    exit 1
fi

if [[ ! -f "$IMPORT_FILE" ]]; then
    echo "Error: import file not found: $IMPORT_FILE"
    exit 1
fi

if [[ -n "$TOKEN" ]]; then
    export MMCTL_ACCESS_TOKEN="$TOKEN"
fi

mmctl auth login "$SERVER_URL" --name migration --username admin@example.com
mmctl import upload "$IMPORT_FILE"

echo "Import archive uploaded successfully."
