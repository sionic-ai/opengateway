<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/opengateway-wordmark-dark.png">
    <img src="assets/opengateway-wordmark.png" alt="OpenGateway" width="340">
  </picture>
</p>

<p align="center">
  One API key and one base URL for the models in the OpenGateway catalog.
</p>

<p align="center">
  <a href="https://opengateway.ai/models"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/stats/stat-models-dark.svg"><img src="assets/stats/stat-models-light.svg" alt="Models in the catalog" width="190"></picture></a>
  <a href="https://opengateway.ai/models"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/stats/stat-makers-dark.svg"><img src="assets/stats/stat-makers-light.svg" alt="Model makers" width="190"></picture></a>
  <a href="#ultrafast-models"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/stats/stat-ultrafast-dark.svg"><img src="assets/stats/stat-ultrafast-light.svg" alt="UltraFast models" width="190"></picture></a>
  <a href="#ultrafast-models"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/stats/stat-speed-dark.svg"><img src="assets/stats/stat-speed-light.svg" alt="800+ tok/s on UltraFast" width="190"></picture></a>
</p>

<p align="center">
  <a href="https://opengateway.ai"><img src="https://img.shields.io/badge/Website-opengateway.ai-1a1f24?style=for-the-badge&labelColor=5aa8f5" alt="Website"></a>
  <a href="https://opengateway.ai/docs"><img src="https://img.shields.io/badge/Docs-read-1a1f24?style=for-the-badge&labelColor=5aa8f5" alt="Docs"></a>
  <a href="https://opengateway.ai/models"><img src="https://img.shields.io/badge/Models-catalog-1a1f24?style=for-the-badge&labelColor=22d3ee" alt="Models"></a>
  <a href="https://x.com/OpenGatewayai"><img src="https://img.shields.io/badge/@OpenGatewayai-1a1f24?style=for-the-badge&logo=x&logoColor=white" alt="X"></a>
  <a href="https://discord.gg/Bhsne4VPce"><img src="https://img.shields.io/badge/Discord-5aa8f5?style=for-the-badge&logo=discord&logoColor=white" alt="Discord"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/base%20url-apis.opengateway.ai%2Fv1-1a1f24?labelColor=5aa8f5" alt="Base URL: https://apis.opengateway.ai/v1">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-1a1f24?labelColor=22d3ee" alt="License: MIT"></a>
</p>

<p align="center">
  <a href="https://opengateway.ai">Website</a> ·
  <a href="https://opengateway.ai/models">Models</a> ·
  <a href="https://github.com/sionic-ai/opengateway/issues">Issues</a>
</p>

# OpenGateway Skills

