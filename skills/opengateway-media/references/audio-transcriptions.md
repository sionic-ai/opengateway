# Transcriptions

Use `sionic-ai/qwen3-asr-1.7b` when the [catalog](https://apis.opengateway.ai/v1/models) lists `audio_transcriptions` for it. `POST /v1/audio/transcriptions` uses multipart form data with a nonempty `file` and a `model` field. The examples assume `sample.wav` is a local audio file. Let curl or the SDK set the multipart boundary.

```bash
curl -fsS https://apis.opengateway.ai/v1/audio/transcriptions \
  -H "Authorization: Bearer $OPENGATEWAY_API_KEY" \
  -F 'model=sionic-ai/qwen3-asr-1.7b' \
  -F 'file=@sample.wav;type=audio/wav'
```

```python
import os
from openai import OpenAI

client = OpenAI(base_url="https://apis.opengateway.ai/v1", api_key=os.environ["OPENGATEWAY_API_KEY"])
with open("sample.wav", "rb") as audio:
    result = client.audio.transcriptions.create(model="sionic-ai/qwen3-asr-1.7b", file=audio)
print(result.text)
```

The default response is JSON with a `text` string. For `400`, check that the file is nonempty and within the upload limit, the model is set, and you did not send `stream=true` or an unsupported `response_format`. See the [shared error guide](https://opengateway.ai/docs/reference/guides/errors).

Sources: [multipart fields, default format, validation and response](https://github.com/sionic-ai/assimilator-v2/blob/ccf9228e70e05486cb9d42c5a5e97df0cb7e6f17/app/assimilator-v2/src/main/kotlin/ai/sionic/assimilator_v2/controller/AudioController.kt#L42-L81) and [JSON `text` response test](https://github.com/sionic-ai/assimilator-v2/blob/ccf9228e70e05486cb9d42c5a5e97df0cb7e6f17/app/assimilator-v2/src/test/kotlin/ai/sionic/assimilator_v2/controller/AudioControllerTest.kt#L123-L136) (repository access required).
