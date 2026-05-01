from fastapi.testclient import TestClient
from backend.app import app

client = TestClient(app)


def test_metrics_endpoint():
    resp = client.get("/metrics")
    assert resp.status_code == 200, resp.text
    assert "text" in resp.headers.get("content-type", "")
