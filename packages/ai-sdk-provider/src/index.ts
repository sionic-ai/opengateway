import { createOpenAICompatible } from '@ai-sdk/openai-compatible';
import type { OpenAICompatibleProviderSettings } from '@ai-sdk/openai-compatible';
import { loadApiKey } from '@ai-sdk/provider-utils';

export interface OpenGatewayOptions {
  apiKey?: string;
  baseURL?: string;
  headers?: Record<string, string>;
  fetch?: OpenAICompatibleProviderSettings['fetch'];
}

export interface OpenGatewayChatSettings {
  fallbacks?: string[];
}

export function createOpenGateway(options: OpenGatewayOptions = {}) {
  const createCompatible = (transformRequestBody?: OpenAICompatibleProviderSettings['transformRequestBody']) =>
    createOpenAICompatible({
      name: 'opengateway',
      baseURL: options.baseURL ?? 'https://apis.opengateway.ai/v1',
      apiKey: () => loadApiKey({
        apiKey: options.apiKey,
        environmentVariableName: 'OPENGATEWAY_API_KEY',
        description: 'OpenGateway',
      }),
      headers: options.headers,
      fetch: options.fetch,
      transformRequestBody,
    });
  const compatible = createCompatible();

  const chatModel = (modelId: string, settings?: OpenGatewayChatSettings) => {
    const fallbacks = settings?.fallbacks?.slice();
    if (fallbacks === undefined) return compatible.chatModel(modelId);

    return createCompatible((body) => {
      const extra = body.extra;
      const existing = typeof extra === 'object' && extra !== null && !Array.isArray(extra) ? extra : {};
      return { ...body, extra: { ...existing, fallbacks } };
    }).chatModel(modelId);
  };

  return Object.assign(chatModel, {
    specificationVersion: compatible.specificationVersion,
    languageModel: chatModel,
    chatModel,
    embeddingModel: compatible.embeddingModel,
    imageModel: compatible.imageModel,
    ultrafast: (id: string) => `${id}-ultrafast`,
    eco: (id: string) => `${id}-eco`,
  });
}

export const opengateway = createOpenGateway();
export default opengateway;
