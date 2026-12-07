import json
from http.server import BaseHTTPRequestHandler
from pathlib import Path

from jobfeed.feed import available_cities, load


DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "jobs.json"


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = json.dumps(available_cities(load(DATA_FILE)), ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
