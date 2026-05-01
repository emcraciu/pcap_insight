from fastapi.testclient import TestClient
from backend.app import app

client = TestClient(app)


def test_upload_and_download():
    data = b"\x00\x01\x02\x03"
    files = {"file": ("sample.pcap", data, "application/octet-stream")}
    resp = client.post("/api/v1/upload", files=files)
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert "job_id" in body
    job_id = body["job_id"]

    # fetch metadata
    resp2 = client.get(f"/api/v1/jobs/{job_id}")
    assert resp2.status_code == 200
    meta = resp2.json()
    assert meta["original_filename"] == "sample.pcap"
    assert meta["size"] == len(data)

    # download
    resp3 = client.get(f"/api/v1/download/{job_id}")
    assert resp3.status_code == 200
    assert resp3.content == data
