---
name: opengateway-media
description: Use when generating video or speech, transcribing audio, or creating embeddings through OpenGateway.
---

# OpenGateway media and embeddings

## Before calling

1. Read [`GET /v1/models`](https://apis.opengateway.ai/v1/models), which does not require an API key. Find an entry with `status: active` and the exact capability in its `endpoints` array. These capabilities currently have one active model each, but that can change. Do not infer the endpoint from the model name or output modality.
2. Use `https://apis.opengateway.ai/v1` as the OpenAI SDK base URL and read `OPENGATEWAY_API_KEY` from the environment. Authenticated requests use `Authorization: Bearer ...`. Only run inference examples when a live call and its cost are intended; otherwise test against a mock.

For the base URL and authentication, see the [API reference](https://opengateway.ai/docs/reference/guides/overview). For catalog fields, see [List models](https://opengateway.ai/docs/reference/endpoints/models).

## Video generation

`minimax/MiniMax-H3` · `videos` · `POST /v1/videos`. Create a job, poll it, then download the output using the same key. Read [Videos](references/videos.md) for curl and Python examples, the job response, and failure handling.

## Speech (text to speech)

`sionic-ai/qwen3-tts-1.7b` · `audio_speech` · `POST /v1/audio/speech`. Send JSON and save the binary audio response. See [Speech](references/audio-speech.md).

## Transcription (speech to text)

`sionic-ai/qwen3-asr-1.7b` · `audio_transcriptions` · `POST /v1/audio/transcriptions`. Upload a file as multipart form data; read `text` from the JSON result. See [Transcriptions](references/audio-transcriptions.md).

## Embeddings

`sionic-ai/comsat-embed-ko-8b-preview` · `embeddings` · `POST /v1/embeddings`. Embed stored documents as-is, and label search queries so the model encodes them as queries. See [Embeddings](references/embeddings.md).

## Images and shared errors

For image generation and editing, use the [OpenGateway API image reference](../opengateway-api/references/images.md).

If a request fails, inspect the status and JSON `error` before treating the response as audio or video. For `400 model_not_found` or `unsupported_endpoint`, recheck the exact model ID and its catalog `endpoints`; for `401`, check the key and model allowlist. See [OpenGateway errors](https://opengateway.ai/docs/reference/guides/errors).
