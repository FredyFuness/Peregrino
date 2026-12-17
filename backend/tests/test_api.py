from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_search_matches_church_name_city_or_department():
    response = client.get("/api/v1/churches", params={"search": "San Miguel"})
    assert response.status_code == 200
    results = {
        (church["name"], church["city"], church["department"])
        for church in response.json()
    }
    assert ("Catedral Basílica Reina de la Paz", "San Miguel", "San Miguel") in results
    assert ("Parroquia San Miguel Arcángel", "Ilobasco", "Cabañas") in results
    assert ("Parroquia Santiago Apóstol", "Chalchuapa", "Santa Ana") not in results

def test_unconfirmed_schedules_are_not_published():
    rows = client.get("/api/v1/churches").json()
    for row in rows:
        if row["id"] in {1, 2}:
            assert not row["masses"] and not row["unconfirmed_masses"]
            assert row["schedule_status"] == "pending"


def test_documented_services_and_filters():
    for kind in ("misa", "confesion", "adoracion"):
        rows = client.get("/api/v1/churches", params={"tipo": kind}).json()
        assert rows
        assert all(any(s["kind"] == kind and s["source_url"] and s["verified_at"]
                       for s in row["services"]) for row in rows)
    assert client.get("/api/v1/churches?tipo=otro").status_code == 422
    assert client.get("/api/v1/churches?search=ilobasco&tipo=confesion").json() == []


def test_cors():
    for origin, allowed in [("https://peregrino.fredyalexanderfunesortiz7.workers.dev", True),
                            ("https://example.com", False)]:
        resp = client.get("/health", headers={"Origin": origin})
        assert (resp.headers.get("access-control-allow-origin") == origin) == allowed


def test_search_validation():
    assert client.get("/api/v1/churches?search=" + "x" * 121).status_code == 422
