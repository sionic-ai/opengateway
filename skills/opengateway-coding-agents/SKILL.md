---
name: opengateway-coding-agents
description: Point a coding agent or AI editor at OpenGateway. Use when configuring Claude Code, Codex CLI, OpenCode, Cline, Roo Code, Kilo Code, Continue, Aider, Goose, Crush, Zed, Qwen Code, OpenHands, Hermes Agent, GitHub Copilot in VS Code, Kimi CLI, or Pi, or when troubleshooting their gateway authentication, model selection, and concurrency limits.
---

# OpenGateway in coding agents

Choose the base URL by the API format the client sends:

| API format | OpenGateway base URL | Notes |
| --- | --- | --- |
| OpenAI Chat Completions | `https://apis.opengateway.ai/v1` | Some clients split the host and path or take the full request URL; see the reference. |
| OpenAI Responses | `https://apis.opengateway.ai/v1` | Codex CLI uses this API. |
| Anthropic Messages | `https://apis.opengateway.ai` | Claude Code appends `/v1/messages`; do not add `/v1` to its base URL. |

See [per-agent configuration](references/setup.md) for settings, credential fields, and upstream sources.

## Steps

1. **Load an OpenGateway key as `OPENGATEWAY_API_KEY`.** Use the agent's documented environment variable or secret prompt. Keep keys out of committed config and shell history. If the agent already has another provider's key, use a separate shell or profile for the gateway configuration.
2. **Check model compatibility without a key.** Run `curl -fsS https://apis.opengateway.ai/v1/models`. Choose an `active` entry whose `endpoints` contains `chat_completions`, `responses`, or `messages`, as appropriate. The examples use `deepseek/deepseek-v4.1-flash-ultrafast`. If the client needs a context limit, use the entry's `context_window`.
3. **Keep the creator prefix.** The API receives the full gateway ID, including `deepseek/`. Aider and OpenHands also require a client-side `openai/` prefix to choose the protocol; the client strips that extra prefix.
4. **Check the resolved provider, URL, and model before sending a prompt.** CLI help or a model picker can confirm configuration, not inference or tool compatibility. These examples were checked against upstream documentation, not by sending live prompts. Prompt requests may incur charges.
5. **Bound parallelism.** UltraFast enforces a per-key, per-model in-flight limit. Parallel subagents can receive `429 concurrency_limit_exceeded`; reduce concurrency and honor `Retry-After` with bounded retries. See [UltraFast and Eco limits](../opengateway-ultrafast-eco/SKILL.md).

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `401` | The key is set in the environment inherited by the client, or entered in the client's secret prompt. |
| `404` | Check whether the client wants a base URL or a full path. Do not add `/v1` twice. |
| `model_not_found` | Check the exact model ID, its active status, and the API format listed in the catalog. |
| `429 concurrency_limit_exceeded` | Reduce simultaneous requests across agents sharing the same key and model. |
