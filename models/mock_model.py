"""Deterministic mock model used for testing and local development.

The mock model consumes canonical features and a prompt template and returns a
structured, deterministic insight dictionary used by unit tests and CI.
"""
from typing import List, Dict, Any, Optional

from .base import ModelInterface


class MockInsightModel(ModelInterface):
    """Simple deterministic model wrapper.

    Behavior:
    - summary: "{n_flows} flows detected, total_bytes={total_bytes}, top_protocol={top_protocol}"
    - anomalies: list of flow_id where bytes > anomaly_threshold (default 10000)
    - risk_score: integer 0-100 computed as min(100, total_bytes // 1000)
    """

    def __init__(self, model_name: str = "mock-v1"):
        self.model_name = model_name

    def predict(self, features: List[Dict[str, Any]], prompt: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if params is None:
            params = {}

        n_flows = len(features)
        total_bytes = sum(int(f.get("bytes", 0)) for f in features)

        # protocol counts
        prot_counts: Dict[str, int] = {}
        for f in features:
            p = f.get("protocol") or "UNKNOWN"
            prot_counts[p] = prot_counts.get(p, 0) + 1

        # deterministic top protocol: choose the protocol with highest count; tie-breaker by lexicographic order (max)
        if prot_counts:
            top_protocol = max(prot_counts.items(), key=lambda x: (x[1], x[0]))[0]
        else:
            top_protocol = "NONE"

        anomaly_threshold = int(params.get("anomaly_threshold", 10000))
        anomalies = [f.get("flow_id") for f in features if int(f.get("bytes", 0)) > anomaly_threshold and f.get("flow_id")]

        risk_score = int(min(100, total_bytes // 1000))

        summary = f"{n_flows} flows detected, total_bytes={total_bytes}, top_protocol={top_protocol}"

        return {
            "summary": summary,
            "anomalies": anomalies,
            "risk_score": risk_score,
            "provenance": {"model": self.model_name, "params": params},
        }

    def explain(self, features: List[Dict[str, Any]], prompt: str, params: Optional[Dict[str, Any]] = None) -> str:
        return f"MockInsightModel {self.model_name}: analyzed {len(features)} flows." 
