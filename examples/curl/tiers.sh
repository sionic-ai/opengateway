#!/usr/bin/env bash
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/client.sh"

case ${1:-ultrafast} in
  ultrafast) model=deepseek/deepseek-v4.1-flash-ultrafast ;;
  eco) model=deepseek/deepseek-v4.1-flash-eco ;;
  *) echo 'Expected ultrafast or eco' >&2; exit 2 ;;
esac

scratch=$(mktemp -d)
trap 'rm -f "$scratch/headers" "$scratch/body"; rmdir "$scratch"' EXIT
request=$(jq -n --arg model "$model" '{model:$model,messages:[{role:"user",content:"Say hello in one sentence."}]}')
for attempt in 1 2 3 4; do
  status=$(post chat/completions --dump-header "$scratch/headers" \
    --output "$scratch/body" --write-out '%{http_code}' --data "$request")
  if [[ $status == 200 ]]; then
    jq -er '"\(.model): \(.choices[0].message.content)"' "$scratch/body"
    exit 0
  fi
  if [[ $attempt == 4 ]] || { [[ $status != 529 ]] && {
    [[ $status != 429 ]] || ! jq -e '.error.code == "concurrency_limit_exceeded"' "$scratch/body" >/dev/null;
  }; }; then
    printf 'HTTP %s\n' "$status" >&2
    < "$scratch/body" jq -Rr . >&2
    exit 1
  fi
  retry_after=$(awk 'tolower($1) == "retry-after:" {$1=""; sub(/^ /, ""); sub(/\r$/, ""); value=$0} END {print value}' "$scratch/headers")
  delay=$(python3 -c '
from email.utils import parsedate_to_datetime
from time import time
import sys
value = sys.argv[1]
try:
    if value.isascii() and value.isdigit() and len(value) < 16:
        print(int(value))
    else:
        deadline = parsedate_to_datetime(value)
        print(max(0.0, deadline.timestamp() - time()) if deadline.tzinfo else 1)
except (ValueError, TypeError, OverflowError, OSError):
    print(1)
' "$retry_after")
  sleep "$delay"
done
