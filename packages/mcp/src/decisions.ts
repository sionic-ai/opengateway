import { z } from 'zod';
import { endpointUrl, requestJson } from './http.js';

const jsonObject = z.record(z.string(), z.json());
const textOrStructured = z.union([z.string(), jsonObject, z.array(z.json())]);
const question = z.discriminatedUnion('type', [
  z.object({
    type: z.literal('noul'),
    instructions: textOrStructured.optional(),
    criteria: z.strictObject({ true: z.string(), false: z.string() }).optional(),
  }).refine(({ instructions, criteria }) => instructions !== undefined || criteria !== undefined, {
    message: 'A noul question needs instructions or true/false criteria.',
  }),
  z.object({
    type: z.literal('choice'),
    instructions: textOrStructured,
    criteria: z.record(z.string(), z.string()).refine((options) => Object.keys(options).length >= 2, {
      message: 'Choice criteria must define at least two options.',
    }),
  }),
  z.object({
    type: z.literal('score'),
    instructions: textOrStructured,
    criteria: z.array(z.string()).min(2),
  }),
]);

export const decisionSchema = z.object({
  model: z.string().min(1).describe('A model ID that supports the decisions endpoint.'),
  state: textOrStructured.describe('Evidence to judge: a string, an object, or an array.'),
  questions: z.record(z.string(), question).refine((questions) => {
    const count = Object.keys(questions).length;
    return count >= 1 && count <= 64;
  }, { message: 'Provide 1 to 64 named questions.' }),
  images: z.array(z.string()).max(8).optional().describe('Base64 or data URLs; requires an image-capable decisions model.'),
  extra: z.object({
    fallbacks: z.array(z.string()).optional().describe('Decision model IDs in fallback order.'),
    debug: z.array(z.enum(['normalizations', 'deprecations', 'routing'])).optional(),
  }).optional(),
});

export async function decide(baseUrl: string, apiKey: string | undefined, input: z.infer<typeof decisionSchema>) {
  if (!apiKey?.trim()) throw new Error('Set OPENGATEWAY_API_KEY in the MCP server environment to use decide.');
  const body = await requestJson(fetch, endpointUrl(baseUrl, 'decisions'), 'POST /v1/decisions', {
    method: 'POST',
    headers: { Authorization: `Bearer ${apiKey}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(input),
  });
  const result = jsonObject.safeParse(body);
  if (!result.success) throw new Error('OpenGateway POST /v1/decisions returned an invalid response object.');
  return result.data;
}
