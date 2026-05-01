import os
from fastapi.testclient import TestClient
from backend.app import app

client = TestClient(app)
HEADERS = {"X-API-Key": os.getenv("PCAP_INSIGHT_API_KEY", "dev-key")}


def test_infer_queued():
    features = [
        {"flow_id": "f1", "bytes": 100, "packets": 1, "protocol": "TCP", "src_ip": "1.1.1.1", "dst_ip": "2.2.2.2"}
    ]

    resp = client.post("/api/v1/infer/queued", json={"features": features}, headers=HEADERS)
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert "insights" in body
    assert body.get("meta", {}).get("queued") is True
