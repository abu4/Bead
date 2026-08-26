from fastapi.testclient import TestClient
from zturn.api.server import app

client = TestClient(app)

def test_public_pages_and_health():
    assert client.get('/').status_code == 200
    assert client.get('/history').status_code == 200
    assert client.get('/circuit').status_code == 200
    assert client.get('/scratch').status_code == 200
    assert client.get('/health').json()['status'] == 'ok'

def test_scratch_api():
    payload = {"name":"demo","blocks":[
        {"id":"1","op":"TRIT","value":1},
        {"id":"2","op":"TRIT","value":1},
        {"id":"3","op":"ADD"},
        {"id":"4","op":"PRINT"}
    ]}
    r=client.post('/scratch/run', json=payload)
    assert r.status_code == 200
    assert r.json()['status'] == 'completed'
