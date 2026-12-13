# Model catalog filters

All recipes use the same public `GET /v1/models`. They need no API key and do not run inference. Prices in these recipes refer to token rates, not charges for media operations.

## jq

**Active models for an endpoint.** Change `chat_completions` to the value your API needs.

```bash
curl -fsS --max-time 30 https://apis.opengateway.ai/v1/models |
  jq -r --arg endpoint chat_completions '
    .data[]
    | select(.status == "active" and ((.endpoints // []) | index($endpoint)))
    | .id'
```

**Cheapest Chat Completions models by current completion price.** Print the three cheapest, as ID and USD per million output tokens. Sort numeric rates, not strings; skip missing or nonnumeric rates.

```bash
curl -fsS --max-time 30 https://apis.opengateway.ai/v1/models |
  jq -r '
    [.data[]
     | select(.status == "active" and ((.endpoints // []) | index("chat_completions")))
     | {id, usd_per_token: (try (.pricing.completion | tonumber) catch null)}
     | select(.usd_per_token != null and .usd_per_token >= 0)]
    | sort_by(.usd_per_token, .id)[:3][]
    | [.id, (.usd_per_token * 1000000)] | @tsv'
```

**Active models that accept image input.** Image input does not imply image output or support for any particular endpoint.

```bash
curl -fsS --max-time 30 https://apis.opengateway.ai/v1/models |
  jq -r '
    .data[]
    | select(.status == "active" and ((.modalities.input // []) | index("image")))
    | .id'
```

## Python 3.9+ (standard library)

Save as `catalog.py` and run `python3 catalog.py`. The calls at the bottom mirror the jq recipes. Filters can also be combined: for example, pass `output_modality="text"`, `min_context=32000`, and `max_completion_per_million=Decimal("1")` for a workload with those limits. The cap is an example budget, not a catalog price.

```python
import json
from decimal import Decimal, InvalidOperation
from urllib.request import urlopen


def completion_rate(model):
    try:
        rate = Decimal((model.get("pricing") or {}).get("completion"))
    except (InvalidOperation, TypeError):
        return None
    return rate if rate.is_finite() and rate >= 0 else None


def filter_models(models, *, endpoint=None, input_modality=None,
                  output_modality=None, min_context=None,
                  max_completion_per_million=None, cheapest_completion=False):
    matches = []
    for model in models:
        if model.get("status") != "active":
            continue
        modalities = model.get("modalities") or {}
        if endpoint is not None and endpoint not in (model.get("endpoints") or []):
            continue
        if input_modality is not None and input_modality not in (modalities.get("input") or []):
            continue
        if output_modality is not None and output_modality not in (modalities.get("output") or []):
            continue
        context = model.get("context_window")
        if min_context is not None and (context is None or context < min_context):
            continue
        if cheapest_completion or max_completion_per_million is not None:
            rate = completion_rate(model)
            if rate is None or (max_completion_per_million is not None
                                and rate * 1_000_000 > max_completion_per_million):
                continue
        matches.append(model)
    if cheapest_completion:
        matches.sort(key=lambda model: (completion_rate(model), model["id"]))
    return matches


def fetch_models():
    with urlopen("https://apis.opengateway.ai/v1/models", timeout=30) as response:
        return json.load(response)["data"]


if __name__ == "__main__":
    models = fetch_models()
    print("Endpoint:", [m["id"] for m in filter_models(models, endpoint="chat_completions")][:3])
    cheapest = filter_models(models, endpoint="chat_completions", cheapest_completion=True)[:3]
    print("Cheapest:", [(m["id"], format(completion_rate(m) * 1_000_000, "f")) for m in cheapest])
    print("Image input:", [m["id"] for m in filter_models(models, input_modality="image")][:3])
```

## TypeScript (Node.js 22.6+)

Save as `catalog.mts` and run `node --experimental-strip-types catalog.mts`. The `fetch` function needs no dependencies. The three calls print the first three matches for each recipe, as in the Python sample.

```ts
type Model = {
  id: string;
  status: string;
  endpoints?: string[];
  modalities?: { input?: string[]; output?: string[] };
  context_window?: number | null;
  pricing?: { completion?: string | null };
};

type Filters = {
  endpoint?: string;
  inputModality?: string;
  outputModality?: string;
  minContext?: number;
  maxCompletionPerMillion?: number;
  cheapestCompletion?: boolean;
};

function completionRate(model: Model): number | undefined {
  const value = model.pricing?.completion;
  if (!value?.trim()) return undefined;
  const rate = Number(value);
  return Number.isFinite(rate) && rate >= 0 ? rate : undefined;
}

function filterModels(models: Model[], filters: Filters = {}): Model[] {
  const { endpoint, inputModality, outputModality, minContext,
          maxCompletionPerMillion, cheapestCompletion } = filters;
  const matches = models.flatMap((model) => {
    if (model.status !== "active") return [];
    if (endpoint !== undefined && !model.endpoints?.includes(endpoint)) return [];
    if (inputModality !== undefined && !model.modalities?.input?.includes(inputModality)) return [];
    if (outputModality !== undefined && !model.modalities?.output?.includes(outputModality)) return [];
    if (minContext !== undefined && (model.context_window == null || model.context_window < minContext)) return [];
    const rate = completionRate(model);
    if ((cheapestCompletion || maxCompletionPerMillion !== undefined) && rate === undefined) return [];
    if (rate !== undefined && maxCompletionPerMillion !== undefined && rate * 1_000_000 > maxCompletionPerMillion) return [];
    return [{ model, rate }];
  });
  if (cheapestCompletion) {
    matches.sort((a, b) => (a.rate! - b.rate!) || (a.model.id < b.model.id ? -1 : Number(a.model.id > b.model.id)));
  }
  return matches.map(({ model }) => model);
}

async function fetchModels(): Promise<Model[]> {
  const response = await fetch("https://apis.opengateway.ai/v1/models", { signal: AbortSignal.timeout(30_000) });
  if (!response.ok) throw new Error(`Catalog request failed: HTTP ${response.status}`);
  const { data } = await response.json() as { data: Model[] };
  return data;
}

const models = await fetchModels();
console.log("Endpoint:", JSON.stringify(filterModels(models, { endpoint: "chat_completions" }).slice(0, 3).map(m => m.id)));
const cheapest = filterModels(models, { endpoint: "chat_completions", cheapestCompletion: true }).slice(0, 3);
console.log("Cheapest:", JSON.stringify(cheapest.map(m => [m.id, completionRate(m)! * 1_000_000])));
console.log("Image input:", JSON.stringify(filterModels(models, { inputModality: "image" }).slice(0, 3).map(m => m.id)));
```

For a strict accounting threshold, use decimal arithmetic (as in the Python recipe) rather than relying on floating-point rounding in jq or JavaScript.
