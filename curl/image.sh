#!/usr/bin/env bash
# Smallest possible image request. Needs jq.
set -euo pipefail
: "${I2V_API_KEY:?Set I2V_API_KEY first}"

curl -sS https://i2v.ai/api/v1/images/generations \
  -H "Authorization: Bearer $I2V_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"model":"gpt-image-2.5","prompt":"a red fox in snow","size":"1024x1024","response_format":"url"}' \
  | jq -r '.data[0].url'