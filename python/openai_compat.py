"""Reproduce OpenAI Images calls against i2v.ai by changing one argument.

Requires: pip install openai
Set I2V_API_KEY before running.
"""
import os
import sys

from openai import OpenAI

BASE_URL = "https://i2v.ai/api/v1"


def main() -> int:
    key = os.environ.get("I2V_API_KEY")
    if not key:
        print("Set I2V_API_KEY first (create one at https://i2v.ai/api-keys)")
        return 1

    client = OpenAI(base_url=BASE_URL, api_key=key)

    result = client.images.generate(
        model="gpt-image-2.5",
        prompt="a red fox in snow, soft morning light",
        size="1024x1024",
        response_format="url",
    )
    print(result.data[0].url)
    return 0


if __name__ == "__main__":
    sys.exit(main())