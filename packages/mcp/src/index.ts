#!/usr/bin/env node
import { McpServer } from '@modelcontextprotocol/sdk/server/mcp.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import type { CallToolResult } from '@modelcontextprotocol/sdk/types.js';
import { z } from 'zod';
import { createCatalog, filterModels, filterSchema, nearestModelIds } from './catalog.js';
import { decide, decisionSchema } from './decisions.js';

const server = new McpServer({ name: 'opengateway', version: '0.1.0' });
const baseUrl = process.env.OPENGATEWAY_BASE_URL || 'https://apis.opengateway.ai/v1';
const catalog = createCatalog(baseUrl);
const catalogAnnotations = { readOnlyHint: true, openWorldHint: true };

function jsonResult(data: Record<string, unknown>): CallToolResult {
  return { structuredContent: data, content: [{ type: 'text', text: JSON.stringify(data) }] };
}

function toolError(error: string, suggestions?: string[]): CallToolResult {
  return {
    isError: true,
    structuredContent: { error, ...(suggestions && { suggestions }) },
    content: [{ type: 'text', text: suggestions?.length ? `${error} Closest IDs: ${suggestions.join(', ')}` : error }],
  };
}

async function withToolError(run: () => Promise<CallToolResult>): Promise<CallToolResult> {
  try {
    return await run();
  } catch (error) {
    return toolError(error instanceof Error ? error.message : 'OpenGateway tool failed.');
  }
}

server.registerTool('list_models', {
  description: 'List OpenGateway models with optional filters and USD prices per million tokens. No API key needed.',
  inputSchema: filterSchema,
  annotations: catalogAnnotations,
}, (input) => withToolError(async () => jsonResult({ models: filterModels(await catalog(), input) })));

server.registerTool('get_model', {
  description: 'Get the full OpenGateway catalog entry for an exact model ID. No API key needed.',
  inputSchema: z.object({ id: z.string().min(1) }),
  annotations: catalogAnnotations,
}, ({ id }) => withToolError(async () => {
  const models = await catalog();
  const model = models.find((entry) => entry.id === id);
  return model ? jsonResult(model) : toolError(`Model ${JSON.stringify(id)} is not in catalog.`, nearestModelIds(models, id));
}));

server.registerTool('decide', {
  description: 'Submit evidence and typed questions to the OpenGateway Decisions API. Requires OPENGATEWAY_API_KEY and may incur charges.',
  inputSchema: decisionSchema,
  annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: false, openWorldHint: true },
}, (input) => withToolError(async () => jsonResult(await decide(baseUrl, process.env.OPENGATEWAY_API_KEY, input))));

try {
  await server.connect(new StdioServerTransport());
} catch (error) {
  console.error('Could not start OpenGateway MCP server.', error);
  process.exitCode = 1;
}
