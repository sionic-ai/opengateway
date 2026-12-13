# Configure a coding agent for OpenGateway

These examples adapt the upstream configuration formats to OpenGateway. They were not tested with live inference or tool calls. Load your gateway key as `OPENGATEWAY_API_KEY` in the client process unless the section specifies a secret prompt or file. Merge snippets into your existing **user** configuration; don't commit a credential or overwrite unrelated settings. Where a client requires token limits, consult the current public [model catalog](https://apis.opengateway.ai/v1/models).

## Claude Code (Anthropic Messages)

Use a dedicated shell. Set the endpoint and model in the environment, or persist just those non-secret values under `env` in `~/.claude/settings.json`. Claude Code appends `/v1/messages`; omit `/v1` from `ANTHROPIC_BASE_URL`. `ANTHROPIC_AUTH_TOKEN` sends the gateway key as a bearer token. Don't mix these settings with an existing Anthropic credential.

```sh
export ANTHROPIC_BASE_URL=https://apis.opengateway.ai
export ANTHROPIC_AUTH_TOKEN="$OPENGATEWAY_API_KEY"
export ANTHROPIC_MODEL=deepseek/deepseek-v4.1-flash-ultrafast
```

The model line illustrates the override syntax only: Anthropic does not support routing Claude Code to non-Claude models. For a Claude Code setup within that support boundary, replace it with an active Claude model listed for `messages` in the gateway catalog. Claude Code may use other models for auxiliary work; this snippet doesn't configure those overrides.

