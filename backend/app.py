from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from storage.pcap_store import save_upload, get_metadata, get_pcap_path

# Import batcher and router from the inference module
from backend.inference import batcher, router as inference_router
from backend.metrics import register_metrics


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Start batcher background worker on startup
    await batcher.start()
    try:
        yield
    finally:
        await batcher.stop()


app = FastAPI(title="pcap_insight backend", lifespan=lifespan)

# Register metrics (middleware and /metrics endpoint) at import time so middleware is active
register_metrics(app)


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/api/v1/upload")
async def upload_pcap(file: UploadFile = File(...)):
    """
    Accept a pcap upload, validate extension, save to storage (local for now),
    compute checksum and size, and create a job record (metadata file).
    """
    filename = file.filename or ""
    if not filename.lower().endswith((".pcap", ".pcapng")):
        raise HTTPException(status_code=400, detail="Invalid file type")

    try:
        meta = save_upload(file)
    except ValueError as ve:
        raise HTTPException(status_code=413, detail=str(ve))
    except Exception:
        raise HTTPException(status_code=500, detail="Failed to store upload")

    return {"job_id": meta["job_id"], "filename": filename, "size": meta["size"], "checksum": meta["checksum"]}


@app.get("/api/v1/jobs/{job_id}")
async def get_job(job_id: str):
    meta = get_metadata(job_id)
    if not meta:
        raise HTTPException(status_code=404, detail="Job not found")
    return meta


@app.get("/api/v1/download/{job_id}")
async def download(job_id: str):
    path = get_pcap_path(job_id)
    if not path:
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(path, filename=path.name, media_type="application/octet-stream")


# Include inference router (contains inference endpoints and requires auth/metrics instrumentation)
app.include_router(inference_router)


