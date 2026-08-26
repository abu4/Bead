from fastapi.testclient import TestClient
from zturn.api.server import app

def test_health():
    c = TestClient(app)
    assert c.get("/health").status_code == 200

def test_research():
    c = TestClient(app)
    r = c.post("/api/v1/research", json={"question":"Find an optimization strategy"})
    assert r.status_code == 200
    assert r.json()["status"] == "completed"
