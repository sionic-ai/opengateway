---
name: opengateway-models
description: Select a model from the live OpenGateway catalog. Use when choosing a model ID, filtering by endpoint/modality/price/context, or comparing prices.
---

# Choose an OpenGateway model

## Steps

1. **Read the current catalog.** Fetch `GET https://apis.opengateway.ai/v1/models`. This read is free and needs no API key. Filter the entries in `data` to `status == "active"`. A `deprecated` model is still served during its grace period; migrate to an active alternative. A `retired` model is no longer served, even if still listed, and retired IDs can disappear from the catalog.
2. **Match the request.** Require the needed endpoint in `endpoints`, then require each needed input and output type in `modalities.input` and `modalities.output` respectively. If you have a minimum context size, compare it with `context_window` in tokens. A missing window does not meet a stated minimum. Allow room for both the input and the expected output.
3. **Compare current prices.** Apply your price ceiling or rank the remaining models by the field that matters for your workload. For text, compare `pricing.prompt` for input and `pricing.completion` for output; the cheapest output rate does not imply the cheapest total request. For a price filter, exclude entries with no comparable rate instead of treating missing pricing as free. If no models match, report which requirements you used rather than guessing an ID.
4. **Copy the exact `id`.** Preserve its prefix, case, and punctuation when setting `model`. The public catalog does not establish whether a restricted key can use that model.

## Read token prices

- Token rates are decimal strings in **USD per token**. Multiply by `1_000_000` for **USD per 1 million tokens**. For example, a hypothetical `"0.0000025"` per token is `$2.50` per million tokens.
- Top-level fields within `pricing` show current catalog rates; `pricing.list`, when present, holds undiscounted rates. `pricing.discount_percent` describes a discount already reflected in the current rates. Do not apply it again.
- `pricing.until` may indicate when the current rate ends, and `pricing.next` may announce the next scheduled rate. Do not hardcode prices or discounts in user code; refresh the catalog when you need a current estimate.

See [catalog filter recipes](references/filters.md) for jq, Python, and TypeScript. See [models and routing](../opengateway-api/references/models-and-routing.md) for routing and fallbacks, and [UltraFast and Eco](../opengateway-ultrafast-eco/SKILL.md) for tier suffixes.
