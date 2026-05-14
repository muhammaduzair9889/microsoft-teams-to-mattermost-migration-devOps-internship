#!/bin/bash
# process_import.sh - Process an uploaded Mattermost import archive

set -e

SERVER_URL=""
IMPORT_FILE=""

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
        *)
            echo "Unknown argument: $1"
            exit 1
            ;;
    esac
done

if [[ -z "$SERVER_URL" || -z "$IMPORT_FILE" ]]; then
    echo "Usage: $0 --server <url> --import-file <zip>"
    exit 1
fi

mmctl auth login "$SERVER_URL" --name migration --username admin@example.com
mmctl import process "$IMPORT_FILE" --validate

echo "Import processing started."
