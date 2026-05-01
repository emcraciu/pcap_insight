import os
import pathlib
import pytest
from fastapi.testclient import TestClient
from backend.app import app

client = TestClient(app)


def _get_sample_bytes(tmp_path):
    base = os.path.join(os.path.dirname(__file__), "data", "sample_pcaps")
    if os.path.isdir(base):
        for name in os.listdir(base):
            if name.lower().endswith((".pcap", ".pcapng")):
                with open(os.path.join(base, name), "rb") as fh:
                    return name, fh.read()

    scapy = pytest.importorskip("scapy")
    from scapy.all import Ether, IP, TCP, wrpcap

    p1 = Ether() / IP(src="10.0.0.1", dst="10.0.0.2") / TCP(sport=1234, dport=80) / b"GET /"
    p2 = Ether() / IP(src="10.0.0.2", dst="10.0.0.1") / TCP(sport=80, dport=1234) / b"HTTP/1.1"
    pcap_path = tmp_path / "sample.pcap"
    wrpcap(str(pcap_path), [p1, p2])
    with open(str(pcap_path), "rb") as fh:
        return "generated.pcap", fh.read()


def test_phase1_integration(tmp_path):
    """Integration test: upload a pcap, verify metadata, parse job and validate features."""
    fname, data = _get_sample_bytes(tmp_path)

    resp = client.post("/api/v1/upload", files={"file": (fname, data, "application/octet-stream")})
    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert "job_id" in body
    job_id = body["job_id"]

    # verify metadata
    resp2 = client.get(f"/api/v1/jobs/{job_id}")
    assert resp2.status_code == 200, resp2.text
    meta = resp2.json()
    assert meta.get("original_filename") == fname
    assert meta.get("size", 0) > 0

    # parse and validate features (skip if scapy missing)
    pytest.importorskip("scapy")
    from parsers import parse_job

    features = parse_job(job_id, max_packets=10000)
    assert isinstance(features, list)

    out_path = pathlib.Path(__file__).parent.parent / "parsers" / "output" / f"{job_id}.json"
    assert out_path.exists()

    if len(features) > 0:
        f = features[0]
        for key in ("flow_id", "src_ip", "dst_ip", "protocol", "packets", "bytes"):
            assert key in f
