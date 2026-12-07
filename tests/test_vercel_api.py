import json
import threading
from contextlib import contextmanager
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

from api.cities import handler as cities_handler
from api.jobs import handler as jobs_handler


@contextmanager
def serve(handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def get_json(handler, path):
    with serve(handler) as base_url:
        try:
            response = urlopen(base_url + path)
        except HTTPError as error:
            return error.code, json.loads(error.read())
        with response:
            return response.status, json.loads(response.read())


def test_vercel_jobs_function_filters_and_validates_queries():
    status, jobs = get_json(
        jobs_handler, "/?city=Pune&q=analyst&category=fresher"
    )
    assert status == 200
    assert jobs
    assert all(
        job["city"] == "Pune"
        and "analyst" in job["title"].casefold()
        and job["fresher_eligible"]
        for job in jobs
    )

    status, error = get_json(jobs_handler, "/?category=unknown")
    assert status == 400
    assert error["error"] == "category must be all, fresher, or internship"


def test_vercel_cities_function_returns_normalized_options():
    status, cities = get_json(cities_handler, "/")
    assert status == 200
    assert cities == sorted(cities, key=str.casefold)
    assert "Bengaluru" in cities
