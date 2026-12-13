# OpenGateway MCP server

A local stdio MCP server for discovering OpenGateway models and requesting typed decisions. It does not expose chat completion tools.

## Run from this checkout (unpublished)

Use Node.js 22.12 or later. From the repository root:

```sh
cd packages/mcp
npm ci
npm run build
```

In your MCP host, use `node` as the command and `/absolute/path/to/opengateway/packages/mcp/dist/index.js` as the single argument. The process speaks MCP on stdout and is intended to be launched by the host, not used as an interactive shell command.

## Host setup (after npm publish)

`@opengateway/mcp` is **not published**. Use the checkout instructions above today. The future package entry point is `opengateway-mcp`.

### Claude Code

[Official Claude Code MCP documentation](https://code.claude.com/docs/en/mcp#option-3-add-a-local-stdio-server)

```sh
claude mcp add opengateway -- npx -y @opengateway/mcp
```

### Cursor

[Official Cursor MCP documentation](https://cursor.com/docs/context/mcp). Add to `.cursor/mcp.json` in your project or `~/.cursor/mcp.json` for your user:

```json
{
  "mcpServers": {
    "opengateway": {
      "command": "npx",
      "args": ["-y", "@opengateway/mcp"]
    }
  }
}
```

### Codex

[Official Codex MCP documentation](https://developers.openai.com/codex/mcp#configure-with-configtoml). Codex uses TOML, not JSON. Add to `~/.codex/config.toml` or, in a trusted project, `.codex/config.toml`:

```toml
[mcp_servers.opengateway]
command = "npx"
args = ["-y", "@opengateway/mcp"]
```

To forward `OPENGATEWAY_API_KEY` from the Codex environment, add `env_vars = ["OPENGATEWAY_API_KEY"]` in that table.

### OpenCode

[Official OpenCode MCP documentation](https://opencode.ai/docs/mcp-servers/#config). Add to `opencode.json` (v2):

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "opengateway": {
        "type": "local",
        "command": ["npx", "-y", "@opengateway/mcp"]
      }
    }
  }
}
```

## Tools

| Tool | Input and result |
| --- | --- |
| `list_models` | Optional `endpoint`, `input_modality`, `output_modality`, `min_context`, `max_completion_price_per_mtok`, and `include_deprecated` (default `false`). Filters are combined. Returns `{ "models": [...] }` with IDs, endpoints, modalities, context windows, and `pricing_per_mtok` in USD. Unknown context windows and token prices are `null`. A zero token price does not imply that non-token charges are zero. Retired entries are never listed. |
| `get_model` | Exact `id` to look up. Returns the complete public catalog entry, including its original pricing fields and units. Unknown IDs yield an error with up to five suggestions. |
| `decide` | Accepts a [Decisions API request](../../skills/opengateway-decisions/references/decisions-api.md) and returns the response as-is. Requires `OPENGATEWAY_API_KEY` and can incur charges. |

The catalog tools share a five-minute in-memory cache of the public `GET /v1/models` response and do not send a key. To enable `decide`, use your host's MCP environment settings to pass `OPENGATEWAY_API_KEY` to the local process. Do not commit the key to a project configuration. `OPENGATEWAY_BASE_URL` optionally overrides the API base (default `https://apis.opengateway.ai/v1`); include the `/v1` prefix and use only trusted URLs, since `decide` sends the key there.

## Development

```sh
npm ci
npm run typecheck
npm test
npm run build
```

Tests use fixture data and a loopback fixture server; no OpenGateway API key is needed.
