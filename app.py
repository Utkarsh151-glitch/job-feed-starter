"""HTTP API for the job feed.

    GET /jobs?city=Pune&q=analyst[&fresher_only=false]  ->  {"count": n, "jobs": [...]}  (newest first)

Run locally:  uvicorn app:app --reload   then open http://127.0.0.1:8000/jobs?city=Pune&q=analyst
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from jobfeed.feed import load, search

JOBS = load()  # 325 rows: small enough to load once at startup

app = FastAPI(title="Fresher job feed", version="1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"])


@app.get("/jobs")
def get_jobs(city: str | None = None, q: str | None = None, fresher_only: bool = True):
    results = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
    return {"count": len(results), "jobs": results}


@app.get("/")
def index():
    return {"try": "/jobs?city=Pune&q=analyst", "docs": "/docs"}
