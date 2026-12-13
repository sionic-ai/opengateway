# Speech

Use `sionic-ai/qwen3-tts-1.7b` when the [catalog](https://apis.opengateway.ai/v1/models) lists `audio_speech` for it. `POST /v1/audio/speech` takes JSON with `model` and nonempty `input`. Select a voice supported by the model (`Sohee` is a Qwen CustomVoice speaker); the OpenAI Python SDK requires a `voice` argument. Both examples request WAV explicitly.

```bash
curl -fsS https://apis.opengateway.ai/v1/audio/speech \
  -H "Authorization: Bearer $OPENGATEWAY_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"sionic-ai/qwen3-tts-1.7b","input":"안녕하세요.","voice":"Sohee","response_format":"wav"}' \
  -o speech.wav
```

```python
import os
from openai import OpenAI

client = OpenAI(base_url="https://apis.opengateway.ai/v1", api_key=os.environ["OPENGATEWAY_API_KEY"])
audio = client.audio.speech.create(
    model="sionic-ai/qwen3-tts-1.7b", input="안녕하세요.", voice="Sohee", response_format="wav",
)
audio.write_to_file("speech.wav")
```

The successful response is binary audio with an audio `Content-Type`, not JSON. For `400`, check for missing or empty `input`, input length, or unsupported streaming parameters. The gateway returns the full audio response; do not request `stream: true` or `stream_format: "sse"`. See the [shared error guide](https://opengateway.ai/docs/reference/guides/errors) for authentication and routing errors.

Source: checked against the OpenGateway gateway implementation and its tests; there is no public reference page for this endpoint yet. Voice names come from the [Qwen3-TTS CustomVoice speaker list](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice).
