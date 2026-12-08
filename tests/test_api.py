import pytest

pytest.importorskip("fastapi")
pytest.importorskip("httpx")
from fastapi.testclient import TestClient  # noqa: E402

from app import app  # noqa: E402

client = TestClient(app)

def test_get_jobs_filters_and_sorts():
    r = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    body = r.json()
    assert body["count"] == len(body["jobs"]) > 0
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body["jobs"])
    dates = [j["posted_on"] for j in body["jobs"]]
    assert dates == sorted(dates, reverse=True)

def test_get_jobs_several_cities():
    def cities(params):
        body = client.get("/jobs", params=params).json()
        return body["count"], {j["city"] for j in body["jobs"]}
    pune = cities({"city": "Pune"})[0]
    remote = cities({"city": "Remote"})[0]
    assert cities({"city": "Pune,Remote"}) == (pune + remote, {"Pune", "Remote"})
    assert cities([("city", "Pune"), ("city", "Remote")]) == (pune + remote, {"Pune", "Remote"})

def test_get_jobs_fresher_only_can_be_turned_off():
    fresher = client.get("/jobs").json()["count"]
    everything = client.get("/jobs", params={"fresher_only": "false"}).json()["count"]
    assert everything > fresher

def test_home_page_serves_the_frontend():
    r = client.get("/")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/html")
    assert 'id="q"' in r.text and 'id="city"' in r.text and "/jobs?" in r.text
