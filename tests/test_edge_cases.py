import pytest

from jobfeed.feed import is_fresher, min_years, normalize_city, search

@pytest.mark.parametrize("text, years", [
    ("Up to 2 years", 0),                     # "up to N" means 0-N
    ("upto 3 yrs", 0),
    ("Minimum 2 years, up to 5 years", 2),    # "up to" with a real minimum keeps the minimum
    ("1.5 years", 1.5),                       # one number, not "1" and "5"
    ("0.5-2 years", 0.5),
    ("0-2 yrs", 0), ("5+ years", 5), ("Fresher", 0), ("", None), (None, None),
])
def test_min_years_edge_cases(text, years):
    assert min_years(text) == years

def test_whole_years_are_still_ints():
    assert type(min_years("1-3 years")) is int

def test_is_fresher_edge_cases():
    assert is_fresher({"experience": "Up to 2 years"})
    assert not is_fresher({"experience": "1.5 years"})

@pytest.mark.parametrize("raw, city", [
    ("navi-mumbai", "Mumbai"),
    ("Bengaluru, Karnataka", "Bengaluru"),
    ("Bangalore, India", "Bengaluru"),
    ("  NEW   delhi ", "New Delhi"),
    ("pune", "Pune"),
])
def test_normalize_city_edge_cases(raw, city):
    assert normalize_city(raw) == city

JOBS = [
    {"id": "1", "company": "A", "title": "Data Analyst", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-01"},
    {"id": "2", "company": "B", "title": "Data Analyst", "city": "Remote", "experience": "Fresher", "posted_on": "2026-11-03"},
    {"id": "3", "company": "C", "title": "Data Analyst", "city": "navi-mumbai", "experience": "Fresher", "posted_on": "2026-11-02"},
    {"id": "4", "company": "D", "title": "Data Analyst", "city": "Hyderabad", "experience": "Fresher", "posted_on": "2026-11-04"},
]

def ids(rows):
    return [r["id"] for r in rows]

def test_search_several_cities_as_text_or_list():
    assert ids(search(JOBS, city="pune, Remote")) == ids(search(JOBS, city=["Pune", "remote"])) == ["2", "1"]

def test_search_several_cities_uses_aliases():
    assert ids(search(JOBS, city="Mumbai,Pune")) == ["3", "1"]

def test_search_unknown_city_in_list_is_ignored():
    assert ids(search(JOBS, city="Pune,Chennai")) == ids(search(JOBS, city="Pune")) == ["1"]

def test_search_blank_city_list_means_no_filter():
    assert ids(search(JOBS, city=["", None, " "])) == ids(search(JOBS)) == ["4", "2", "3", "1"]
