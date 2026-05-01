from pathlib import Path
import uuid
import hashlib
import json
from datetime import datetime, timezone
from typing import Optional

UPLOAD_DIR = Path("storage/pcaps")
META_DIR = Path("storage/jobs")
MAX_UPLOAD_SIZE = 100 * 1024 * 1024  # 100 MB

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
META_DIR.mkdir(parents=True, exist_ok=True)


def save_upload(upload_file) -> dict:
    job_id = uuid.uuid4().hex
    original_filename = getattr(upload_file, "filename", None) or "upload.pcap"
    ext = Path(original_filename).suffix or ".pcap"
    saved_name = f"{job_id}{ext}"
    saved_path = UPLOAD_DIR / saved_name

    hasher = hashlib.sha256()
    size = 0
    # upload_file.file is a file-like object
    with saved_path.open("wb") as out_f:
        upload_file.file.seek(0)
        while True:
            chunk = upload_file.file.read(8192)
            if not chunk:
                break
            out_f.write(chunk)
            hasher.update(chunk)
            size += len(chunk)
            if size > MAX_UPLOAD_SIZE:
                out_f.close()
                try:
                    saved_path.unlink()
                except Exception:
                    pass
                raise ValueError("File exceeds max upload size of {} bytes".format(MAX_UPLOAD_SIZE))

    checksum = hasher.hexdigest()
    meta = {
        "job_id": job_id,
        "original_filename": original_filename,
        "saved_name": saved_name,
        "saved_path": str(saved_path),
        "size": size,
        "checksum": checksum,
        "uploaded_at": datetime.now(timezone.utc).isoformat(),
    }
    meta_path = META_DIR / f"{job_id}.json"
    meta_path.write_text(json.dumps(meta))
    return meta


def get_metadata(job_id: str) -> Optional[dict]:
    meta_path = META_DIR / f"{job_id}.json"
    if not meta_path.exists():
        return None
    try:
        return json.loads(meta_path.read_text())
    except Exception:
        return None


def get_pcap_path(job_id: str) -> Optional[Path]:
    meta = get_metadata(job_id)
    if not meta:
        return None
    path = Path(meta.get("saved_path", ""))
    return path if path.exists() else None
