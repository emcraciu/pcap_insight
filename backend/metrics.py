import time
from typing import Callable
from fastapi import FastAPI, Request
from fastapi.responses import Response
from starlette.middleware.base import BaseHTTPMiddleware
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

# Metrics
REQUEST_COUNTER = Counter("pcap_insight_requests_total", "Total HTTP requests", ["method", "endpoint", "status"])
INFER_COUNTER = Counter("pcap_insight_infer_requests_total", "Total inference requests", ["model"])
INFER_LATENCY = Histogram("pcap_insight_infer_latency_seconds", "Inference latency seconds", ["model"])


class PrometheusMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable):
        start = time.time()
        response = await call_next(request)
        try:
            REQUEST_COUNTER.labels(method=request.method, endpoint=request.url.path, status=str(response.status_code)).inc()
        except Exception:
            pass
        return response


def metrics_endpoint():
    """Expose metrics in Prometheus format."""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


def register_metrics(app: FastAPI):
    # Add middleware and /metrics endpoint
    app.add_middleware(PrometheusMiddleware)
    app.add_api_route("/metrics", metrics_endpoint, methods=["GET"]) 
