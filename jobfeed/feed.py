"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path=DATA_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def _fold(text):
    """Compare text ignoring case and extra spaces: ' DATA  analyst' -> 'data analyst'."""
    return " ".join(str(text or "").split()).casefold()

def normalize_city(city):
    c = " ".join((city or "").split())
    return CITY_ALIASES.get(c.casefold(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city), ignoring case,
    spacing and city aliases. Keeps the first copy."""
    seen, out = set(), []
    for j in jobs:
        k = (_fold(j.get("company")), _fold(j.get("title")), _fold(normalize_city(j.get("city"))))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def _clean(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)]

def fresher_feed(jobs):
    # Filter before dedupe so a non-fresher copy of a post can't hide its fresher copy.
    return _clean([j for j in jobs if is_fresher(j)])

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned posts filtered by city (alias/case aware) and title substring, newest first."""
    out = fresher_feed(jobs) if fresher_only else _clean(jobs)
    want_city = _fold(normalize_city(city))
    if want_city:
        out = [j for j in out if _fold(j["city"]) == want_city]
    want_role = _fold(role_contains)
    if want_role:
        out = [j for j in out if want_role in _fold(j.get("title"))]
    return sorted(out, key=lambda j: j.get("posted_on") or "", reverse=True)
