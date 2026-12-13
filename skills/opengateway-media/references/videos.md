# Videos

Use `minimax/MiniMax-H3` when the [catalog](https://apis.opengateway.ai/v1/models) lists `videos` for it. Create with `POST /v1/videos` (JSON or multipart). The JSON example uses only required fields: a nonempty `model` and a nonempty `prompt`.

```bash
curl -fsS https://apis.opengateway.ai/v1/videos \
  -H "Authorization: Bearer $OPENGATEWAY_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"minimax/MiniMax-H3","prompt":"Rain falling on a quiet garden pond"}'
```

Set `VIDEO_ID` to the returned `id`. Repeat the status request at a bounded interval until `status` is `completed` or `failed`; run the content request only after `completed`. All three requests must use the same API key.

```bash
curl -fsS "https://apis.opengateway.ai/v1/videos/$VIDEO_ID" \
  -H "Authorization: Bearer $OPENGATEWAY_API_KEY"
```

```bash
curl -fsS "https://apis.opengateway.ai/v1/videos/$VIDEO_ID/content" \
  -H "Authorization: Bearer $OPENGATEWAY_API_KEY" \
  -o video.mp4
```

Python (OpenAI SDK with a `videos` resource):

```python
import os
import time
from openai import OpenAI

client = OpenAI(
    base_url="https://apis.opengateway.ai/v1",
    api_key=os.environ["OPENGATEWAY_API_KEY"],
    max_retries=0,
    timeout=30,
)
job = client.videos.create(
    model="minimax/MiniMax-H3",
    prompt="Rain falling on a quiet garden pond",
)
print(job.id, flush=True)
for _ in range(60):
    if job.status not in ("queued", "in_progress"):
        break
    time.sleep(5)
    job = client.videos.retrieve(job.id)
if job.status == "failed":
    raise RuntimeError(job.error)
if job.status != "completed":
    raise TimeoutError(f"Resume polling existing video {job.id}; do not submit it again.")
client.videos.download_content(job.id).write_to_file("video.mp4")
```

## Response and errors

- Create and retrieve return a JSON `video` object with `id`, `model`, `status`, `progress`, `created_at`, `expires_at`, `seconds` (string) and `resolution`. `completed_at`, `size`, `ratio`, and `error` are omitted when null. Statuses are `queued`, `in_progress`, `completed`, and `failed`; if present, `error` has `code` and `message`. The content endpoint returns the video bytes.
- `400` on create: check `model` and `prompt` and any optional fields. `400` on the content request: check whether the job actually completed. A `failed` job may carry its error in a successful status response; stop polling and report that error.
- `404 video_not_found`: check the job ID, expiry, and that the API key is the one that created it. `503 video_unavailable` during finalization is a reason to retry status or download with backoff, not to create another job.

Sources (OpenGateway data-plane implementation; repository access required): [JSON/multipart routes, status and content paths](https://github.com/sionic-ai/assimilator-v2/blob/ccf9228e70e05486cb9d42c5a5e97df0cb7e6f17/app/assimilator-v2/src/main/kotlin/ai/sionic/assimilator_v2/controller/VideosController.kt#L35-L92), [required `model` and `prompt`](https://github.com/sionic-ai/assimilator-v2/blob/ccf9228e70e05486cb9d42c5a5e97df0cb7e6f17/app/assimilator-v2/src/main/kotlin/ai/sionic/assimilator_v2/controller/VideosController.kt#L114-L121), [response and error fields](https://github.com/sionic-ai/assimilator-v2/blob/ccf9228e70e05486cb9d42c5a5e97df0cb7e6f17/app/assimilator-v2/src/main/kotlin/ai/sionic/assimilator_v2/domain/videos/VideosApiModels.kt#L7-L57), [statuses](https://github.com/sionic-ai/assimilator-v2/blob/ccf9228e70e05486cb9d42c5a5e97df0cb7e6f17/app/assimilator-v2/src/main/kotlin/ai/sionic/assimilator_v2/domain/videos/VideosApiModels.kt#L85-L89), and [content availability](https://github.com/sionic-ai/assimilator-v2/blob/ccf9228e70e05486cb9d42c5a5e97df0cb7e6f17/app/assimilator-v2/src/main/kotlin/ai/sionic/assimilator_v2/domain/videos/VideosApiFacade.kt#L117-L133).
