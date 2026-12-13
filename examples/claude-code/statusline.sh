#!/usr/bin/env bash
set -euo pipefail

jq -r '
  (.model.id // "unknown") as $model |
  (if $model | endswith("-ultrafast") then "UltraFast"
   elif $model | endswith("-eco") then "Eco"
   else "standard" end) as $tier |
  "\($model) | \($tier) | " +
  (if .cost.total_cost_usd == null then "cost unavailable"
   else "$\(.cost.total_cost_usd) estimated" end)
'
