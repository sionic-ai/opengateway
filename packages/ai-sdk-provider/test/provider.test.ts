import { embed, generateImage, generateText, streamText } from 'ai';
import { afterEach, expect, it, vi } from 'vitest';
import opengateway, { createOpenGateway } from '../src/index.js';

const chatId = 'openai/gpt-5-mini';
const completion = {
  id: 'chatcmpl-mock',
  created: 1,
  model: chatId,
  choices: [{ index: 0, message: { role: 'assistant', content: 'hello' }, finish_reason: 'stop' }],
};

function mockFetch(response: () => Response = () => Response.json(completion)) {
  return vi.fn<typeof fetch>(async () => response());
}

afterEach(() => {
  vi.unstubAllEnvs();
  vi.unstubAllGlobals();
});

it('uses the default chat endpoint and reads the API key from the environment', async () => {
  vi.stubEnv('OPENGATEWAY_API_KEY', 'test-key');
  const fetch = mockFetch();
  vi.stubGlobal('fetch', fetch);

  const result = await generateText({ model: opengateway(chatId), prompt: 'Hi', maxRetries: 0 });
  expect(result.text).toBe('hello');
  expect(fetch).toHaveBeenCalledTimes(1);
  const [url, init] = fetch.mock.calls[0]!;
  expect(url).toBe('https://apis.opengateway.ai/v1/chat/completions');
  expect(new Headers(init?.headers).get('authorization')).toBe('Bearer test-key');
  expect(JSON.parse(String(init?.body))).not.toHaveProperty('extra');
});

it('serializes ordered model fallbacks under extra.fallbacks', async () => {
  const fetch = mockFetch();
  const provider = createOpenGateway({ apiKey: 'test-key', fetch });
  const fallbacks = ['anthropic/claude-sonnet-4-6', 'google/gemini-3.5-flash'];

  await generateText({ model: provider.chatModel(chatId, { fallbacks }), prompt: 'Hi', maxRetries: 0 });

  const body = JSON.parse(String(fetch.mock.calls[0]?.[1]?.body));
  expect(body.model).toBe(chatId);
  expect(body.extra).toEqual({ fallbacks });
  expect(body).not.toHaveProperty('fallbacks');
});

it('streams text with the same fallback body shape', async () => {
  const event = (delta: object, finish_reason: string | null = null) =>
    `data: ${JSON.stringify({ id: 'mock', model: chatId, choices: [{ index: 0, delta, finish_reason }] })}\n\n`;
  const fetch = mockFetch(() => new Response(
    event({ role: 'assistant', content: 'hel' }) + event({ content: 'lo' }) + event({}, 'stop') + 'data: [DONE]\n\n',
    { headers: { 'content-type': 'text/event-stream' } },
  ));
  const provider = createOpenGateway({ apiKey: 'test-key', fetch });
  const fallbacks = ['anthropic/claude-sonnet-4-6'];
  const result = streamText({ model: provider(chatId, { fallbacks }), prompt: 'Hi', maxRetries: 0 });

  const chunks = [];
  for await (const chunk of result.textStream) chunks.push(chunk);
  expect(chunks).toEqual(['hel', 'lo']);
  expect(JSON.parse(String(fetch.mock.calls[0]?.[1]?.body))).toMatchObject({ stream: true, extra: { fallbacks } });
});

it('appends UltraFast and Eco suffixes without calling the gateway', () => {
  const fetch = mockFetch();
  const provider = createOpenGateway({ fetch });
  const base = 'deepseek/' + 'deepseek-v4.1-flash';
  expect(opengateway.ultrafast(base)).toBe('deepseek/deepseek-v4.1-flash-ultrafast');
  expect(provider.eco(base)).toBe('deepseek/deepseek-v4.1-flash-eco');
  expect(fetch).not.toHaveBeenCalled();
});

it('uses the embedding endpoint with the explicit key and base URL', async () => {
  vi.stubEnv('OPENGATEWAY_API_KEY', 'unused-key');
  const fetch = mockFetch(() => Response.json({ data: [{ embedding: [0.25, 0.5] }] }));
  const provider = createOpenGateway({ apiKey: 'test-key', baseURL: 'https://proxy.example/v1/', fetch });
  const model = 'sionic-ai/comsat-embed-ko-8b-preview';
  const result = await embed({ model: provider.embeddingModel(model), value: 'Hi', maxRetries: 0 });
  expect(result.embedding).toEqual([0.25, 0.5]);
  const [url, init] = fetch.mock.calls[0]!;
  expect(url).toBe('https://proxy.example/v1/embeddings');
  expect(new Headers(init?.headers).get('authorization')).toBe('Bearer test-key');
  expect(JSON.parse(String(init?.body))).toMatchObject({ model });
});

it('uses the image generation endpoint', async () => {
  const fetch = mockFetch(() => Response.json({ data: [{ b64_json: 'aGVsbG8=' }] }));
  const provider = createOpenGateway({ apiKey: 'test-key', fetch });
  const model = 'openai/gpt-image-2.6-flare';
  const result = await generateImage({ model: provider.imageModel(model), prompt: 'A sunset', maxRetries: 0 });
  expect(result.image.base64).toBe('aGVsbG8=');
  const [url, init] = fetch.mock.calls[0]!;
  expect(url).toBe('https://apis.opengateway.ai/v1/images/generations');
  expect(JSON.parse(String(init?.body))).toMatchObject({ model });
});
