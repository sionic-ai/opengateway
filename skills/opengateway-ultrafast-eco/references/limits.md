# UltraFast limits and retries

## Per-key concurrency limit

Each API key has a limit on in-flight requests per UltraFast model. When it is full, OpenGateway rejects the extra request immediately and does not send it upstream, so a rejected request costs nothing and can be retried as-is.

OpenAI-shaped endpoints return:

```http
HTTP/1.1 429 Too Many Requests
Retry-After: 1
Content-Type: application/json

{"error": {"message": "You exceeded your concurrent request limit for this model", "type": "rate_limit_error", "code": "concurrency_limit_exceeded"}}
```

`/v1/messages` returns `429` with the Anthropic envelope (`{"type": "error", "error": {"type": "rate_limit_error", ...}}`). Branch on status and `Retry-After` there, since that envelope has no `code`.

Parallel subagents in coding agents (Claude Code, Codex, OpenCode) are the usual way to hit this limit. Lower the agent's parallelism or ask support for a higher per-key or team limit.

## Overload

`529` with `overloaded_error` (OpenAI-shaped code `overloaded`) means the model is overloaded, independently of your key's limit. It also carries `Retry-After`. If it repeats, reduce parallelism.

## Long-context band

For `deepseek/deepseek-v4.1-flash-ultrafast` and `z-ai/glm-5.3-flash-ultrafast`, a request with more than 256K total input tokens is billed at twice the input-token price for the whole request. Cache-read input and output tokens are not surcharged. Check the model page for other models' bands.

## Prompt caching

UltraFast models cache prompts automatically. Keep system instructions and tool definitions first and identical between calls to raise the hit rate.

## Retry loop (Python)

```python
import os
import threading
import time
from email.utils import parsedate_to_datetime

from openai import APIStatusError, OpenAI

client = OpenAI(
    api_key=os.environ["OPENGATEWAY_API_KEY"],
    base_url="https://apis.opengateway.ai/v1",
    max_retries=0,  # honor Retry-After ourselves
)

MODEL = os.environ.get("OG_MODEL", "deepseek/deepseek-v4.1-flash-ultrafast")
MAX_IN_FLIGHT = int(os.environ.get("OG_MAX_IN_FLIGHT", "4"))  # at or below your key's limit
MAX_ATTEMPTS = 4

slots = threading.BoundedSemaphore(MAX_IN_FLIGHT)


def retry_delay(value: str) -> float:
    if value.isascii() and value.isdigit() and len(value) < 16:
        return float(value)
    try:
        deadline = parsedate_to_datetime(value)
        if deadline.tzinfo is not None:
            return max(0.0, deadline.timestamp() - time.time())
    except (ValueError, TypeError, OverflowError, OSError):
        pass
    return 1.0  # missing or invalid header


def ask(prompt: str) -> str:
    for attempt in range(MAX_ATTEMPTS):
        with slots:
            try:
                resp = client.chat.completions.create(
                    model=MODEL,
                    messages=[{"role": "user", "content": prompt}],
                )
                return resp.choices[0].message.content
            except APIStatusError as exc:
                # The OpenAI SDK already unwraps the error envelope.
                concurrency = exc.status_code == 429 and exc.code == "concurrency_limit_exceeded"
                if not concurrency and exc.status_code != 529:
                    raise
                if attempt == MAX_ATTEMPTS - 1:
                    raise
                wait = retry_delay(exc.response.headers.get("Retry-After", "1"))
        time.sleep(wait)  # sleep outside the semaphore so other work can proceed
    raise RuntimeError("unreachable")
```

A `429` with type `budget_exceeded` is a spending limit, not concurrency; do not retry it in a loop. See [../../opengateway-api/references/errors.md](../../opengateway-api/references/errors.md).
