# job-feed-starter 

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed,
and `app.py` serves it over HTTP. See `ISSUE.md` for the task and `NOTES.md` for what changed.

**Live page:** https://job-feed-starter-eight.vercel.app/  
**Live API:** https://job-feed-starter-eight.vercel.app/jobs?city=Pune&q=analyst (docs: https://job-feed-starter-eight.vercel.app/docs)

## Run the tests
```
pip install pytest httpx -r requirements.txt
pytest -q
```
(`tests/test_api.py` skips itself if FastAPI/httpx are not installed.)

## Run the API
```
pip install -r requirements.txt
uvicorn app:app --reload
```
- `GET /jobs?city=Pune&q=analyst`: fresher posts in Pune whose title contains "analyst", newest first
- `GET /jobs?fresher_only=false`: every (deduplicated) post
- `GET /jobs?city=Pune,Remote` or `GET /jobs?city=Pune&city=Remote`: several cities at once
- `city` accepts aliases and any case (`bangalore`, `Bengaluru`, `GURGAON`...); `q` is a case-insensitive title match
- Response: `{"count": 1, "jobs": [{"id": "J156", "title": "Data Analyst", "city": "Pune", ...}]}`
- Interactive docs at `/docs`

## Frontend (mobile-first page)
`web/index.html` is served at `/`: one HTML file, no framework and no build step. It calls `GET /jobs`, so city aliases,
dedupe and the fresher rule live only in Python and are not copied into JavaScript.
- City dropdown + title search (waits 250 ms after typing; a newer search cancels the older request)
- Filters are kept in the link (`/?city=Pune&q=analyst`), so a filtered view can be shared
- Loading, empty and error states (with a "Try again" button); dark mode; 44px tap targets; job text is never parsed as HTML

<img src="docs/mobile.png" alt="Fresher jobs page on a phone" width="300">

## Use it from Python
```python
from jobfeed.feed import load, search
search(load(), city="Pune", role_contains="analyst")
```
