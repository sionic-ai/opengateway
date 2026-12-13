import sys
import time
from email.utils import parsedate_to_datetime

from openai import APIStatusError

from client import gateway

MODELS = {"ultrafast": "deepseek/deepseek-v4.1-flash-ultrafast", "eco": "deepseek/deepseek-v4.1-flash-eco"}
MAX_ATTEMPTS = 4


def retry_delay(value: str) -> float:
    if value.isascii() and value.isdigit() and len(value) < 16:
        return float(value)
    try:
        deadline = parsedate_to_datetime(value)
        if deadline.tzinfo is not None:
            return max(0.0, deadline.timestamp() - time.time())
    except (ValueError, TypeError, OverflowError, OSError):
        pass
    return 1.0


tier = sys.argv[1] if len(sys.argv) > 1 else "ultrafast"
if tier not in MODELS:
    raise SystemExit("Expected ultrafast or eco")
client = gateway()
for attempt in range(MAX_ATTEMPTS):
    try:
        response = client.chat.completions.create(
            model=MODELS[tier], messages=[{"role": "user", "content": "Say hello in one sentence."}],
        )
        print(f"{response.model}: {response.choices[0].message.content}")
        break
    except APIStatusError as exc:
        concurrency = exc.status_code == 429 and exc.code == "concurrency_limit_exceeded"
        if (not concurrency and exc.status_code != 529) or attempt == MAX_ATTEMPTS - 1:
            raise
        time.sleep(retry_delay(exc.response.headers.get("Retry-After", "1")))
