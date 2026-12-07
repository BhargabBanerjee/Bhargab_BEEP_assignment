"""Small standard-library HTTP API for searching the job feed."""
import argparse
import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .feed import available_cities, is_fresher, is_internship, load, search


def make_handler(jobs):
    """Create a request handler backed by the supplied job records."""
    web_root = Path(__file__).resolve().parent.parent / "frontend" / "public"

    class JobsHandler(SimpleHTTPRequestHandler):
        def do_GET(self):
            request = urlsplit(self.path)
            if request.path == "/cities":
                self._send_json(200, available_cities(jobs))
                return
            if request.path != "/jobs":
                super().do_GET()
                return

            params = parse_qs(request.query, keep_blank_values=True)
            fresher_value = params.get("fresher_only", ["true"])[0].strip().casefold()
            if fresher_value not in {"true", "false", "1", "0", "yes", "no"}:
                self._send_json(400, {"error": "fresher_only must be true or false"})
                return

            category = params.get("category", ["all"])[0].strip().casefold()
            if category not in {"all", "fresher", "internship"}:
                self._send_json(400, {"error": "category must be all, fresher, or internship"})
                return

            results = search(
                jobs,
                city=params.get("city", [None])[0],
                role_contains=params.get("q", [None])[0],
                fresher_only=(category == "fresher" or fresher_value in {"true", "1", "yes"})
                and category != "internship",
            )
            if category == "internship":
                results = [job for job in results if is_internship(job)]
            payload = [
                dict(job, fresher_eligible=is_fresher(job), internship=is_internship(job))
                for job in results
            ]
            self._send_json(200, payload)

        def do_OPTIONS(self):
            allowed_origin = os.environ.get("JOBFEED_CORS_ORIGIN", "").rstrip("/")
            request_origin = self.headers.get("Origin", "").rstrip("/")
            if not allowed_origin or request_origin != allowed_origin:
                self._send_json(403, {"error": "origin is not allowed"})
                return
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", allowed_origin)
            self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Accept")
            self.send_header("Vary", "Origin")
            self.end_headers()

        def _send_json(self, status, payload):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            allowed_origin = os.environ.get("JOBFEED_CORS_ORIGIN", "").rstrip("/")
            request_origin = self.headers.get("Origin", "").rstrip("/")
            if allowed_origin and request_origin == allowed_origin:
                self.send_header("Access-Control-Allow-Origin", allowed_origin)
                self.send_header("Vary", "Origin")
            self.end_headers()
            self.wfile.write(body)

        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(web_root), **kwargs)

        def send_error(self, code, message=None, explain=None):
            # Keep API errors in JSON while static-file responses use standard HTML.
            if urlsplit(self.path).path == "/jobs":
                self._send_json(code, {"error": message or "request failed"})
                return
            super().send_error(code, message, explain)

    return JobsHandler


def main():
    parser = argparse.ArgumentParser(description="Serve the job feed search API")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument(
        "--data",
        default=str(Path(__file__).resolve().parent.parent / "data" / "jobs.json"),
        help="Path to the jobs JSON file",
    )
    args = parser.parse_args()
    jobs = load(args.data)
    server = ThreadingHTTPServer((args.host, args.port), make_handler(jobs))
    print(f"Serving {len(jobs)} jobs at http://{args.host}:{args.port}/jobs")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
