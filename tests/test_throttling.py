"""Verify API Gateway Stage/UsagePlan throttling (Rate=10 req/s, Burst=20) returns HTTP 429."""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import os
import sys
import urllib.error
import urllib.request


def send_get_jobs(endpoint, api_key, index):
    url = f"{endpoint.rstrip('/')}/jobs?batchId=w3-throttle-probe"
    req = urllib.request.Request(
        url,
        method="GET",
        headers={"x-api-key": api_key, "User-Agent": f"throttle-probe-{index}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.status
    except urllib.error.HTTPError as err:
        return err.code
    except Exception as exc:
        return f"ERR:{type(exc).__name__}"


def main():
    endpoint = (os.environ.get("API_ENDPOINT") or (sys.argv[1] if len(sys.argv) > 1 else "")).strip()
    api_key = (os.environ.get("API_KEY") or (sys.argv[2] if len(sys.argv) > 2 else "")).strip()
    if not endpoint or not api_key:
        print("Usage: API_ENDPOINT=https://.../dev API_KEY=... python3 tests/test_throttling.py")
        sys.exit(2)

    total_requests = int(os.environ.get("THROTTLE_TOTAL", "60"))
    workers = int(os.environ.get("THROTTLE_WORKERS", "40"))

    print(f"Firing {total_requests} concurrent GET /jobs requests ({workers} workers) -> {endpoint}")
    with ThreadPoolExecutor(max_workers=workers) as pool:
        codes = list(pool.map(lambda i: send_get_jobs(endpoint, api_key, i), range(total_requests)))

    counts = Counter(codes)
    print("Response HTTP status summary:", dict(counts))
    if counts.get(429, 0) == 0:
        print("NOTE: No 429 seen in single wave; try THROTTLE_TOTAL=80 THROTTLE_WORKERS=50.")
        sys.exit(1)
    print(f"PASS: Observed {counts[429]} throttled responses (HTTP 429 Too Many Requests).")


if __name__ == "__main__":
    main()