Sources: [gateway setup and credentials](https://code.claude.com/docs/en/llm-gateway-connect), [environment variables](https://code.claude.com/docs/en/env-vars), [settings path](https://code.claude.com/docs/en/settings), [gateway support limits](https://code.claude.com/docs/en/llm-gateway).

## Codex CLI (OpenAI Responses)

In `~/.codex/config.toml` (`$CODEX_HOME/config.toml` if overridden), put `model` and `model_provider` at the top level, before tables. The custom provider reads `OPENGATEWAY_API_KEY`.

```toml
model = "deepseek/deepseek-v4.1-flash-ultrafast"
model_provider = "opengateway"

[model_providers.opengateway]
name = "OpenGateway"
base_url = "https://apis.opengateway.ai/v1"
env_key = "OPENGATEWAY_API_KEY"
wire_api = "responses"
```

Sources: [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference), [Codex configuration schema](https://raw.githubusercontent.com/openai/codex/main/codex-rs/core/config.schema.json).

## OpenCode

In `~/.config/opencode/opencode.json`, use the current `providers` configuration. `coder` is a local alias; `modelID` sets the full upstream ID.

```json
{
  "model": "opengateway/coder",
  "providers": {
    "opengateway": {
      "name": "OpenGateway",
      "env": ["OPENGATEWAY_API_KEY"],
      "package": "@opencode/ai/providers/openai-compatible",
      "settings": { "baseURL": "https://apis.opengateway.ai/v1" },
      "models": {
        "coder": { "modelID": "deepseek/deepseek-v4.1-flash-ultrafast" }
      }
    }
  }
}
```

Sources: [provider configuration and model aliases](https://opencode.ai/docs/providers/), [configuration path](https://opencode.ai/docs/config/).

## Cline

Use the Cline extension's gear icon. The upstream instructions use the settings panel, not a hand-edited file.

- **API Provider:** OpenAI Compatible
- **Base URL:** `https://apis.opengateway.ai/v1`
- **API Key:** enter the value of `OPENGATEWAY_API_KEY` in the field.
- **Model:** `deepseek/deepseek-v4.1-flash-ultrafast`

Source: [Cline OpenAI Compatible configuration](https://docs.cline.bot/provider-config/openai-compatible).

## Roo Code

Use the Roo Code extension's gear icon. The upstream instructions use the settings panel, not a hand-edited file.

- **API Provider:** OpenAI Compatible
- **Base URL:** `https://apis.opengateway.ai/v1`
- **API Key:** enter the value of `OPENGATEWAY_API_KEY` in the field.
- **Model:** `deepseek/deepseek-v4.1-flash-ultrafast`

Roo Code requires native tool calling; a catalog entry alone doesn't verify that behavior.

Source: [Roo Code OpenAI-compatible providers and tool requirements](https://roocodeinc.github.io/Roo-Code/providers/openai-compatible/).

## Kilo Code

In the trusted global `~/.config/kilo/kilo.jsonc`, configure Kilo's `provider` (singular) and select the model in the picker. Project config cannot resolve `{env:...}` for provider credentials.

```jsonc
{
  "provider": {
    "openai-compatible": {
      "options": {
        "apiKey": "{env:OPENGATEWAY_API_KEY}",
        "baseURL": "https://apis.opengateway.ai/v1"
      },
      "models": {
        "deepseek/deepseek-v4.1-flash-ultrafast": { "name": "OpenGateway UltraFast" }
      }
    }
  }
}
```

Sources: [Kilo config paths](https://kilo.ai/docs/getting-started/settings), [custom models and trusted environment substitution](https://kilo.ai/docs/code-with-ai/agents/custom-models).

## Continue

Add a model to `~/.continue/config.yaml` (`%USERPROFILE%\.continue\config.yaml` on Windows). For the IDE extension, store `OPENGATEWAY_API_KEY` in the private `~/.continue/.env`; the CLI can also read the inherited environment.

```yaml
name: OpenGateway
version: 0.0.1
schema: v1
models:
  - name: OpenGateway UltraFast
    provider: openai
    model: deepseek/deepseek-v4.1-flash-ultrafast
    apiBase: https://apis.opengateway.ai/v1
    apiKey: ${{ secrets.OPENGATEWAY_API_KEY }}
```

Sources: [OpenAI provider fields](https://docs.continue.dev/customize/model-providers/top-level/openai), [config paths](https://docs.continue.dev/customize/deep-dives/configuration), [secret lookup](https://docs.continue.dev/faqs#managing-local-secrets-and-environment-variables).

## Aider

Set the documented OpenAI-compatible variables in the launching shell. In the user `~/.aider.conf.yml`, use `model: openai/deepseek/deepseek-v4.1-flash-ultrafast` if you want to persist model selection instead of using the flag. The first `openai/` selects the client adapter.

```sh
export OPENAI_API_BASE=https://apis.opengateway.ai/v1
export OPENAI_API_KEY="$OPENGATEWAY_API_KEY"
aider --model openai/deepseek/deepseek-v4.1-flash-ultrafast
```

Sources: [Aider OpenAI-compatible setup](https://aider.chat/docs/llms/openai-compat.html), [Aider YAML configuration](https://aider.chat/docs/config/aider_conf.html).

## Goose

Use the OpenAI provider. Goose keeps user settings in `~/.config/goose/config.yaml` (macOS/Linux) or `%APPDATA%\Block\goose\config\config.yaml` (Windows). The following environment overrides avoid editing it; don't put API keys in `config.yaml`. Goose expects a host and a request path rather than a single `/v1` base URL.

```sh
export GOOSE_PROVIDER=openai
export GOOSE_MODEL=deepseek/deepseek-v4.1-flash-ultrafast
export OPENAI_HOST=https://apis.opengateway.ai
export OPENAI_BASE_PATH=v1/chat/completions
export OPENAI_API_KEY="$OPENGATEWAY_API_KEY"
```

Sources: [Goose provider configuration](https://github.com/block/goose/blob/main/documentation/docs/getting-started/providers.md), [Goose config paths and overrides](https://github.com/block/goose/blob/main/documentation/docs/guides/config-files.md).

## Crush

In the user `~/.config/crush/crushrc` (or `$XDG_CONFIG_HOME/crush/crushrc`), add the provider and model. Crush splits the provider prefix at the first slash; the model ID retains `deepseek/`. The numeric flag below sets the context window; update it from the catalog if needed.

```bash
provider add opengateway --type completions \
  --base-url "https://apis.opengateway.ai/v1" \
  --api-key "$OPENGATEWAY_API_KEY"
model add opengateway/deepseek/deepseek-v4.1-flash-ultrafast \
  --name "OpenGateway UltraFast" --context-window 1000000
model large opengateway/deepseek/deepseek-v4.1-flash-ultrafast
```

Sources: [Crush configuration paths](https://crush.charm.land/configuration/), [custom providers](https://crush.charm.land/providers/custom/), [provider and model command reference](https://github.com/charmbracelet/crush/blob/main/docs/providers/06-reference.md).

## Zed

Open the user `settings.json` with `zed: open settings` (default Unix path: `~/.config/zed/settings.json`). Configure an OpenAI-compatible endpoint, then enter the key in **Agent Settings → LLM Providers**, not in the JSON. Alternatively, start Zed with `OPENGATEWAY_API_KEY` in its environment, the key variable derived from the provider name `opengateway`.

```json
{
  "language_models": {
    "openai_compatible": {
      "opengateway": {
        "api_url": "https://apis.opengateway.ai/v1",
        "available_models": [
          { "name": "deepseek/deepseek-v4.1-flash-ultrafast", "max_tokens": 1000000 }
        ]
      }
    }
  }
}
```

Sources: [Zed API access](https://zed.dev/docs/ai/use-api-access#openai-compatible), [Zed settings](https://zed.dev/docs/configuring-zed).

## Qwen Code

Use `~/.qwen/settings.json`. Launch with `OPENGATEWAY_API_KEY` in the environment and select the entry with `/model`.

```json
{
  "modelProviders": {
    "openai": [
      {
        "id": "deepseek/deepseek-v4.1-flash-ultrafast",
        "envKey": "OPENGATEWAY_API_KEY",
        "baseUrl": "https://apis.opengateway.ai/v1"
      }
    ]
  }
}
```

Sources: [Qwen Code model provider fields](https://qwenlm.github.io/qwen-code-docs/en/users/configuration/model-providers/), [Qwen Code settings path](https://qwenlm.github.io/qwen-code-docs/en/users/configuration/settings/).

## OpenHands CLI

The CLI keeps user settings in `~/.openhands/agent_settings.json`. To override them for one process, use the documented environment variables and `--override-with-envs`. The first `openai/` selects the compatibility adapter.

```sh
export LLM_API_KEY="$OPENGATEWAY_API_KEY"
export LLM_BASE_URL=https://apis.opengateway.ai/v1
export LLM_MODEL=openai/deepseek/deepseek-v4.1-flash-ultrafast
openhands --override-with-envs
```

Sources: [OpenHands CLI settings and flags](https://docs.openhands.dev/openhands/usage/cli/command-reference), [OpenHands compatible model IDs](https://docs.openhands.dev/openhands/usage/llms/local-llms).

## Hermes Agent

In the active Hermes profile's `config.yaml` (`$HERMES_HOME/config.yaml` when set; otherwise `~/.hermes/config.yaml`), define a named provider and select it. Set `OPENGATEWAY_API_KEY` in that profile's private `.env` or in the process environment. The custom endpoint wizard under `hermes model` also supports configuring an endpoint without editing the YAML directly.

```yaml
model:
  default: deepseek/deepseek-v4.1-flash-ultrafast
  provider: opengateway
providers:
  opengateway:
    api: https://apis.opengateway.ai/v1
    key_env: OPENGATEWAY_API_KEY
    transport: chat_completions
```

Sources: [Hermes provider settings](https://hermes-agent.nousresearch.com/docs/integrations/providers), [Hermes configuration and profile paths](https://hermes-agent.nousresearch.com/docs/user-guide/configuration).

## GitHub Copilot in VS Code (BYOK)

Open the **Language Models** editor and select **Add Models → Custom Endpoint**. Enter a group name and open the resulting `chatLanguageModels.json` from the editor (the path follows the VS Code profile). Use VS Code's key prompt to store the value of `OPENGATEWAY_API_KEY`; `${input:...}` is a VS Code secret reference, not shell interpolation. A custom endpoint needs the full request URL. The example budgets are below the gateway's advertised limits; raise them only after checking the catalog and tool compatibility.

```json
[
  {
    "name": "OpenGateway",
    "vendor": "customendpoint",
    "apiKey": "${input:openGatewayApiKey}",
    "apiType": "chat-completions",
    "models": [
      {
        "id": "deepseek/deepseek-v4.1-flash-ultrafast",
        "name": "OpenGateway UltraFast",
        "url": "https://apis.opengateway.ai/v1/chat/completions",
        "toolCalling": true,
        "maxInputTokens": 128000,
        "maxOutputTokens": 16384
      }
    ]
  }
]
```

Source: [VS Code Custom Endpoint BYOK configuration](https://code.visualstudio.com/docs/agent-customization/model-providers).

## Kimi CLI

In `~/.kimi/config.toml`, use the documented `openai_legacy` adapter. Set `default_model` at the top level. The documented example uses `api_key` in the private user file; replace the placeholder with the value of `OPENGATEWAY_API_KEY`, not the variable name, and don't commit the file.

```toml
default_model = "opengateway-ultrafast"

[providers.opengateway]
type = "openai_legacy"
base_url = "https://apis.opengateway.ai/v1"
api_key = "<OpenGateway key>"

[models.opengateway-ultrafast]
provider = "opengateway"
model = "deepseek/deepseek-v4.1-flash-ultrafast"
max_context_size = 1000000
```

Sources: [Kimi CLI config file and models](https://moonshotai.github.io/kimi-cli/en/configuration/config-files.html), [Kimi CLI provider types](https://moonshotai.github.io/kimi-cli/en/configuration/providers.html).

## Pi

In `~/.pi/agent/models.json` (or `models.json` under `$PI_CODING_AGENT_DIR`), define a compatible endpoint. Open `/model` to reload the file and select the entry.

```json
{
  "providers": {
    "opengateway": {
      "baseUrl": "https://apis.opengateway.ai/v1",
      "api": "openai-completions",
      "apiKey": "$OPENGATEWAY_API_KEY",
      "models": [{ "id": "deepseek/deepseek-v4.1-flash-ultrafast" }]
    }
  }
}
```

Sources: [Pi compatible endpoint configuration](https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/models.md#configure-a-compatible-endpoint), [Pi configuration paths](https://github.com/badlogic/pi-mono/blob/main/packages/coding-agent/docs/configuration.md#agent-directory).

## Not covered yet

- **Gemini CLI:** The [documented base URL override](https://geminicli.com/docs/reference/configuration) is for the Gemini API, not the OpenAI-compatible or Anthropic routes shown here.
- **Windsurf / Devin Desktop:** No direct OpenGateway setup is documented in the [upstream model instructions](https://docs.devin.ai/desktop/models).
- **Cursor:** The [former BYOK docs](https://cursor.com/docs/settings/api-keys) redirect to another product's docs. The [Cursor community forum](https://forum.cursor.com/t/the-custom-override-of-the-openai-base-url-is-unusable/152675) mentions an override, but this guide does not treat it as a verified OpenGateway setup.
