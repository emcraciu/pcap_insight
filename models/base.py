"""Model interface for pcap_insight.

Defines a simple ModelInterface with predict/explain methods used by model wrappers.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class ModelInterface(ABC):
    """Abstract base class for model wrappers.

    Implementations should be deterministic for fixed inputs when used in tests.
    """

    @abstractmethod
    def predict(self, features: List[Dict[str, Any]], prompt: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Return an insights dict (summary, anomalies, risk_score, provenance).
        """
        raise NotImplementedError

    def explain(self, features: List[Dict[str, Any]], prompt: str, params: Optional[Dict[str, Any]] = None) -> str:
        """Optional explanation string for the produced insights.
        """
        return ""
