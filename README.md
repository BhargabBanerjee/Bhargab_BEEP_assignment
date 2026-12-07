# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans and searches `data/jobs.json` (325 fictional posts).
Run the tests with `pytest -q` after installing pytest.

## Web app and search API

Start the standard-library server from the project root:

```sh
python -m jobfeed.server
```

Open `http://127.0.0.1:8000` for the job discovery experience. The UI and JSON API are served from the same origin. `GET /jobs` returns fresher jobs sorted by `posted_on`, newest first; `GET /jobs?city=Pune&q=analyst&fresher_only=false` includes all experience levels. The UI can also request `category=internship`. The server defaults to `127.0.0.1:8000`; use `--host`, `--port`, or `--data` to override its settings.

## Deploy to Vercel

The repository includes `vercel.json` for a single-origin deployment: Vercel serves
the static UI from `frontend/public`, runs the Python functions in `api/`, and
rewrites `/jobs` and `/cities` to those functions. The job data file is bundled
with the functions, so changing `data/jobs.json` requires a new deployment.

To deploy, import this repository in the Vercel dashboard and deploy with the
project root set to the repository root and the Framework Preset set to **Other**.
Alternatively, install the Vercel CLI and run:

```sh
npx vercel
npx vercel --prod
```

No environment variables or external API host are required. The same-origin API
routes can be checked at `/jobs`, `/cities`, and `/jobs?city=Pune&q=analyst`.

