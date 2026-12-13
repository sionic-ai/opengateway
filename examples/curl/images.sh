#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/client.sh"

output=${1:-cube.png}
encoded=$(post images/generations --fail --data '{
  "model": "openai/gpt-image-2.6-flare",
  "prompt": "A small red cube on a white background.",
  "size": "1024x1024"
}' | jq -er '.data[0].b64_json | select(length > 0)')
# Python's binary decoder works on macOS and Linux; jq @base64d is for UTF-8.
printf '%s' "$encoded" | python3 -c 'import base64, sys; from pathlib import Path; Path(sys.argv[1]).write_bytes(base64.b64decode(sys.stdin.read(), validate=True))' "$output"
printf '%s\n' "$output"
