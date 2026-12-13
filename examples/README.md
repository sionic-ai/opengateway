# OpenGateway examples

Runnable curl, Python (OpenAI SDK), and TypeScript (OpenAI SDK via `tsx`) examples.
All three cover non-streaming chat, streaming, ordered model fallbacks, Decisions,
image generation, and switching between UltraFast and Eco.

## Run with no API key

Requirements: GNU Make, Bash, curl, jq, Python 3.9+, and Node.js 22+ with npm.
From this directory:

```sh
python3 -m venv "$HOME/.venvs/opengateway-examples"
. "$HOME/.venvs/opengateway-examples/bin/activate"
python3 -m pip install -r python/requirements.txt
npm ci --prefix typescript
make examples
```

`make curl`, `make python`, and `make typescript` each run just that language.
The Make targets start a mock on a free loopback port and remove the API key
from the examples' environment even if you have one set. They check actual
request bodies and outputs, including fallback order, streamed text, PNG bytes,
UltraFast retry after a concurrency `429`, and no retry for a budget `429`.
Generated files and the mock are cleaned up on completion. The mock never makes
upstream requests; its one-pixel PNG and API responses are fixtures.

The model ID checker scans `examples/` recursively, including installed npm
packages. Run it from a clean checkout or remove `typescript/node_modules`
first if you have installed the example dependencies.

To run a single example against the mock, run `python3 mock/server.py` in one
terminal and use a second terminal in this directory:

```sh
export OPENGATEWAY_BASE_URL=http://127.0.0.1:8765/v1
unset OPENGATEWAY_API_KEY
bash curl/chat.sh
python3 python/streaming.py
typescript/node_modules/.bin/tsx typescript/tiers.ts eco
```

The HTTP examples read `OPENGATEWAY_BASE_URL` (default
`https://apis.opengateway.ai/v1`) and `OPENGATEWAY_API_KEY`. Only the loopback
mock can use a placeholder instead of a real key. With a real key and the
default URL, running the examples directly calls the live API and can incur
charges. CI runs only against the mock.

| Topic | Script basename | API contract |
| --- | --- | --- |
| Non-streaming chat | `chat` | [Chat Completions](../skills/opengateway-api/references/chat-completions.md) |
| Streaming | `streaming` | [Chat Completions SSE](../skills/opengateway-api/references/chat-completions.md#streaming) |
| Model fallbacks | `fallbacks` | [Models and routing](../skills/opengateway-api/references/models-and-routing.md), `extra.fallbacks` on the wire |
| Structured classification | `decisions` | [Decisions API](../skills/opengateway-decisions/references/decisions-api.md) |
| UltraFast or Eco | `tiers` | [UltraFast limits and retries](../skills/opengateway-ultrafast-eco/references/limits.md); pass `ultrafast` (default) or `eco` and retry only concurrency `429` or overload `529` |
| Image generation | `images` | [Images](../skills/opengateway-api/references/images.md); writes `cube.png` unless you pass an output filename |

## Claude Code status line

[`claude-code/statusline.sh`](claude-code/statusline.sh) uses only Bash and jq.
It reads `.model.id` and `.cost.total_cost_usd` from the
[official Claude Code status line JSON schema](https://code.claude.com/docs/en/statusline#available-data)
on stdin. It labels `-ultrafast` and `-eco` model IDs by suffix; all other IDs
are shown as `standard`. The session cost is Claude Code's estimate, not your
OpenGateway bill. The script performs no network requests.

In your Claude Code settings, add a `statusLine` entry with the absolute path to
this checkout:

```json
{
  "statusLine": {
    "type": "command",
    "command": "bash '/absolute/path/to/opengateway/examples/claude-code/statusline.sh'"
  }
}
```

Try it locally without Claude Code:

```sh
printf '%s\n' '{"model":{"id":"deepseek/deepseek-v4.1-flash-ultrafast"},"cost":{"total_cost_usd":0.12}}' |
  bash claude-code/statusline.sh
# deepseek/deepseek-v4.1-flash-ultrafast | UltraFast | $0.12 estimated
```
