from jobfeed.feed import load, search, fresher_feed, is_fresher

JOBS = [
    {"id": "1", "company": "Acme", "title": "Data Analyst", "city": "PUNE", "experience": "0-2 yrs", "posted_on": "2026-11-01"},
    {"id": "2", "company": "Acme", "title": "DATA ANALYST", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-11-01"},
    {"id": "3", "company": "Kite", "title": "Business Analyst", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-20"},
    {"id": "4", "company": "Kite", "title": "Senior Analyst", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-25"},
    {"id": "5", "company": "Orbit", "title": "Backend Engineer", "city": "bangalore", "experience": "1-3 years", "posted_on": "2026-11-10"},
]

def ids(rows):
    return [r["id"] for r in rows]

def test_search_filters_city_and_role_newest_first():
    assert ids(search(JOBS, city="pune", role_contains="analyst")) == ["3", "1"]

def test_search_city_uses_aliases():
    assert ids(search(JOBS, city="Bengaluru")) == ids(search(JOBS, city=" BANGALORE ")) == ["5"]

def test_search_fresher_only_flag():
    assert "4" not in ids(search(JOBS))
    assert ids(search(JOBS, city="Pune", fresher_only=False)) == ["4", "3", "1"]

def test_search_blank_filters_return_everything():
    assert len(search(JOBS, city="", role_contains="  ")) == len(search(JOBS)) == 3

def test_fresher_copy_is_not_hidden_by_a_non_fresher_duplicate():
    senior_first = [dict(JOBS[0], experience="3-5 years"), JOBS[1]]
    assert ids(fresher_feed(senior_first)) == ["2"]

def test_real_data_feed_is_clean():
    feed = fresher_feed(load())
    assert feed and all(is_fresher(j) for j in feed)
    assert {j["city"] for j in feed} <= {"Bengaluru", "Gurugram", "Hyderabad", "Mumbai", "New Delhi", "Pune", "Remote"}
    keys = [(j["company"].lower(), j["title"].lower(), j["city"]) for j in feed]
    assert len(keys) == len(set(keys))
