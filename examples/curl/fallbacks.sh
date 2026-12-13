#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/client.sh"

post chat/completions --fail --data '{
  "model": "openai/gpt-5-mini",
  "messages": [
    {
      "role": "user",
      "content": "Say hello in one sentence."
    }
  ],
  "extra": {
    "fallbacks": [
      "google/gemini-3.5-flash",
      "anthropic/claude-sonnet-4-6"
    ]
  }
}' | jq -er '"\(.model): \(.choices[0].message.content)"'
