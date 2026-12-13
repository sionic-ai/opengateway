#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/client.sh"

# -N disables curl output buffering. Chunks arrive as data: lines until [DONE].
post chat/completions --fail -N --data '{
  "model": "openai/gpt-5-mini",
  "messages": [
    {
      "role": "user",
      "content": "Say hello in one sentence."
    }
  ],
  "stream": true
}'
