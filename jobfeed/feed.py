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
    c = (city or "").split(",")[0]               # "Bengaluru, Karnataka" -> "Bengaluru"
    c = " ".join(c.replace("-", " ").split())    # "navi-mumbai" -> "navi mumbai"
    return CITY_ALIASES.get(c.casefold(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship'/'Up to N years' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = [float(n) for n in re.findall(r"\d+(?:\.\d+)?", e)]   # "1.5" is one number, not 1 and 5
    if not nums:
        return None
    if len(nums) == 1 and re.search(r"\bup\s*to\b", e):          # "Up to 2 years" means 0-2
        return 0
    low = min(nums)
    return int(low) if low.is_integer() else low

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
    """Cleaned posts filtered by city (alias/case aware) and title substring, newest first.
    city can be one name, a comma-separated string ("Pune,Remote") or a list of names."""
    out = fresher_feed(jobs) if fresher_only else _clean(jobs)
    cities = [city] if isinstance(city, str) else list(city or [])
    want_cities = {_fold(normalize_city(part)) for c in cities for part in (c or "").split(",")} - {""}
    if want_cities:
        out = [j for j in out if _fold(j["city"]) in want_cities]
    want_role = _fold(role_contains)
    if want_role:
        out = [j for j in out if want_role in _fold(j.get("title"))]
    return sorted(out, key=lambda j: j.get("posted_on") or "", reverse=True)
