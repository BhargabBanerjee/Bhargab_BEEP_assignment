# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans and searches `data/jobs.json` (325 fictional posts).
Run the tests with `pytest -q` after installing pytest.

## Web app and search API

Start the standard-library server from the project root:

```sh
python -m jobfeed.server
```

Open `http://127.0.0.1:8000` for the job discovery experience. The UI and JSON API are served from the same origin. `GET /jobs` returns fresher jobs sorted by `posted_on`, newest first; `GET /jobs?city=Pune&q=analyst&fresher_only=false` includes all experience levels. The UI can also request `category=internship`. The server defaults to `127.0.0.1:8000`; use `--host`, `--port`, or `--data` to override its settings.

## GitHub Pages deployment

The workflow at `.github/workflows/pages.yml` deploys `frontend/public` when code is pushed to `main` or when run manually. GitHub Pages serves static files and cannot run this Python API, so deploy the Python server separately before enabling the workflow.

Set the repository variable `JOBFEED_API_URL` to the HTTPS API origin (for example, `https://api.your-domain.example`). Configure the backend environment variable `JOBFEED_CORS_ORIGIN` to the Pages origin (`https://<owner>.github.io`). In repository settings, choose **Pages → Build and deployment → GitHub Actions**. The workflow checks that the API URL is configured and stops instead of deploying a site with broken search.
# Bhargab_BEEP_assignment
