"""Measure catalog and profile p95 for a local ClownCode test stand."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import repeat
import json
import math
import os
from statistics import median
import time
from urllib.request import Request, urlopen


def request(base_url, path, token=None, payload=None):
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode()
    started = time.perf_counter()
    with urlopen(Request(base_url + path, data=data, headers=headers), timeout=15) as response:
        body = response.read()
    return (time.perf_counter() - started) * 1000, body


def measure(base_url, path, token, workers, samples):
    request(base_url, path, token)
    with ThreadPoolExecutor(max_workers=workers) as pool:
        timings = sorted(pool.map(lambda _: request(base_url, path, token)[0], repeat(None, samples)))
    p95 = timings[math.ceil(0.95 * len(timings)) - 1]
    return {"path": path, "samples": samples, "p50_ms": round(median(timings), 2),
            "p95_ms": round(p95, 2), "within_target": p95 <= 500}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--api", default="http://localhost:8080/api")
    parser.add_argument("--workers", type=int, default=50)
    parser.add_argument("--samples", type=int, default=500)
    args = parser.parse_args()
    if args.workers < 1 or args.samples < args.workers:
        parser.error("samples must be at least workers, and workers must be positive")
    credentials = {"email": os.environ["LOAD_USER_EMAIL"], "password": os.environ["LOAD_USER_PASSWORD"]}
    _, raw = request(args.api, "/auth/login", payload=credentials)
    token = json.loads(raw)["access_token"]
    rows = [measure(args.api, path, token, args.workers, args.samples)
            for path in ("/tasks/?limit=20", "/submissions/me/stats")]
    print(json.dumps({"workers": args.workers, "target_ms": 500, "results": rows}, indent=2))
    return 0 if all(row["within_target"] for row in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
