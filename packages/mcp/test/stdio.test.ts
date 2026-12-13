import { once } from 'node:events';
import { readFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { fileURLToPath } from 'node:url';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { afterAll, beforeAll, expect, test } from 'vitest';

const fixtureText = readFileSync(new URL('./fixtures/models.json', import.meta.url), 'utf8');
const fixture: { data: { id: string }[] } = JSON.parse(fixtureText);
const embedding = 'sionic-ai/comsat-embed-ko-8b-preview';
const decision = {
  model: 'sionic-ai/decider-4b', state: { ticket: ['Checkout shows a blank screen.'] },
  questions: {
    bug: { type: 'noul', criteria: { true: 'broken', false: 'working' } },
    team: { type: 'choice', instructions: { field: 'ticket' }, criteria: { billing: 'money', support: 'other' } },
    urgency: { type: 'score', instructions: ['Rate `ticket`.'], criteria: ['later', 'now'] },
  },
  extra: { fallbacks: ['sionic-ai/decider-4b'], debug: ['routing'] },
};
const answer = {
  model: decision.model,
  answers: {
    bug: { type: 'noul', noul: 0.96 },
    team: { type: 'choice', choice: 'billing', probabilities: { billing: 0.78, support: 0.22 }, confidence: 0.67 },
    urgency: { type: 'score', score: 0.9, legend: { '0': 'later', '1': 'now' }, probabilities: { '0': 0.1, '1': 0.9 }, confidence: 0.8 },
  },
  usage: { input_tokens: 214, output_tokens: 0, total_tokens: 214 },
};
const reads: (string | undefined)[] = [];
const posts: { authorization: string | undefined; contentType: string | undefined; body: unknown }[] = [];
const http = createServer(async (req, res) => {
  if (req.method === 'GET' && req.url === '/v1/models') {
    reads.push(req.headers.authorization);
    res.writeHead(200, { 'Content-Type': 'application/json' }).end(fixtureText);
  } else if (req.method === 'POST' && req.url === '/v1/decisions') {
    const chunks: Buffer[] = [];
    for await (const chunk of req) chunks.push(chunk);
    const body = JSON.parse(Buffer.concat(chunks).toString('utf8'));
    posts.push({ authorization: req.headers.authorization, contentType: req.headers['content-type'], body });
    if (body.state === 'fixture rejects this') {
      res.writeHead(401).end(JSON.stringify({ error: { message: req.headers.authorization } }));
    } else {
      res.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify(answer));
    }
  } else {
    res.writeHead(404).end();
  }
});
let base: string;
beforeAll(async () => {
  http.listen(0, '127.0.0.1');
  await once(http, 'listening');
  const address = http.address();
  if (typeof address !== 'object' || !address) throw new Error('Fixture needs a TCP address');
  base = `http://127.0.0.1:${address.port}/v1`;
});
afterAll(() => new Promise<void>((resolve, reject) => http.close((error) => error ? reject(error) : resolve())));

async function withClient(key: string, run: (client: Client) => Promise<void>) {
  const client = new Client({ name: 'fixture-test', version: '0.1.0' });
  const transport = new StdioClientTransport({
    command: process.execPath,
    args: [fileURLToPath(new URL('../dist/index.js', import.meta.url))],
    env: { OPENGATEWAY_BASE_URL: base, OPENGATEWAY_API_KEY: key },
  });
  try {
    await client.connect(transport, { timeout: 3_000 });
    await run(client);
  } finally {
    await client.close();
  }
}

test('lists exactly three tools over stdio, filters the public catalog, and returns an unmodified entry', async () => {
  await withClient('', async (client) => {
    const list = await client.listTools();
    expect(list.tools.map(({ name }) => name).sort()).toEqual(['decide', 'get_model', 'list_models']);
    expect(list.tools.find(({ name }) => name === 'decide')?.annotations?.readOnlyHint).toBe(false);
    const result = await client.callTool({ name: 'list_models', arguments: { endpoint: 'embeddings' } });
    expect(result.structuredContent).toEqual({ models: [expect.objectContaining({ id: embedding })] });
    const get = await client.callTool({ name: 'get_model', arguments: { id: embedding } });
    expect(get.structuredContent).toEqual(fixture.data.find(({ id }) => id === embedding));
    const missing = await client.callTool({ name: 'get_model', arguments: { id: embedding.slice(0, -1) } });
    expect(missing.isError).toBe(true);
    expect(missing.structuredContent).toMatchObject({ error: expect.stringContaining('not in catalog'), suggestions: expect.arrayContaining([embedding]) });
    expect(missing.structuredContent).toHaveProperty('suggestions', expect.any(Array));
    expect((missing.structuredContent as { suggestions: string[] }).suggestions).toHaveLength(5);
    expect(reads).toEqual([undefined]);
  });
});

test('decide returns a key error without calling upstream or stopping the MCP server', async () => {
  await withClient('', async (client) => {
    const before = posts.length;
    const result = await client.callTool({ name: 'decide', arguments: decision });
    expect(result.isError).toBe(true);
    expect(result.content).toEqual([{ type: 'text', text: expect.stringContaining('OPENGATEWAY_API_KEY') }]);
    expect(posts).toHaveLength(before);
    expect((await client.listTools()).tools).toHaveLength(3);
  });
});

test('decide forwards the Decisions API shape with bearer auth and returns its response verbatim', async () => {
  await withClient('fixture-only', async (client) => {
    const result = await client.callTool({ name: 'decide', arguments: decision });
    expect(result.isError).not.toBe(true);
    expect(result.structuredContent).toEqual(answer);
    expect(posts.at(-1)).toEqual({ authorization: 'Bearer fixture-only', contentType: 'application/json', body: decision });
  });
});

test('decide rejects invalid questions before POST and does not echo upstream error bodies', async () => {
  await withClient('fixture-only', async (client) => {
    const before = posts.length;
    const invalid = await client.callTool({ name: 'decide', arguments: { ...decision, questions: { a: { type: 'noul' } } } });
    expect(invalid.isError).toBe(true);
    expect(posts).toHaveLength(before);
    const denied = await client.callTool({ name: 'decide', arguments: { ...decision, state: 'fixture rejects this' } });
    expect(denied.isError).toBe(true);
    expect(denied.content).toEqual([{ type: 'text', text: expect.stringContaining('401') }]);
    expect(JSON.stringify(denied)).not.toContain('fixture-only');
  });
});