A collection of [Agent Skills](https://agentskills.io/home) for building with [OpenGateway](https://opengateway.ai). Each skill gives a coding agent the request shapes, model ID rules, endpoints, and error behavior it needs to call OpenGateway correctly instead of guessing from memory.

## Which one should I use?

| You want to | Use |
|---|---|
| Call models from your own code | Any OpenAI SDK with `base_url` set to `https://apis.opengateway.ai/v1` ([Quickstart](#quickstart)) |
| Let a coding agent wire up OpenGateway for you | The [skills](#skills) |
| Build a TypeScript app on the Vercel AI SDK | [packages/ai-sdk-provider](packages/ai-sdk-provider/README.md), for `fallbacks` and UltraFast/Eco helpers |
| Give an agent tools to search the catalog and ask decisions | [packages/mcp](packages/mcp/README.md), one `curl` to install |

## Supported model makers

<p align="center">
  <picture><source media="(prefers-color-scheme: dark)" srcset="assets/models/openai-dark.svg"><img src="assets/models/openai.svg" alt="OpenAI" height="36"></picture>
  &nbsp;&nbsp;
  <picture><source media="(prefers-color-scheme: dark)" srcset="assets/models/anthropic-dark.svg"><img src="assets/models/anthropic.svg" alt="Anthropic" height="36"></picture>
  &nbsp;&nbsp;
  <picture><img src="assets/models/gemini.svg" alt="Google Gemini" height="36"></picture>
  &nbsp;&nbsp;
  <picture><img src="assets/models/deepseek.svg" alt="DeepSeek" height="36"></picture> <img src="https://img.shields.io/badge/%E2%9A%A1-UltraFast-ff6a00" alt="UltraFast" height="20" align="top">
  &nbsp;&nbsp;
  <picture><img src="assets/models/qwen.svg" alt="Qwen" height="36"></picture>
  &nbsp;&nbsp;
  <picture><source media="(prefers-color-scheme: dark)" srcset="assets/models/kimi-dark.svg"><img src="assets/models/kimi.svg" alt="Kimi" height="36"></picture>
  &nbsp;&nbsp;
  <picture><source media="(prefers-color-scheme: dark)" srcset="assets/models/zai-dark.svg"><img src="assets/models/zai.svg" alt="Z.ai" height="36"></picture>
  &nbsp;&nbsp;
  <picture><img src="assets/models/minimax.svg" alt="MiniMax" height="36"></picture>
  &nbsp;&nbsp;
  <picture><source media="(prefers-color-scheme: dark)" srcset="assets/models/xai-dark.svg"><img src="assets/models/xai.svg" alt="xAI" height="36"></picture>
  &nbsp;&nbsp;
  <picture><source media="(prefers-color-scheme: dark)" srcset="assets/models/amazon-dark.svg"><img src="assets/models/amazon.svg" alt="Amazon" height="36"></picture> <img src="https://img.shields.io/badge/%E2%9A%A1-UltraFast-ff6a00" alt="UltraFast" height="20" align="top">
</p>

Makers marked <img src="https://img.shields.io/badge/%E2%9A%A1-UltraFast-ff6a00" alt="UltraFast" height="20"> have UltraFast variants (see below). The catalog also includes models from Sionic AI. It is the authoritative list, and it changes; `GET /v1/models` is the current one. Brand marks are from [lobe-icons](https://github.com/lobehub/lobe-icons) (MIT) and are the property of their owners; see [assets/models/SOURCE.md](assets/models/SOURCE.md).

## UltraFast models

<p align="center">
  <img src="https://img.shields.io/badge/%E2%9A%A1%20UltraFast-~800%2B%20tok%2Fs-ff6a00?style=for-the-badge" alt="UltraFast: ~800+ tok/s">
</p>

UltraFast models are low-latency variants served and optimized by OpenGateway, at **~800+ tok/s** output speed. They keep their creator prefix, take the same requests as any other model, and need no extra flags.

| | Model ID | Context |
|---|---|---|
| <picture><img src="assets/models/deepseek.svg" alt="DeepSeek" height="20"></picture> | `deepseek/deepseek-v4.1-flash-ultrafast` | 1M |
| <picture><source media="(prefers-color-scheme: dark)" srcset="assets/models/amazon-dark.svg"><img src="assets/models/amazon.svg" alt="Amazon" height="20"></picture> | `amazon/ergo-1.0-ultrafast` | 1M |

All of them support Chat Completions, Responses, and Anthropic Messages, and cache prompts automatically. Each key has a per-model concurrency limit; see [models-and-routing.md](skills/opengateway-api/references/models-and-routing.md#ultrafast-models).

Speed is a typical single-stream figure and varies with prompt length, cache hits, and load.

## Eco models

<p align="center">
  <img src="https://img.shields.io/badge/%F0%9F%8C%B1%20Eco-up%20to%2090%25%20off-2ea44f?style=for-the-badge" alt="Eco: up to 90% off">
</p>

Eco models run the same weights as their UltraFast counterpart on a deployment tuned for total throughput instead of single-request speed. Output is the same model; you trade some latency for a much lower price. They fit batch jobs, background agents, evals, and anything that is not waiting on a human.

| | Model ID | Pairs with | Context |
|---|---|---|---|
| <picture><img src="assets/models/deepseek.svg" alt="DeepSeek" height="20"></picture> | `deepseek/deepseek-v4.1-flash-eco` | `deepseek/deepseek-v4.1-flash-ultrafast` | 1M |

Switching tiers is a one-line change of the `model` ID. Prices and discounts change; the `pricing` object in `GET /v1/models` is the current one.

Some discounts follow a schedule. To see the current rate, when it ends, and what comes next (no key needed):

```bash
curl -s https://apis.opengateway.ai/v1/models | jq -r '.data[]
  | select(.status == "active" and .pricing.until != null)
  | "\(.id)  \(.pricing.discount_percent)% off until \(.pricing.until), then \(.pricing.next.discount_percent // "0")%"'
```

## Installing

These skills work with any agent that supports the Agent Skills standard, including Claude Code, Cursor, OpenCode, OpenAI Codex, and Pi.

For agents that support plugins, installing through the plugin system is recommended because skills update with the marketplace.

### Claude Code

```
/plugin marketplace add sionic-ai/opengateway
/plugin install opengateway@opengateway
```

### Cursor

Add via **Settings > Rules > Add Rule > Remote Rule (Github)** with `sionic-ai/opengateway`.

<details>
<summary><b>OpenCode</b></summary>

```bash
git clone https://github.com/sionic-ai/opengateway.git /tmp/opengateway-skills
cp -r /tmp/opengateway-skills/skills/* ~/.config/opencode/skills/
rm -rf /tmp/opengateway-skills
```

</details>

<details>
<summary><b>GitHub CLI (`gh skill`)</b></summary>

Requires [GitHub CLI](https://cli.github.com/) v2.90.0 or later. Install every OpenGateway skill for one agent, available in all projects:

```bash
gh skill install sionic-ai/opengateway --all --agent claude-code --scope user
```

This writes `~/.claude/skills/opengateway-*/`. Install a single skill into the current repository (`.claude/skills/` at project scope, the default):

```bash
gh skill install sionic-ai/opengateway opengateway-api --agent claude-code
```

Change `--agent` for other agents; see the [flag reference](https://cli.github.com/manual/gh_skill_install). Without `--all` or a skill name, non-interactive mode only lists the skills.

</details>

<details>
<summary><b>Skills CLI (`npx skills`)</b></summary>

Install every skill globally for one agent:

```bash
npx skills add sionic-ai/opengateway --agent claude-code --global --yes
```

Install a single skill into the current project:

```bash
npx skills add sionic-ai/opengateway --skill opengateway-api --agent claude-code --yes
```

Both commands write the same `.claude/skills/opengateway-*/` layout as `gh skill`.

</details>

## Skills

Skills are contextual and load based on the conversation. When a request matches a skill's triggers, the agent loads the relevant reference before writing code.

| Skill | Useful for |
|-------|------------|
| [opengateway-api](skills/opengateway-api/SKILL.md) | Calling the data plane: Chat Completions, Responses, Anthropic Messages, images, streaming, tool calling, prompt caching, model IDs, fallbacks, and error handling |
| [opengateway-migrate-from-openrouter](skills/opengateway-migrate-from-openrouter/SKILL.md) | Moving an existing OpenRouter integration to OpenGateway: base URL and path changes, model ID differences, unsupported OpenRouter-only features, and what to use instead |
| [opengateway-ultrafast-eco](skills/opengateway-ultrafast-eco/SKILL.md) | Choosing between UltraFast (`-ultrafast`) and Eco (`-eco`) IDs by who is waiting, sizing per-model concurrency, retrying `429 concurrency_limit_exceeded` and `529 overloaded` with `Retry-After`, and the 256K input-price band |
| [opengateway-decisions](skills/opengateway-decisions/SKILL.md) | Asking typed questions and getting probabilities back instead of generated text: `noul`, `choice`, and `score` questions, question design, image input with `jev-omni`, and gating thresholds in code |
| [opengateway-models](skills/opengateway-models/SKILL.md) | Picking a model from the live catalog: filtering `GET /v1/models` by endpoint, modality, context and price, reading per-token prices and discounts, and what `deprecated` and `retired` mean |
| [opengateway-media](skills/opengateway-media/SKILL.md) | Video generation, text to speech, speech to text, and embeddings: the model for each endpoint, request shapes, job polling, and errors |
| [opengateway-coding-agents](skills/opengateway-coding-agents/SKILL.md) | Pointing Claude Code, Codex, OpenCode, Cline, Aider, Zed and other coding agents at OpenGateway, with per-agent config sourced from each agent's docs |

## More in this repository

| Path | What it is |
|------|------------|
| [examples/](examples/README.md) | Runnable curl, Python and TypeScript examples (chat, streaming, fallbacks, decisions, images, UltraFast/Eco) and a Claude Code status line. `make examples` runs them against a local mock, no key needed. |
| [packages/ai-sdk-provider/](packages/ai-sdk-provider/README.md) | OpenGateway provider for the Vercel AI SDK, with `fallbacks` and UltraFast/Eco helpers. Not published to npm yet; build it from this checkout. |
| [packages/mcp/](packages/mcp/README.md) | Stdio MCP server with `list_models`, `get_model` and `decide` tools. Installs as a single file with `curl`. |
| [awesome/](awesome/README.md) | Apps and tools that work with OpenGateway, each with a documented custom endpoint setting. |

## Quickstart

Create a key in the [dashboard](https://opengateway.ai/dashboard) under **API Keys**, then export it:

```bash
export OPENGATEWAY_API_KEY="YOUR_API_KEY"
```

Model IDs use the `creator/model` form, for example `openai/gpt-5-mini`, `anthropic/claude-sonnet-4-6`, or `sionic-ai/decider-4b`. Send the exact `id` returned by `GET /v1/models`.

<details open>
<summary><b>curl</b></summary>

```bash
curl https://apis.opengateway.ai/v1/chat/completions \
  -H "Authorization: Bearer $OPENGATEWAY_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "openai/gpt-5-mini",
    "messages": [{"role": "user", "content": "Say hello in one sentence."}]
  }'
```

</details>

<details>
<summary><b>Python</b> (openai SDK)</summary>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["OPENGATEWAY_API_KEY"],
    base_url="https://apis.opengateway.ai/v1",
)

response = client.chat.completions.create(
    model="openai/gpt-5-mini",
    messages=[{"role": "user", "content": "Say hello in one sentence."}],
)
print(response.choices[0].message.content)
```

</details>

<details>
<summary><b>TypeScript</b> (openai SDK)</summary>

```ts
import OpenAI from "openai";

const client = new OpenAI({
  apiKey: process.env.OPENGATEWAY_API_KEY,
  baseURL: "https://apis.opengateway.ai/v1",
});

const response = await client.chat.completions.create({
  model: "openai/gpt-5-mini",
  messages: [{ role: "user", content: "Say hello in one sentence." }],
});
console.log(response.choices[0].message.content);
```

</details>

Anthropic-format and decision requests use a different SDK or plain HTTP. See [opengateway-api](skills/opengateway-api/SKILL.md) and [opengateway-decisions](skills/opengateway-decisions/SKILL.md).

## Environment

Requests read `OPENGATEWAY_API_KEY`. `GET /v1/models` is public and needs no key. Keys can be restricted to an allowlist of models, so a restricted key sees only the models it may call.

The skills contain no scripts and make no network calls on their own; they are reference material for the agent.

## Resources

- [OpenGateway documentation](https://opengateway.ai/docs)
- [Model catalog](https://opengateway.ai/models)
- [API reference](https://opengateway.ai/docs/reference/guides/overview)
- [Issues](https://github.com/sionic-ai/opengateway/issues)

## License

MIT. See [LICENSE](LICENSE).
