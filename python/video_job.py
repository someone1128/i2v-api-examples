"""Submit a video job to i2v.ai, poll it, print the output URL.

Pure standard library. The contract is the Kinovi-compatible one:
  POST /api/v1/jobs/createTask       -> {"taskId": "..."}
  GET  /api/v1/jobs/recordInfo?taskId=... -> flat object with status
Status values: waiting | generating | success | fail
"""
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://i2v.ai/api/v1"


def call(path: str, key: str, body: dict | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        BASE + path,
        data=data,
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"},
        method="POST" if body is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        print("HTTP", exc.code, exc.read().decode()[:400], file=sys.stderr)
        raise


def main() -> int:
    key = os.environ.get("I2V_API_KEY")
    if not key:
        print("Set I2V_API_KEY first (create one at https://i2v.ai/api-keys)")
        return 1

    created = call(
        "/jobs/createTask",
        key,
        {
            "model": "wan-3-0",
            "inputs": {
                "prompt": "a fox running through fresh snow, cinematic",
                "resolution": "720p",
                "duration": 5,
            },
        },
    )
    task_id = created.get("taskId")
    if not task_id:
        print("No taskId in response:", json.dumps(created)[:400])
        return 1
    print("taskId", task_id)

    delay = 3.0
    for attempt in range(40):
        time.sleep(delay)
        query = urllib.parse.urlencode({"taskId": task_id})
        state = call("/jobs/recordInfo?" + query, key)
        status = state.get("status")
        print(f"[{attempt}] {status}")
        if status == "success":
            for item in state.get("output") or []:
                print(item.get("url"))
            return 0
        if status == "fail":
            print(json.dumps(state.get("error"), ensure_ascii=False), file=sys.stderr)
            return 1
        delay = min(delay * 1.5, 15.0)
    print("Timed out waiting for the job", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())