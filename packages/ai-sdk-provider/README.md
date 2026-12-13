# OpenGateway provider for the Vercel AI SDK

This package is not published to npm. From this directory in a local checkout,
use Node.js 22.12 or newer to install the pinned dependencies and build the provider:

```sh
npm ci
npm run build
```

## Quickstart

Set `OPENGATEWAY_API_KEY` in your server environment. In a JavaScript ES module
in this directory, import the local build:

```js
import { generateText } from 'ai';
import opengateway from './dist/index.js';

const { text } = await generateText({
  model: opengateway('openai/gpt-5-mini'),
  prompt: 'Explain why the sky is blue in one sentence.',
});
console.log(text);
```

The example makes a billable request. Keep API keys out of browser code.
`createOpenGateway({ apiKey, baseURL, headers, fetch })` lets you override the
credential, the default base URL (`https://apis.opengateway.ai/v1`), headers,
or fetch implementation. All four options are optional.

The callable provider and `chatModel(id, settings?)` both use Chat Completions.
Use `embeddingModel(id)` or `imageModel(id)` with the AI SDK's `embed` or
`generateImage`. Choose an active model that lists the endpoint in the
[public catalog](https://apis.opengateway.ai/v1/models).

## Chat fallbacks

```js
const model = opengateway.chatModel('openai/gpt-5-mini', {
  fallbacks: ['anthropic/claude-sonnet-4-6', 'google/gemini-3.5-flash'],
});
```

The provider sends these IDs in order as `extra.fallbacks` for both
`generateText` and `streamText`. OpenGateway tries them for retryable routing
failures; each must support Chat Completions. The SDK's own request retry
setting is separate from routing fallbacks.

## UltraFast and Eco

`opengateway.ultrafast(baseId)` and `opengateway.eco(baseId)` return strings.
They append `-ultrafast` or `-eco` without checking the catalog or making a
request. Pass an unsuffixed base ID and confirm that the returned variant
exists before calling it.
