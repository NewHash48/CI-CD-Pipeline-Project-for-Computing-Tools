"""Exercise the deployed HTTP service. A failed check exits nonzero."""

import argparse
import json
import time
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


def fetch(url):
    try:
        response = urlopen(url, timeout=3)
    except HTTPError as error:
        response = error
    with response:
        return response.status, json.load(response)


def check(base_url, path, status, body, wait=False):
    deadline = time.monotonic() + 30
    while True:
        try:
            actual_status, actual_body = fetch(base_url + path)
            break
        except (URLError, TimeoutError, ConnectionError) as error:
            if not wait or time.monotonic() >= deadline:
                raise SystemExit(f"GET {path} failed: {error}") from error
            time.sleep(0.5)

    print(f"GET {path} -> HTTP {actual_status}")
    print(json.dumps(actual_body, separators=(",", ":")), flush=True)
    if (actual_status, actual_body) != (status, body):
        raise SystemExit(f"Expected HTTP {status} and {body!r} for {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base_url")
    parser.add_argument("revision", help="Git revision baked into the image")
    args = parser.parse_args()
    base = args.base_url.rstrip("/")
    check(base, "/health", 200, {"status": "ok", "revision": args.revision}, wait=True)
    check(base, "/plan?minutes=70", 200, {
        "minutes": 70, "session_minutes": 25, "full_sessions": 2, "remaining_minutes": 20
    })
    check(base, "/plan?minutes=0", 400, {
        "error": "Enter one whole number from 1 to 1440 for minutes."
    })


if __name__ == "__main__":
    main()
