from fastapi.testclient import TestClient
from zturn.api.server import app
import zturn.core.storage as storage

client=TestClient(app)

def test_pages_and_health():
    home = client.get("/")
    assert "从二进制基准板出发" in home.text
    assert "游戏 / Game" in home.text
    for path in ["/","/register","/login","/game","/circuit","/scratch","/history","/docs/ternary"]:
        assert client.get(path).status_code == 200
    assert client.get("/health").json()["version"] == "0.1.5-beta"
    assert client.get("/health").headers["x-content-type-options"] == "nosniff"

def test_lesson_api_verifies_circuit_ir():
    lessons = client.get("/api/v1/lessons")
    assert lessons.status_code == 200
    assert lessons.json()[0]["id"] == "ternary-not-01"
    detail = client.get("/api/v1/lessons/ternary-not-01")
    assert detail.status_code == 200
    circuit = detail.json()["circuit"]
    assert "assign y = NOT(a);" in detail.json()["rtl_source"]
    result = client.post("/api/v1/lessons/ternary-not-01/verify", json={"circuit": circuit, "rtl_source": detail.json()["rtl_source"]})
    assert result.status_code == 200
    assert result.json()["passed"] is True
    assert result.json()["equivalent"] is True
    assert len(result.json()["rows"]) == 3

def test_lesson_api_rejects_unknown_lesson():
    assert client.get("/api/v1/lessons/missing").status_code == 404

def test_auth_workspace_research(tmp_path, monkeypatch):
    db=tmp_path/"test.db"
    monkeypatch.setenv("ZTURN_DB_PATH",str(db))
    storage.DB_PATH=db
    storage.init_db()
    email="test-final@example.com"
    r=client.post("/register",json={"email":email,"password":"password123"})
    assert r.status_code==200
    token=client.post("/login",json={"email":email,"password":"password123"}).json()["access_token"]
    h={"Authorization":f"Bearer {token}"}
    cookie_client = TestClient(app)
    cookie_client.cookies.set("zturn_session", token)
    assert cookie_client.get("/api/v1/workspaces").status_code == 200
    assert client.post("/workspace",json={"name":"Lab"},headers=h).status_code==200
    assert client.get("/api/v1/workspaces",headers=h).json()[0]["name"]=="Lab"
    assert client.post("/research",json={"question":"ternary"},headers=h).status_code==200

def test_game():
    c={"components":[{"id":"p","type":"POWER"},{"id":"r","type":"RESISTOR"},{"id":"l","type":"LED"}],"wires":[{"source":"p","target":"r"},{"source":"r","target":"l"}]}
    challenge=client.get("/api/v1/game/challenges").json()[0]
    assert client.post("/api/v1/game/verify",json={"challenge":challenge,"circuit":c}).json()["passed"] is True

def test_game_does_not_trust_client_target():
    circuit={"components":[{"id":"p","type":"POWER"}],"wires":[]}
    forged={"id":"led","target":{"POWER":1,"min_wires":0}}
    response=client.post("/api/v1/game/verify",json={"challenge":forged,"circuit":circuit})
    assert response.status_code == 200
    assert response.json()["passed"] is False

def test_knowledge_requires_authentication():
    assert TestClient(app).get("/knowledge").status_code == 401

def test_invalid_wire_endpoint_is_rejected():
    circuit={"components":[{"id":"p","type":"POWER"}],"wires":[{"source":"p","target":"missing"}]}
    assert client.post("/circuit/simulate",json=circuit).status_code == 422

def test_login_failures_are_rate_limited():
    for _ in range(5):
        assert client.post("/login",json={"email":"unknown@example.com","password":"wrong"}).status_code == 401
    assert client.post("/login",json={"email":"unknown@example.com","password":"wrong"}).status_code == 429
