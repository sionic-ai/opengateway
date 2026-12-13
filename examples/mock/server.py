"""Small loopback-only model API fixture. Never forwards requests upstream."""

import argparse
import base64
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

CHAT = "openai/gpt-5-mini"
FALLBACKS = ["google/gemini-3.5-flash", "anthropic/claude-sonnet-4-6"]
ULTRAFAST = "deepseek/deepseek-v4.1-flash-ultrafast"
ECO = "deepseek/deepseek-v4.1-flash-eco"
DECISION = "sionic-ai/decider-4b"
IMAGE = "openai/gpt-image-2.6-flare"
HELLO = "Hello from the mock."
CREATED = 1734567890
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAIAAACQd1PeAAAADElEQVR4nGP4z8AAAAMBAQDJ/pLvAAAAAElFTkSuQmCC"
)


class MockServer(HTTPServer):
    def __init__(self, port=0):
        super().__init__(("127.0.0.1", port), Handler)
        self.requests = []
        self.ultrafast_attempts = 0
        self.budget_exceeded = False


class Handler(BaseHTTPRequestHandler):
    @property
    def mock(self) -> MockServer:
        assert isinstance(self.server, MockServer)
        return self.server

    def log_message(self, format, *args):
        # The runner surfaces request/response failures without logging headers.
        return

    def reply(self, body, *, status=200, media_type="application/json", headers=None):
        if not isinstance(body, bytes):
            body = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", media_type)
        self.send_header("Content-Length", str(len(body)))
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def error(self, status, message, *, error_type="invalid_request_error", code=None, headers=None):
        error = {"message": message, "type": error_type}
        if code is not None:
            error["code"] = code
        self.reply({"error": error}, status=status, headers=headers)

    def do_POST(self):
        if self.headers.get("Authorization") != "Bearer mock-only":
            return self.error(401, "Use the mock-only token or leave the API key unset.")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 65536:
                return self.error(400, "Expected a small JSON request body.")
            body = json.loads(self.rfile.read(length))
        except (ValueError, UnicodeError):
            return self.error(400, "Expected a JSON request body.")
        if not isinstance(body, dict):
            return self.error(400, "Expected a JSON object.")
        self.mock.requests.append((self.path, body))
        if self.path == "/v1/chat/completions":
            return self.chat(body)
        if self.path == "/v1/decisions" and body.get("model") == DECISION:
            criteria = body.get("questions", {}).get("team", {}).get("criteria", {})
            if set(criteria) != {"payments", "account"}:
                return self.error(400, "Expected payments and account criteria for team.")
            return self.reply({
                "model": DECISION,
                "answers": {"team": {"type": "choice", "choice": "payments",
                                     "probabilities": {"payments": 0.9, "account": 0.1},
                                     "confidence": 0.8}},
                "usage": {"input_tokens": 42, "output_tokens": 0, "total_tokens": 42},
            })
        if self.path == "/v1/images/generations" and body.get("model") == IMAGE:
            return self.reply({
                "created": CREATED,
                "data": [{"b64_json": base64.b64encode(PNG).decode("ascii")}],
                "size": "1024x1024", "quality": "medium",
                "usage": {"input_tokens": 20, "output_tokens": 1056, "total_tokens": 1076,
                          "input_tokens_details": {"text_tokens": 20},
                          "output_tokens_details": {"image_tokens": 1056}},
            })
        return self.error(404, "No fixture for this endpoint and model.")

    def chat(self, body):
        model = body.get("model")
        if model not in (CHAT, ULTRAFAST, ECO) or not body.get("messages"):
            return self.error(400, "Expected an example chat model and messages.")
        if self.mock.budget_exceeded:
            return self.error(429, "Budget exceeded", error_type="budget_exceeded",
                              code="budget_exceeded", headers={"Retry-After": "0"})
        if model == ULTRAFAST:
            self.mock.ultrafast_attempts += 1
            if self.mock.ultrafast_attempts == 1:
                return self.error(429, "You exceeded your concurrent request limit for this model",
                                  error_type="rate_limit_error", code="concurrency_limit_exceeded",
                                  headers={"Retry-After": "0"})
        extra = body.get("extra", {})
        if "fallbacks" in extra:
            if extra["fallbacks"] != FALLBACKS:
                return self.error(400, "Expected the documented ordered fallback list.")
            model = FALLBACKS[0]
        common = {"id": "chatcmpl_mock", "created": CREATED, "model": model}
        if body.get("stream") is True:
            chunks = [({"role": "assistant"}, None), ({"content": "Hello "}, None),
                      ({"content": "from the mock."}, None), ({}, "stop")]
            stream = b"".join(("data: " + json.dumps({
                **common, "object": "chat.completion.chunk",
                "choices": [{"index": 0, "delta": delta, "finish_reason": reason}],
            }) + "\n\n").encode() for delta, reason in chunks)
            return self.reply(stream + b"data: [DONE]\n\n", media_type="text/event-stream")
        return self.reply({
            **common, "object": "chat.completion",
            "choices": [{"index": 0, "message": {"role": "assistant", "content": HELLO},
                         "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 8, "completion_tokens": 5, "total_tokens": 13},
        })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    with MockServer(parser.parse_args().port) as server:
        print(f"Mock ready at http://127.0.0.1:{server.server_port}/v1", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
