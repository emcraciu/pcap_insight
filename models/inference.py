"""Model registry and inference runner for pcap_insight.

Provides a simple in-memory model registry and caching. Default model: MockInsightModel (deterministic).
"""
from typing import List, Dict, Any, Optional
import json
import hashlib
import time

from .mock_model import MockInsightModel
from .base import ModelInterface


class ModelRegistry:
    def __init__(self):
        self.models: Dict[str, ModelInterface] = {}
        self.cache: Dict[str, Dict[str, Any]] = {}
        # Register default mock model
        self.register_model("mock-v1", MockInsightModel("mock-v1"))

    def register_model(self, name: str, model: ModelInterface):
        self.models[name] = model

    def available_models(self) -> List[str]:
        return list(self.models.keys())

    def _cache_key(self, features: List[Dict[str, Any]], model_name: str, params: Optional[Dict[str, Any]] = None) -> str:
        payload = json.dumps({"features": features, "params": params or {}, "model": model_name}, sort_keys=True, default=str)
        return hashlib.sha256(payload.encode()).hexdigest()

    def run_inference(self, features: List[Dict[str, Any]], model_name: str = "mock-v1", prompt: Optional[str] = None, params: Optional[Dict[str, Any]] = None, use_cache: bool = True) -> Dict[str, Any]:
        """Run inference and return a dict with keys: result and meta.

        result is the model.predict(...) return value. meta contains runtime metadata.
        """
        if params is None:
            params = {}
        if model_name not in self.models:
            raise ValueError(f"Model {model_name} not found")

        key = self._cache_key(features, model_name, params) if use_cache else None
        if key and key in self.cache:
            return {"result": self.cache[key], "meta": {"cached": True, "model": model_name}}

        model = self.models[model_name]
        result = model.predict(features, prompt or "", params=params)
        meta = {"timestamp": time.time(), "model": model_name}

        if key:
            # store the raw result for caching
            self.cache[key] = result

        return {"result": result, "meta": meta}
