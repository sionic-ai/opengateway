import { readFileSync } from 'node:fs';
import { expect, test, vi } from 'vitest';
import { createCatalog, filterModels, nearestModelIds, type Model } from '../src/catalog.js';

const fixture: { data: Model[] } = JSON.parse(readFileSync(new URL('./fixtures/models.json', import.meta.url), 'utf8'));
const model = (id: string) => fixture.data.find((entry) => entry.id === id)!;
const embedding = 'sionic-ai/comsat-embed-ko-8b-preview';
const video = 'minimax/MiniMax-H3';
const image = 'google/gemini-3.1-flash-image';

test('combines all five filters and converts USD per token into USD per million tokens', () => {
  expect(filterModels(fixture.data, {
    endpoint: 'images_generations', input_modality: 'image', output_modality: 'image',
    min_context: 65536, max_completion_price_per_mtok: 3,
  })).toEqual([{
    id: image, endpoints: ['images_generations', 'images_edits'],
    modalities: { input: ['text', 'image'], output: ['image'] }, context_window: 65536,
    pricing_per_mtok: { prompt: 0.5, completion: 3, input_cache_read: 0.05 },
  }]);
  expect(filterModels(fixture.data, { endpoint: 'videos', min_context: 0 })).toEqual([]);
});

test('uses null for missing prices or context and does not mistake a missing price for zero', () => {
  const noPrice = { ...model(video), pricing: undefined };
  expect(filterModels([noPrice], {})[0]).toMatchObject({
    context_window: null, pricing_per_mtok: { prompt: null, completion: null, input_cache_read: null },
  });
  expect(filterModels([noPrice], { max_completion_price_per_mtok: 0 })).toEqual([]);
  expect(filterModels(fixture.data, { endpoint: 'embeddings', max_completion_price_per_mtok: 0 })[0].id).toBe(embedding);
});

test('includes deprecated only on request and never lists retired entries', () => {
  const entries = [{ ...model(video), status: 'deprecated' }, { ...model(image), status: 'retired' }, model(embedding)];
  expect(filterModels(entries, {}).map((entry) => entry.id)).toEqual([embedding]);
  expect(filterModels(entries, { include_deprecated: true }).map((entry) => entry.id)).toEqual([video, embedding]);
});

test('ranks five model ID suggestions by resemblance', () => {
  const ids = nearestModelIds(fixture.data, embedding.slice(0, -1));
  expect(ids).toHaveLength(5);
  expect(ids[0]).toBe(embedding);
});

test('shares an unauthenticated GET for five minutes, including concurrent callers', async () => {
  let now = 0;
  const fetcher = vi.fn(async (_url: Parameters<typeof fetch>[0], _init?: RequestInit) => Response.json(fixture));
  const catalog = createCatalog('http://127.0.0.1/v1/', fetcher, () => now);
  await Promise.all([catalog(), catalog()]);
  now = 299_999;
  await catalog();
  expect(fetcher).toHaveBeenCalledTimes(1);
  expect(fetcher).toHaveBeenCalledWith('http://127.0.0.1/v1/models', expect.objectContaining({ method: 'GET' }));
  expect(new Headers(fetcher.mock.calls[0][1]?.headers).has('authorization')).toBe(false);
  now = 300_000;
  await catalog();
  expect(fetcher).toHaveBeenCalledTimes(2);
});

test('does not cache failed catalog requests', async () => {
  const fetcher = vi.fn().mockResolvedValueOnce(new Response(null, { status: 503 })).mockResolvedValueOnce(Response.json(fixture));
  const catalog = createCatalog('http://127.0.0.1/v1', fetcher);
  await expect(catalog()).rejects.toThrow('503');
  await expect(catalog()).resolves.toEqual(fixture.data);
});
