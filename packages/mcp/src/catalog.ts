import { z } from 'zod';
import { endpointUrl, requestJson } from './http.js';

const priceSchema = z.union([z.string(), z.number()]).nullish();
const modelSchema = z.looseObject({
  id: z.string(),
  status: z.string().optional(),
  endpoints: z.array(z.string()),
  modalities: z.looseObject({ input: z.array(z.string()), output: z.array(z.string()) }),
  context_window: z.number().nullish(),
  pricing: z.looseObject({ prompt: priceSchema, completion: priceSchema, input_cache_read: priceSchema }).nullish(),
});
const catalogSchema = z.union([z.object({ data: z.array(modelSchema) }), z.array(modelSchema)]);
export type Model = z.infer<typeof modelSchema>;

export const filterSchema = z.object({
  endpoint: z.string().min(1).optional().describe('An endpoint such as embeddings or images_generations.'),
  input_modality: z.string().min(1).optional(),
  output_modality: z.string().min(1).optional(),
  min_context: z.number().int().nonnegative().optional().describe('Minimum advertised context window in tokens.'),
  max_completion_price_per_mtok: z.number().nonnegative().optional().describe('Maximum catalog completion price in USD per million tokens.'),
  include_deprecated: z.boolean().optional().describe('Include deprecated models (default false). Retired models are never listed.'),
});

function perMillion(amount: z.infer<typeof priceSchema>) {
  if (amount == null) return null;
  // Shift the decimal exponent before parsing, to avoid an extra floating-point rounding step.
  const match = /^([0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:e([+-]?[0-9]+))?$/i.exec(String(amount));
  if (!match) return null;
  const scaled = Number(`${match[1]}e${Number(match[2] ?? 0) + 6}`);
  return Number.isFinite(scaled) ? scaled : null;
}

export function filterModels(models: Model[], filters: z.infer<typeof filterSchema>) {
  return models
    .filter((model) => {
      const status = model.status ?? 'active';
      return (status === 'active' || (filters.include_deprecated && status === 'deprecated')) &&
        (!filters.endpoint || model.endpoints.includes(filters.endpoint)) &&
        (!filters.input_modality || model.modalities.input.includes(filters.input_modality)) &&
        (!filters.output_modality || model.modalities.output.includes(filters.output_modality)) &&
        (filters.min_context === undefined || (model.context_window != null && model.context_window >= filters.min_context));
    })
    .map(({ id, endpoints, modalities, context_window, pricing }) => ({
      id, endpoints, modalities, context_window: context_window ?? null,
      pricing_per_mtok: {
        prompt: perMillion(pricing?.prompt),
        completion: perMillion(pricing?.completion),
        input_cache_read: perMillion(pricing?.input_cache_read),
      },
    }))
    .filter(({ pricing_per_mtok: { completion } }) => filters.max_completion_price_per_mtok === undefined ||
      (completion !== null && completion <= filters.max_completion_price_per_mtok));
}

const CACHE_TTL_MS = 5 * 60_000;

export function createCatalog(baseUrl: string, fetcher = fetch, now = Date.now) {
  let cached: { entries: Model[]; expiresAt: number } | undefined;
  let pending: Promise<Model[]> | undefined;

  async function refresh() {
    const body = await requestJson(fetcher, endpointUrl(baseUrl, 'models'), 'GET /v1/models', { method: 'GET' });
    const parsed = catalogSchema.safeParse(body);
    if (!parsed.success) throw new Error('OpenGateway GET /v1/models returned an invalid catalog.');
    const entries = Array.isArray(parsed.data) ? parsed.data : parsed.data.data;
    cached = { entries, expiresAt: now() + CACHE_TTL_MS };
    return entries;
  }

  return async () => {
    if (cached && now() < cached.expiresAt) return cached.entries;
    pending ??= refresh().finally(() => { pending = undefined; });
    return pending;
  };
}

function editDistance(a: string, b: string) {
  const row = Array.from({ length: b.length + 1 }, (_, i) => i);
  for (let i = 1; i <= a.length; i++) {
    let diagonal = row[0];
    row[0] = i;
    for (let j = 1; j <= b.length; j++) {
      const above = row[j];
      row[j] = Math.min(row[j - 1] + 1, above + 1, diagonal + Number(a[i - 1] !== b[j - 1]));
      diagonal = above;
    }
  }
  return row[b.length];
}

export function nearestModelIds(models: Model[], query: string) {
  const normalized = query.toLowerCase();
  return models
    .map(({ id }) => ({ id, distance: editDistance(normalized, id.toLowerCase()) }))
    .sort((a, b) => a.distance - b.distance || a.id.localeCompare(b.id))
    .slice(0, 5)
    .map(({ id }) => id);
}
