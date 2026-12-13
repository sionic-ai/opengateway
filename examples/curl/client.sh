# Source from one of the example scripts.
base_url=${OPENGATEWAY_BASE_URL:-https://apis.opengateway.ai/v1}
key=${OPENGATEWAY_API_KEY:-}
if [[ -z $key && $base_url =~ ^http://127\.0\.0\.1:[0-9]+/v1/?$ ]]; then
  key=mock-only
fi
: "${key:?Set OPENGATEWAY_API_KEY for a non-mock endpoint}"

post() {
  local path=$1
  shift
  curl -q -sS --max-time 120 "${base_url%/}/$path" \
    -H "Authorization: Bearer $key" -H 'Content-Type: application/json' "$@"
}
