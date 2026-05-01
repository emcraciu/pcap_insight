"""Inference API router for pcap_insight.

Provides endpoints:
- POST /api/v1/infer : accept {features, model?, params?, prompt?} and return insights
- POST /api/v1/infer/queued : enqueue inference requests for batching
- GET /api/v1/models : list available models
- POST /api/v1/infer/job/{job_id} : parse job and run inference

This module implements a simple in-memory batching queue and a lightweight rate-limiter.
Production deployments should replace the in-memory queue with a durable broker (Redis/Celery, Kafka) and an API gateway for robust rate-limiting.
"""
import asyncio
import time
import logging
logger = logging.getLogger(__name__)

from fastapi import APIRouter, HTTPException, Request, Depends
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from fastapi import FastAPI

from models.inference import ModelRegistry
# Authentication dependency
from backend.auth import get_api_key
# Metrics
from backend.metrics import INFER_COUNTER, INFER_LATENCY

router = APIRouter()
registry = ModelRegistry()


# --- simple in-memory rate limiter ---
class RateLimiter:
    def __init__(self, max_requests: int = 60, period: int = 60):
        self.max_requests = max_requests
        self.period = period
        self.clients: Dict[str, List[float]] = {}
        self.lock = asyncio.Lock()

    async def allow(self, key: str) -> bool:
        now = asyncio.get_event_loop().time()
        async with self.lock:
            lst = self.clients.get(key, [])
            cutoff = now - self.period
            lst = [t for t in lst if t > cutoff]
            if len(lst) >= self.max_requests:
                self.clients[key] = lst
                return False
            lst.append(now)
            self.clients[key] = lst
            return True

rate_limiter = RateLimiter()


async def rate_limit_dep(request: Request):
    client = request.client.host if request.client else "anonymous"
    ok = await rate_limiter.allow(client)
    if not ok:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")


# --- batching runner ---
class Batcher:
    def __init__(self, registry: ModelRegistry, batch_size: int = 8, batch_timeout: float = 0.05):
        self.registry = registry
        self.queue: asyncio.Queue = asyncio.Queue()
        self.batch_size = batch_size
        self.batch_timeout = batch_timeout
        self._task: Optional[asyncio.Task] = None
        self._shutdown = asyncio.Event()

    async def start(self):
        if self._task is None:
            self._task = asyncio.create_task(self._run())

    async def stop(self):
        if self._task:
            self._shutdown.set()
            await self._task

    async def enqueue(self, features: List[Dict[str, Any]], model_name: str, prompt: Optional[str], params: Optional[Dict[str, Any]], use_cache: bool):
        loop = asyncio.get_running_loop()
        future = loop.create_future()
        await self.queue.put((features, model_name, prompt, params, use_cache, future))
        try:
            return await asyncio.wait_for(future, timeout=30)
        except asyncio.TimeoutError:
            raise

    async def _run(self):
        while not self._shutdown.is_set():
            try:
                first = await self.queue.get()
                items = [first]
                start = asyncio.get_event_loop().time()
                while len(items) < self.batch_size:
                    timeout = self.batch_timeout - (asyncio.get_event_loop().time() - start)
                    if timeout <= 0:
                        break
                    try:
                        more = await asyncio.wait_for(self.queue.get(), timeout=timeout)
                        items.append(more)
                    except asyncio.TimeoutError:
                        break

                # process batch sequentially (placeholder for real batched model calls)
                for features, model_name, prompt, params, use_cache, future in items:
                    try:
                        out = self.registry.run_inference(features, model_name=model_name, prompt=prompt or "", params=params or {}, use_cache=use_cache)
                        if not future.done():
                            future.set_result(out)
                    except Exception as e:
                        if not future.done():
                            future.set_exception(e)
            except Exception:
                logger.exception('Running Task failed with Exception:')
                await asyncio.sleep(0.1)


batcher = Batcher(registry)


# --- request/response models ---
class InferenceRequest(BaseModel):
    features: List[Dict[str, Any]]
    model: Optional[str] = "mock-v1"
    params: Optional[Dict[str, Any]] = None
    prompt: Optional[str] = None
    use_cache: Optional[bool] = True


@router.post("/api/v1/infer", dependencies=[Depends(rate_limit_dep), Depends(get_api_key)])
async def infer(req: InferenceRequest):
    start = time.time()
    try:
        out = registry.run_inference(req.features, model_name=req.model, prompt=req.prompt or "", params=req.params or {}, use_cache=req.use_cache)
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    finally:
        duration = time.time() - start
        try:
            INFER_COUNTER.labels(model=req.model or "unknown").inc()
            INFER_LATENCY.labels(model=req.model or "unknown").observe(duration)
        except Exception:
            pass
    return {"insights": out.get("result"), "meta": out.get("meta")}


@router.post("/api/v1/infer/queued", dependencies=[Depends(rate_limit_dep), Depends(get_api_key)])
async def infer_queued(req: InferenceRequest):
    # Ensure the batcher background worker is running (helps in test environments)
    if batcher._task is None:
        await batcher.start()

    try:
        out = await batcher.enqueue(req.features, req.model, req.prompt, req.params, req.use_cache)
    except asyncio.TimeoutError:
        raise HTTPException(status_code=504, detail="Inference timed out while queued")
    except ValueError as ve:
        raise HTTPException(status_code=404, detail=str(ve))
    try:
        INFER_COUNTER.labels(model=req.model or "unknown").inc()
    except Exception:
        pass
    return {"insights": out.get("result"), "meta": {**out.get("meta", {}), "queued": True}}


@router.get("/api/v1/models", dependencies=[Depends(rate_limit_dep), Depends(get_api_key)])
async def list_models():
    return {"models": registry.available_models()}


@router.post("/api/v1/infer/job/{job_id}", dependencies=[Depends(rate_limit_dep), Depends(get_api_key)])
async def infer_job(job_id: str, params: Optional[Dict[str, Any]] = None):
    try:
        # parse_job will persist features to parsers/output/{job_id}.json
        from parsers import parse_job

        features = parse_job(job_id)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

    start = time.time()
    out = registry.run_inference(features, params=params or {})
    duration = time.time() - start
    try:
        INFER_COUNTER.labels(model="job").inc()
        INFER_LATENCY.labels(model="job").observe(duration)
    except Exception:
        pass
    return {"insights": out.get("result"), "meta": out.get("meta")}


