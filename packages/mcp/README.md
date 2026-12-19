# OpenGateway MCP server

A local stdio MCP server for discovering OpenGateway models and requesting typed decisions. It does not expose chat completion tools.

## Install

Needs Node.js 22.12 or later. Download the single-file server from the latest release; no npm install:

```sh
mkdir -p ~/.opengateway
curl -fsSL https://github.com/sionic-ai/opengateway/releases/latest/download/opengateway-mcp.mjs \
  -o ~/.opengateway/opengateway-mcp.mjs
```

Each release also has `opengateway-mcp.mjs.sha256`. Re-run the same command to update.

The server speaks MCP on stdout and is meant to be launched by your MCP host, not run by hand. Hosts below take `node` as the command and the file as its argument. JSON and TOML configs do not expand `~`, so write the absolute path (`echo ~/.opengateway/opengateway-mcp.mjs` prints it).

### Claude Code

[Official Claude Code MCP documentation](https://code.claude.com/docs/en/mcp#option-3-add-a-local-stdio-server)

```sh
claude mcp add opengateway -- node ~/.opengateway/opengateway-mcp.mjs
```

### Codex

[Official Codex MCP documentation](https://developers.openai.com/codex/mcp#configure-with-configtoml). Codex uses TOML, not JSON. Add to `~/.codex/config.toml` or, in a trusted project, `.codex/config.toml`:

```toml
[mcp_servers.opengateway]
command = "node"
args = ["/absolute/path/to/.opengateway/opengateway-mcp.mjs"]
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
        "command": ["node", "/absolute/path/to/.opengateway/opengateway-mcp.mjs"]
      }
    }
  }
}
```

### From a checkout

`npm ci && npm run bundle` in `packages/mcp` writes the same file to `bundle/opengateway-mcp.mjs`. `npm run build` gives the unbundled `dist/index.js`, which needs `node_modules` next to it. The package is not published to npm.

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

To release, push a tag `mcp-vX.Y.Z`. The `MCP Release` workflow tests and bundles it and uploads `opengateway-mcp.mjs` with its sha256 as a workflow artifact. Attach both to the release with `gh release create mcp-vX.Y.Z opengateway-mcp.mjs opengateway-mcp.mjs.sha256`.
