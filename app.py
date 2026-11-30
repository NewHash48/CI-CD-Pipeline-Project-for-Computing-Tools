import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit


SESSION_MINUTES = 25
INVALID_MINUTES = {"error": "Enter one whole number from 1 to 1440 for minutes."}


def response_for(target):
    url = urlsplit(target)
    if url.path == "/":
        return 200, {"service": "Study Planner", "example": "/plan?minutes=70"}
    if url.path == "/health":
        return 200, {"status": "ok", "revision": os.environ.get("APP_REVISION", "local")}
    if url.path != "/plan":
        return 404, {"error": "Route not found."}

    values = parse_qs(url.query, keep_blank_values=True).get("minutes", [])
    if len(values) != 1 or not re.fullmatch(r"[0-9]{1,4}", values[0]):
        return 400, INVALID_MINUTES

    minutes = int(values[0])
    if not 1 <= minutes <= 1440:
        return 400, INVALID_MINUTES

    full_sessions, remaining_minutes = divmod(minutes, SESSION_MINUTES)
    return 200, {
        "minutes": minutes,
        "session_minutes": SESSION_MINUTES,
        "full_sessions": full_sessions,
        "remaining_minutes": remaining_minutes,
    }


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        status, data = response_for(self.path)
        body = (json.dumps(data) + "\n").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    with ThreadingHTTPServer(("0.0.0.0", port), Handler) as server:
        server.serve_forever()
