"""Execute real examples against fixtures and assert the request/response contract."""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread

from server import CHAT, DECISION, ECO, FALLBACKS, HELLO, IMAGE, PNG, ULTRAFAST, MockServer

ROOT = Path(__file__).resolve().parents[1]
LANGUAGES = ("curl", "python", "typescript")
CHAT_PATH = "/v1/chat/completions"


def command(lang, topic):
    if lang == "curl":
        return ["bash", str(ROOT / lang / (topic + ".sh"))]
    if lang == "python":
        return [sys.executable, str(ROOT / lang / (topic + ".py"))]
    tsx = ROOT / lang / "node_modules/.bin/tsx"
    if not tsx.is_file():
        raise SystemExit("Missing tsx. Run npm ci --prefix typescript first.")
    return [str(tsx), str(ROOT / lang / (topic + ".ts"))]


def run(cmd, env, cwd, stdin=None, *, expected_success=True):
    result = subprocess.run(cmd, env=env, cwd=cwd, input=stdin or "", capture_output=True,
                            text=True, timeout=30)
    if (result.returncode == 0) != expected_success:
        raise AssertionError(f"{cmd}: unexpected exit {result.returncode}\n{result.stdout}{result.stderr}")
    return (result.stdout if expected_success else result.stderr).strip()


def run_language(lang, server, env, cwd):
    image_file = cwd / f"{lang}.png"
    cases = [
        ("chat", [], [(CHAT_PATH, CHAT)], HELLO),
        ("streaming", [], [(CHAT_PATH, CHAT)], HELLO),
        ("fallbacks", [], [(CHAT_PATH, CHAT)], f"{FALLBACKS[0]}: {HELLO}"),
        ("decisions", [], [("/v1/decisions", DECISION)], "payments"),
        ("images", [str(image_file)], [("/v1/images/generations", IMAGE)], str(image_file)),
        ("tiers", ["ultrafast"], [(CHAT_PATH, ULTRAFAST)] * 2, f"{ULTRAFAST}: {HELLO}"),
        ("tiers", ["eco"], [(CHAT_PATH, ECO)], f"{ECO}: {HELLO}"),
    ]
    server.ultrafast_attempts = 0
    for topic, args, expected_requests, expected_output in cases:
        server.requests.clear()
        label = f"{lang}/{topic}" + (f" {args[0]}" if topic == "tiers" else "")
        output = run(command(lang, topic) + args, env, cwd)
        requests = [(path, body.get("model")) for path, body in server.requests]
        assert requests == expected_requests, (label, requests, expected_requests)
        body = server.requests[0][1]
        if topic == "streaming":
            assert body.get("stream") is True, body
            if lang == "curl":
                frames = output.split("\n\n")
                assert all(frame.startswith("data: ") for frame in frames), frames
                assert frames.pop() == "data: [DONE]", output
                chunks = [json.loads(frame[6:])["choices"][0] for frame in frames]
                assert chunks[-1]["finish_reason"] == "stop", chunks
                output = "".join(chunk["delta"].get("content", "") for chunk in chunks)
        elif topic == "fallbacks":
            assert body["extra"]["fallbacks"] == FALLBACKS, body
        elif topic == "decisions":
            assert "ticket" in body["state"] and body["questions"]["team"]["type"] == "choice", body
        elif topic == "images":
            assert image_file.read_bytes() == PNG, image_file
        elif topic == "tiers" and args == ["ultrafast"]:
            assert server.requests[0] == server.requests[1], server.requests
        assert output == expected_output, (label, output, expected_output)
        print(f"PASS {label}", flush=True)

    server.requests.clear()
    server.budget_exceeded = True
    try:
        stderr = run(command(lang, "tiers") + ["ultrafast"], env, cwd, expected_success=False)
        assert "Budget exceeded" in stderr, stderr
        assert len(server.requests) == 1, server.requests
        print(f"PASS {lang}/tiers budget 429 is not retried", flush=True)
    finally:
        server.budget_exceeded = False


def run_statusline(env, cwd):
    cmd = ["bash", str(ROOT / "claude-code/statusline.sh")]
    for model, tier, cost in ((ULTRAFAST, "UltraFast", 1.25), (ECO, "Eco", 0), (CHAT, "standard", None)):
        data = {"model": {"id": model}}
        if cost is not None:
            data["cost"] = {"total_cost_usd": cost}
        displayed_cost = "cost unavailable" if cost is None else f"${cost} estimated"
        expected = f"{model} | {tier} | {displayed_cost}"
        output = run(cmd, env, cwd, json.dumps(data))
        assert output == expected, (output, expected)
        print(f"PASS claude-code/statusline {tier}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("all", *LANGUAGES))
    args = parser.parse_args()
    with TemporaryDirectory(prefix="og-examples-") as tmp, MockServer() as server:
        # Never forward a real key or respect an inherited base URL or proxy.
        env = {key: value for key, value in os.environ.items()
               if key not in ("OPENGATEWAY_API_KEY", "OPENAI_API_KEY", "OG_API_KEY")
               and not key.lower().endswith("_proxy")}
        env.update(OPENGATEWAY_BASE_URL=f"http://127.0.0.1:{server.server_port}/v1",
                   NO_PROXY="127.0.0.1", no_proxy="127.0.0.1", PYTHONDONTWRITEBYTECODE="1")
        worker = Thread(target=server.serve_forever)
        worker.start()
        try:
            for lang in LANGUAGES if args.language == "all" else (args.language,):
                run_language(lang, server, env, Path(tmp))
            if args.language == "all":
                run_statusline(env, Path(tmp))
        finally:
            server.shutdown()
            worker.join()
    print("All selected examples passed against the loopback mock (no API key).")


if __name__ == "__main__":
    main()
