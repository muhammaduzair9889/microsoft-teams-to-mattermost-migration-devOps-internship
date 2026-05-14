#!/bin/bash
# prepare_import.sh - Prepare import archive from JSONL file or directory

set -e

INPUT_PATH=""
OUTPUT_FILE="import_data.zip"

while [[ $# -gt 0 ]]; do
    case $1 in
        --input)
            INPUT_PATH="$2"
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

if [[ -z "$INPUT_PATH" ]]; then
    INPUT_PATH="."
fi

if [[ -d "$INPUT_PATH" ]]; then
    if [[ ! -f "$INPUT_PATH/import_data.jsonl" ]]; then
        echo "Error: import_data.jsonl not found in $INPUT_PATH"
        exit 1
    fi

    echo "Creating ZIP archive from directory input..."
    (cd "$INPUT_PATH" && zip -qr "$OUTPUT_FILE" import_data.jsonl data/ 2>/dev/null || zip -q "$OUTPUT_FILE" import_data.jsonl)
    echo "Archive created: $INPUT_PATH/$OUTPUT_FILE"
    ls -lh "$INPUT_PATH/$OUTPUT_FILE"
    exit 0
fi

if [[ ! -f "$INPUT_PATH" ]]; then
    echo "Error: input path not found: $INPUT_PATH"
    exit 1
fi

if [[ "${INPUT_PATH##*.}" != "jsonl" ]]; then
    echo "Error: input file must be a JSONL file"
    exit 1
fi

INPUT_DIR="$(dirname "$INPUT_PATH")"
INPUT_FILE="$(basename "$INPUT_PATH")"

echo "Creating ZIP archive from JSONL input..."
(cd "$INPUT_DIR" && zip -qr "$OUTPUT_FILE" "$INPUT_FILE")

echo "Archive created: $INPUT_DIR/$OUTPUT_FILE"
ls -lh "$INPUT_DIR/$OUTPUT_FILE"
