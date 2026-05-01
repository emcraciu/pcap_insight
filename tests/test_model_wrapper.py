import os
from models.mock_model import MockInsightModel


def test_mock_model_deterministic():
    features = [
        {"flow_id": "f1", "bytes": 100, "packets": 1, "protocol": "TCP", "src_ip": "1.1.1.1", "dst_ip": "2.2.2.2"},
        {"flow_id": "f2", "bytes": 20000, "packets": 2, "protocol": "UDP", "src_ip": "2.2.2.2", "dst_ip": "1.1.1.1"},
    ]

    prompt_path = os.path.join("models", "prompts", "insight_prompt.txt")
    with open(prompt_path, "r") as fh:
        prompt = fh.read()

    model = MockInsightModel()
    result = model.predict(features, prompt, params={"anomaly_threshold": 10000})

    assert result["summary"] == "2 flows detected, total_bytes=20100, top_protocol=UDP"
    assert result["anomalies"] == ["f2"]
    assert result["risk_score"] == 20

    # deterministic across repeated calls
    result2 = model.predict(features, prompt, params={"anomaly_threshold": 10000})
    assert result == result2
