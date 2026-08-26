from fastapi.testclient import TestClient
from zturn.api.server import app

client = TestClient(app)

def test_circuit():
    payload = {"components":[{"id":"p","type":"POWER"},{"id":"l","type":"LED"}],"wires":[]}
    r = client.post("/circuit/simulate", json=payload)
    assert r.status_code == 200
    assert r.json()["status"] == "completed"

def test_register_and_login():
    email = "upgrade-test@example.com"
    r = client.post("/register", json={"email": email, "password": "secret123"})
    assert r.status_code in (200,400)
    r = client.post("/login", json={"email": email, "password": "secret123"})
    assert r.status_code == 200

def test_workspace():
    r = client.post("/workspace", json={"user_id": 1, "name": "Ternary Lab"})
    assert r.status_code == 200
