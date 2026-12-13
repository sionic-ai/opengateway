# Embeddings

Use `sionic-ai/comsat-embed-ko-8b-preview` when the [catalog](https://apis.opengateway.ai/v1/models) lists `embeddings` for it. `POST /v1/embeddings` requires `model` and `input` (one string or an array of strings). For retrieval queries, set `extra.input_type` to `query`; for stored documents, omit `extra` (document is the default). This is an asymmetric model: the choice applies to the entire batch.

```bash
curl -fsS https://apis.opengateway.ai/v1/embeddings \
  -H "Authorization: Bearer $OPENGATEWAY_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"sionic-ai/comsat-embed-ko-8b-preview","input":"What is the capital of South Korea?","extra":{"input_type":"query"}}'
```

```python
import os
from openai import OpenAI

client = OpenAI(base_url="https://apis.opengateway.ai/v1", api_key=os.environ["OPENGATEWAY_API_KEY"])
result = client.embeddings.create(
    model="sionic-ai/comsat-embed-ko-8b-preview",
    input="What is the capital of South Korea?",
    encoding_format="float",
    extra_body={"extra": {"input_type": "query"}},
)
print(result.data[0].embedding)
```

The response is a JSON list envelope with `model`, `data[].index`, `data[].embedding`, and token `usage`. `encoding_format: "float"` requests a numeric vector (the API default). For `400`, check that you sent text rather than token IDs, that no input exceeds 8,192 tokens, and that any dimension override is supported (2,048 or 4,096 for this model).

Source: [OpenGateway Embeddings reference](https://opengateway.ai/docs/reference/endpoints/embeddings), especially **Request body** (`model`, `input`, `encoding_format`, `extra.input_type` and input/dimension limits) and **Returns** (list envelope, vector and usage).
