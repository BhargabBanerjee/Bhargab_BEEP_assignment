import json
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import parse_qs

from jobfeed.feed import is_fresher, is_internship, load, search


DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "jobs.json"


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        params = parse_qs(self.path.partition("?")[2], keep_blank_values=True)
        fresher_value = params.get("fresher_only", ["true"])[0].strip().casefold()
        if fresher_value not in {"true", "false", "1", "0", "yes", "no"}:
            self._send_json(400, {"error": "fresher_only must be true or false"})
            return

        category = params.get("category", ["all"])[0].strip().casefold()
        if category not in {"all", "fresher", "internship"}:
            self._send_json(400, {"error": "category must be all, fresher, or internship"})
            return

        jobs = load(DATA_FILE)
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

    def _send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
