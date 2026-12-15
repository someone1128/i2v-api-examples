# Using i2v.ai from OpenAI-compatible clients

i2v.ai exposes an OpenAI Images-compatible endpoint. For any tool that lets you set a
**base URL**, the change is the same everywhere:

| Setting | Value |
|---|---|
| Base URL | `https://i2v.ai/api/v1` |
| API key | your key from https://i2v.ai/api-keys |
| Model | `gpt-image-2.5`, `nanobanana-2`, `seedream-5.5`, … |
| Endpoint used | `POST /images/generations` |

This document only promises what the API itself guarantees. Menu names differ between
client versions and we cannot verify every one of them, so check your client's own docs
for where the base-URL field lives.

## What is compatible

- **OpenAI SDKs** (Python, Node) — pass `base_url` to the client constructor.
- **Any OpenAI-compatible chat/image client** (OpenWebUI, LobeChat, Cherry Studio, Chatbox, …)
  — fill the base URL and key in the provider settings, then pick a model id from the
  catalog below.
- **n8n** — the OpenAI node accepts a custom base URL in its credentials.
- **LangChain / LlamaIndex** — set `base_url` on the OpenAI wrapper.
- **API gateways** (new-api / one-api and similar) — add a channel of type *OpenAI* and
  point it at `https://i2v.ai/api/v1`. Exact channel-type labels vary by fork; if a fork
  distinguishes image endpoints, choose the OpenAI image one.

## What is NOT compatible

- **Video.** Video uses an async job API (`/jobs/createTask` + `/jobs/recordInfo?taskId=…`),
  not the OpenAI shape. Clients that only speak `/chat/completions` and `/images/generations`
  will not drive video generation without a small adapter.
- **Anthropic-style clients** — there is a separate `/api/v1/messages` endpoint, but it is
  not covered by these examples.

## Model ids you can rely on

Read them live rather than hardcoding:

```bash
curl -s https://i2v.ai/api/v1/generation-models \
  | jq -r '.data[] | select(.prices[0].unit=="request") | .id' | head
```

Image models are billed per request; video models are billed per second.

## Testing a key without writing code

```bash
curl -sS https://i2v.ai/api/v1/images/generations \
  -H "Authorization: Bearer $I2V_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-image-2.5","prompt":"a red fox in snow","size":"1024x1024","response_format":"url"}' \
  | jq -r '.data[0].url'
```

If that prints a URL, the key works and any OpenAI-compatible client will too.