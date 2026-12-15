# i2v.ai API examples

Runnable examples for the [i2v.ai](https://i2v.ai) image and video generation API.
OpenAI-compatible for images, async job API for video.

Prices below were checked against `GET https://i2v.ai/api/v1/generation-models` on 2026-12-15.

> Telegram bot with live prices: [@i2v_rates_bot](https://t.me/i2v_rates_bot?start=gh_examples) — send your daily volume, get a quote in one message.

## Quick start

1. Register: https://i2v.ai/auth/register
2. Create a key: https://i2v.ai/api-keys
3. `export I2V_API_KEY=i2v_...`

## Images — OpenAI SDK, only `base_url` changes

```python
from openai import OpenAI

client = OpenAI(base_url="https://i2v.ai/api/v1", api_key=os.environ["I2V_API_KEY"])
r = client.images.generate(
    model="gpt-image-2.5",
    prompt="a red fox in snow",
    size="1024x1024",
    response_format="url",
)
print(r.data[0].url)
```

Full example: [`python/openai_compat.py`](python/openai_compat.py)

Request body follows the OpenAI Images shape: `model`, `prompt`, `n`, `size`, `response_format`.
Enhancement fields we do not support (`quality`, `style`, `background`, `moderation`,
`output_format`, `output_compression`, `user`) are **not dropped silently** — they come back
in the `X-I2V-Warnings` response header. Requests are idempotent on retry.

## Video — async job, then poll

```bash
# 1. create
curl -sS -X POST https://i2v.ai/api/v1/jobs/createTask \
  -H "Authorization: Bearer $I2V_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"wan-3-0","inputs":{"prompt":"a fox running in snow","resolution":"720p","duration":5}}'
# -> {"taskId":"..."}

# 2. poll
curl -sS "https://i2v.ai/api/v1/jobs/recordInfo?taskId=<taskId>" \
  -H "Authorization: Bearer $I2V_API_KEY"
```

`recordInfo` returns a flat object:

```json
{
  "taskId": "...",
  "model": "wan-3-0",
  "status": "waiting | generating | success | fail",
  "creditsUsed": 100,
  "output": [{ "url": "...", "width": 1280, "height": 720 }],
  "error": null
}
```

Errors use string codes: `{"code":"invalid_params","message":"..."}`.
Content rejections come back as **HTTP 200 with `status:"fail"` and `error.code:"content_policy"`** —
check the body, not just the HTTP status.

Full example: [`python/video_job.py`](python/video_job.py) · [`node/video_job.mjs`](node/video_job.mjs)

## Prices (USD, from the live catalog)

| Model | Unit | Price |
|---|---|---|
| `gpt-image-2.5` | per image | $0.00715 |
| `minimax-h3-image` | per image | $0.01167 |
| `seedream-5.5` | per image | $0.01859 |
| `nanobanana-2` | per image | $0.02145 |
| `seedream-5.0-pro` | per image | $0.05363 |
| `official-kling-v3-0` | per second (720p) | $0.01430 |
| `wan-3-0` | per second (720p) | $0.07000 |
| `wan-3-0-pro` | per second (720p) | $0.11200 |

Wan 3.0 is 70% of Alibaba's direct price; Prime is 80%.
No coins, no credit multiplier — every price above is the amount billed.

Always read the live catalog instead of hardcoding:

```bash
curl -s https://i2v.ai/api/v1/generation-models | jq '.data[] | {id, prices}'
```

## Using it from other tools

See [`docs/openai-compatible-clients.md`](docs/openai-compatible-clients.md) for base-URL setup
in OpenWebUI, LobeChat, Cherry Studio, n8n, LangChain and API gateways — and for what is **not**
compatible (video is an async job API, not the OpenAI shape).

## Notes that save debugging time

- **Video is async.** `createTask` returns a task id; the video is not ready for a minute or two.
- **Poll, don't hammer.** The examples back off exponentially.
- **Refused prompts are not billed.** If the upstream model rejects a prompt you get an error, not an invoice.
- **Concurrency defaults are generous**: 100 concurrent jobs, 100 submissions/minute.
  You do not need a queue for a few hundred images a day.
- **Unsupported fields are reported**, so you can tell the difference between
  "the model ignored my setting" and "my request was wrong".

## Licence

MIT. Copy anything you find useful.