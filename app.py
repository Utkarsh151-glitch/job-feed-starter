"""HTTP API for the job feed.

    GET /jobs?city=Pune&q=analyst[&fresher_only=false]  ->  {"count": n, "jobs": [...]}  (newest first)
    Several cities: ?city=Pune,Remote  or  ?city=Pune&city=Remote

    GET /  ->  mobile-first page (web/index.html) with a city filter and a search box, built on /jobs

Run locally:  uvicorn app:app --reload   then open http://127.0.0.1:8000/
"""
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from jobfeed.feed import load, search

JOBS = load()  # 325 rows: small enough to load once at startup
PAGE = (Path(__file__).resolve().parent / "web" / "index.html").read_text(encoding="utf-8")

app = FastAPI(title="Fresher job feed", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"])


@app.get("/jobs")
def get_jobs(city: list[str] | None = Query(None), q: str | None = None, fresher_only: bool = True):
    results = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
    return {"count": len(results), "jobs": results}


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def index():
    return PAGE
