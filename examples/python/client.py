import os
from urllib.parse import urlsplit

from openai import OpenAI


def gateway():
    base_url = os.getenv("OPENGATEWAY_BASE_URL") or "https://apis.opengateway.ai/v1"
    key = os.getenv("OPENGATEWAY_API_KEY")
    url = urlsplit(base_url)
    if not key and url.scheme == "http" and url.hostname == "127.0.0.1":
        key = "mock-only"
    if not key:
        raise SystemExit("Set OPENGATEWAY_API_KEY for a non-mock endpoint")
    return OpenAI(base_url=base_url, api_key=key, max_retries=0, timeout=120)
